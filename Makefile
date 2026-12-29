.PHONY: check

# The one check command. It needs python3 and javac on the PATH.
# It compiles or parses the java blocks in the notes. It runs none of them.
check:
	python3 scripts/check_samples.py
	git diff --check
