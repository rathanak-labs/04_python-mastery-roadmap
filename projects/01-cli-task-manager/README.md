# Project 01 — CLI Task Manager

Build a command-line task manager with add, list, complete, and delete commands. Persist JSON using pathlib and context-managed file access. Validate identifiers and text. Separate CLI parsing, domain logic, and storage. Handle missing, malformed, and unwritable files. Add unit and persistence integration tests.

Suggested structure: src/task_manager/{cli.py,domain.py,storage.py}; tests/{test_domain.py,test_storage.py}.

Stretch: atomic writes, search, due dates, type hints, structured logging, package installation.

Done when a clean environment can install and run it and all tests pass.
