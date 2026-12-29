#!/usr/bin/env python3
"""Check the java code blocks in the notes. Needs Python 3 and a JDK.

A block that declares a type at the top level is compiled with javac.
Every other block is a fragment. It is wrapped in a class and only parsed,
so names and types in it are not checked. Nothing is run.

Partial samples, one rule:
  - `= ...` is read as `= null`, and the block is checked as usual.
  - A block with a line that is only `...` or `etc.` is skipped.
"""
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# The notes cover Java 8 only.
JAVAC = ["javac", "--release", "8", "-Xlint:-options", "-encoding", "UTF-8"]
# javac internals: stop after parsing. If a JDK stops honouring them, javac
# goes on to compile the fragments and the check fails.
PARSE_ONLY = ["-XDshould-stop.ifNoError=PARSE", "-XDshould-stop.ifError=PARSE",
              "-Xmaxerrs", "10000"]

IMPORTS = "".join(f"import java.{p}.*; " for p in (
    "io", "nio.file", "util", "util.concurrent", "util.function",
    "util.regex", "util.stream"))

# Types that a compiled sample uses and that no sample declares.
STUBS = {"Person": "class Person { Person(String name, int age, String city) {} }\n"}

# Ways to wrap a fragment. A fragment passes if one of them parses.
STATEMENTS = ("class Sample { void sample() throws Exception {\n", "\n} }\n")
MEMBERS = ("class Sample {\n", "\n}\n")
# Only for a block that starts as a lambda. Using it for every block would
# let a statement with a missing semicolon pass.
EXPRESSION = ("class Sample { Object sample =\n", "\n; }\n")

FENCE = re.compile(r"^([ \t]*)(`{3,}|~{3,})(.*)$")
COMMENT_OR_STRING = re.compile(
    r"""//[^\n]*|/\*.*?\*/|"(?:\\.|[^"\\\n])*"|'(?:\\.|[^'\\\n])*'""", re.S)
TYPE_DECLARATION = re.compile(
    r"(?<![\w.])(?:class|interface|enum|record(?=\s+\w+\s*[(<]))\s+(\w+)")
STARTS_AS_LAMBDA = re.compile(r"\s*(?:\([^()]*\)|\w+)\s*->")


class Block:
    def __init__(self, path, number, line, code):
        self.name = f"{path} block {number}"
        self.line = line  # line of the opening fence in the note
        self.code = code


def read_blocks(note):
    path = note.relative_to(ROOT).as_posix()
    blocks, fence, number = [], None, 0
    for line_no, line in enumerate(note.read_text(encoding="utf-8").split("\n"), 1):
        match = FENCE.match(line)
        if fence is None:
            if match:
                indent, marks, info = match.groups()
                fence = (indent, marks, info.split()[:1] == ["java"], line_no, [])
            continue
        indent, marks, is_java, start, body = fence
        if match and match[2].startswith(marks) and not match[3].strip():
            if is_java:
                number += 1
                blocks.append(Block(path, number, start, "\n".join(body)))
            fence = None
        else:
            body.append(line[len(indent):] if line.startswith(indent) else line)
    if fence is not None:
        sys.exit(f"{path}: the code fence on line {fence[3]} is not closed")
    return blocks


def mask(code):
    """Blank out comments and strings. Positions and line breaks are kept."""
    return COMMENT_OR_STRING.sub(lambda m: re.sub(r"[^\n]", " ", m[0]), code)


def is_partial(code):
    return any(line.strip() in ("...", "etc.") for line in mask(code).split("\n"))


def fill_placeholders(code):
    for match in reversed(list(re.finditer(r"=([ \t]*)\.\.\.", mask(code)))):
        code = code[:match.start()] + "=" + match[1] + "null" + code[match.end():]
    return code


