<h1 align="center">Java 8 lambdas and streams: notes</h1>

<p align="center">
  <strong>Ten sections of notes, with short Java samples.</strong><br>
  Lambdas, method references, streams, optionals and collectors. They cover Java 8 features only.
</p>

<p align="center">
  <img alt="Java" src="https://img.shields.io/badge/Java-orange?logo=openjdk&logoColor=white">
  <img alt="Markdown" src="https://img.shields.io/badge/Markdown-555555?logo=markdown&logoColor=white">
</p>

<p align="center">
  <a href="#what-it-shows">What it shows</a> ·
  <a href="#sections">Sections</a> ·
  <a href="#limits">Limits</a> ·
  <a href="AGENTS.md">For agents</a>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/readme/overview-dark.svg">
    <img src="docs/readme/overview-light.svg" width="560" alt="Diagram: A reading map of the ten sections. Lambdas come first: syntax in sections 01 and 02, functional interfaces in 03 and 05, method references in 04. Streams follow: collections with lambdas in 06, streams basics in 07, streams advanced in 08. The notes end with optionals in section 09 and collectors in section 10.">
  </picture>
</p>

**Status:** notes. There is nothing to run, and most samples are only parsed, not compiled. See [Limits](#limits).

**Stack:** Markdown, with Java 8 samples.

## What it shows

- **Lambdas in place of anonymous classes.** A comparator and a runnable, each written both ways: [01. Introduction](01-introduction/README.md).
- **How functional interfaces work.** The four categories in `java.util.function`, and a simplified `Predicate` with default and static methods: [05. Functional Interfaces](05-functional-interfaces/README.md).
- **Streams past the basics.** The map, filter, reduce pattern and the restrictions on reduction, then spliterators and stream state: [06. Collections with Lambdas](06-collections-with-lambdas/README.md), [08. Streams Advanced](08-streams-advanced/README.md).

## Sections

- [01. Introduction](01-introduction/README.md)
- [02. Lambda Syntax](02-lambda-syntax/README.md)
- [03. Function Interface](03-function-interface/README.md)
- [04. Method References](04-method-references/README.md)
- [05. Functional Interfaces](05-functional-interfaces/README.md)
- [06. Collections with Lambdas](06-collections-with-lambdas/README.md)
- [07. Streams Basics](07-streams-basics/README.md)
- [08. Streams Advanced](08-streams-advanced/README.md)
- [09. Optionals](09-optionals/README.md)
- [10. Collectors](10-collectors/README.md)

## Limits

- The notes cover Java 8 only.
- Most samples are fragments. There is no project to build, and a fragment is only parsed, not compiled.
- There is no licence file.

## Work on it

```bash
make check
```

It compiles or parses the `java` blocks and runs `git diff --check`. It needs Python 3 and a JDK. Read each page you changed in a Markdown preview as well.

Coding agents: read [`AGENTS.md`](AGENTS.md) first. It has the check and the rules for these notes.
