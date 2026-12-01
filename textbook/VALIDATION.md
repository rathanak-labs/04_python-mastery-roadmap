# Textbook validation

## Local checks

From the repository root:

~~~bash
python -m venv .venv
# Activate the environment using the command for your shell.
python -m pip install -e ".[dev]"
python -m pytest
~~~

The test suite executes the 25 runnable examples in isolated temporary working directories. The pandas and Matplotlib examples are skipped when their optional packages are not installed. The networking example defines a bounded request helper but does not call it, so the test suite does not contact external hosts.

## Manual review

For every chapter:
- Run the example and compare its output with the explanation.
- Check the line-by-line walkthrough against the actual statements.
- Verify that complexity claims state assumptions.
- Confirm the reading list points to primary/official documentation.
- Distinguish Python language guarantees from CPython-specific details.
- Complete the lab and challenge, and add tests for normal, boundary, and failure cases.

## Scope note

The textbook is a substantial learning resource, not a complete reference for every Python feature or every framework/database release. Version-sensitive claims must be checked against the documentation for the interpreter and dependencies used by a real project.