def declared_type(code):
    """Name of the first type declared at the top level, the public one first."""
    masked = mask(code)
    found = []
    for match in TYPE_DECLARATION.finditer(masked):
        before = masked[:match.start()]
        if before.count("{") == before.count("}"):
            public = re.search(r"\bpublic\b[^;{}]*$", before) is not None
            found.append((not public, match.start(), match[1]))
    return min(found)[2] if found else None


def javac(args):
    result = subprocess.run(JAVAC + args, capture_output=True, text=True)
    return result.returncode, result.stdout + result.stderr


def first_error(output, source):
    match = re.search(rf"^{re.escape(str(source))}:(\d+): error: (.*)$", output, re.M)
    return (int(match[1]), match[2]) if match else None


def compile_unit(block, type_name, work):
    """Compile a whole unit. Returns None, or (line in block, message)."""
    package = re.search(r"^[ \t]*package\s+[\w.]+\s*;", mask(block.code), re.M)
    at = package.end() if package else 0
    source = work / "src" / f"{type_name}.java"
    source.parent.mkdir(parents=True)
    # The imports go on an existing line, so line numbers do not move.
    source.write_text(block.code[:at] + IMPORTS + block.code[at:] + "\n", encoding="utf-8")
    stubs = work / "stubs"
    stubs.mkdir()
    for name, text in STUBS.items():
        if name != type_name:
            (stubs / f"{name}.java").write_text(text, encoding="utf-8")
    status, output = javac(["-sourcepath", str(stubs), "-d", str(work / "out"), str(source)])
    if status == 0:
        return None
    return first_error(output, source) or (0, output.strip())


def parse_fragments(blocks, work):
    """Parse all fragments. Returns {block: (line in block, message)} for failures."""
    errors = {block: [] for block in blocks}
    remaining = list(blocks)
    for round_no, wrapper in enumerate((STATEMENTS, MEMBERS, EXPRESSION)):
        tried = [b for b in remaining
                 if wrapper is not EXPRESSION or STARTS_AS_LAMBDA.match(mask(b.code))]
        if not tried:
            continue
        folder = work / f"round{round_no}"
        folder.mkdir()
        sources = []
        for index, block in enumerate(tried):
            source = folder / f"Sample{index}.java"
            head, tail = wrapper
            source.write_text(head.replace("class Sample", f"class Sample{index}")
                              + fill_placeholders(block.code) + tail, encoding="utf-8")
            sources.append(source)
        status, output = javac(PARSE_ONLY + ["-d", str(folder / "out")]
                               + [str(s) for s in sources])
        failed = []
        for block, source in zip(tried, sources):
            error = first_error(output, source)
            if error:
                errors[block].append((error[0] - 1, error[1]))
                failed.append(block)
        if status != 0 and not failed:
            sys.exit(f"javac failed:\n{output}")
        remaining = [b for b in remaining if b not in tried or b in failed]
    # Report the attempt that got furthest into the block.
    return {b: max(errors[b]) for b in remaining}


def main():
    blocks = [b for note in sorted(ROOT.glob("*/README.md"))
              for b in read_blocks(note)]
    if not blocks:
        sys.exit("no java blocks found")
    skipped = [b for b in blocks if is_partial(b.code)]
    units, fragments = [], []
    for block in blocks:
        if block in skipped:
            continue
        type_name = declared_type(block.code)
        if type_name:
            units.append((block, type_name))
        else:
            fragments.append(block)

    failures = {}
    with tempfile.TemporaryDirectory() as tmp:
        for index, (block, type_name) in enumerate(units):
            error = compile_unit(block, type_name, Path(tmp) / f"unit{index}")
            if error:
                failures[block] = error
        failures.update(parse_fragments(fragments, Path(tmp)))

    for block in skipped:
        print(f"skipped (partial): {block.name}, line {block.line}")
    for block in blocks:
        if block in failures:
            line, message = failures[block]
            print(f"FAIL: {block.name}, line {block.line + line}: {message}")
    print(f"{len(blocks)} java blocks: {len(units)} compiled, "
          f"{len(fragments)} parsed only, {len(skipped)} skipped, "
          f"{len(failures)} failed")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
