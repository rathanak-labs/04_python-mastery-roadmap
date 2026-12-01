# Lesson 02 — Python Environment and First Programs

**Practice repository:** `04_02_python-environment-first-programs`

## Learning outcomes
Explain the Python language vs an implementation, use the interpreter and REPL, run scripts/modules, create virtual environments, and install dependencies reproducibly.

## 1. Definition
Python is a programming language with a language reference and standard library. CPython is its most widely used implementation. It parses and compiles Python source, then evaluates the resulting code using its runtime.

## 2. Why it exists
The language defines a common set of behavior; implementations provide the machinery to execute it. The REPL supports small experiments, while scripts and packages organize programs for repeatable use.

## 3. Problem solved
A project may require a different dependency version from another project. Installing every package globally can make projects interfere. A virtual environment gives a project an isolated Python package directory.

## 4. Internal model
A simplified CPython path:

```text
source.py
   |
   v
lexing / parsing
   |
   v
AST and compilation
   |
   v
code objects / bytecode
   |
   v
CPython evaluation runtime
   |
   v
observable behavior
```

Bytecode and execution details vary between CPython versions. Do not assume another implementation uses the same internal pipeline.

## 5. Syntax and workflow

```bash
python --version
python
python hello.py
python -m package_name
python -m venv .venv
python -m pip install pytest
python -m pip list
```

Activate the environment using the platform-specific command in the root README. Use `python -m pip` to associate pip with the selected interpreter.

## 6. First program

```python
def main() -> None:
    print("Hello, Python!")


if __name__ == "__main__":
    main()
```

- `def` defines a function.
- `main` is a conventional name; Python does not reserve it.
- `-> None` says the function is not intended to return a useful value.
- `print` writes text to standard output.
- `if` begins a conditional.
- `__name__` is a module attribute. When a file is run as the entry script, its value is usually `"__main__"`.
- Calling `main()` keeps top-level module execution small and makes the main behavior reusable.

## 7. Environment visualization

```text
project/
  .venv/             isolated interpreter environment
  src/
  tests/
  pyproject.toml     project metadata / tool config
  README.md

python command
    |
    v
selected interpreter
    |
    +--> standard library
    +--> this environment's installed packages
```

A virtual environment isolates installed packages; it is not a full virtual machine and does not itself guarantee a reproducible build. Dependency declarations and version control are still needed.

## 8. Execution flow
1. The shell resolves the `python` executable.
2. Python starts and processes command-line arguments.
3. For a script, it compiles and executes the module.
4. Top-level statements run in order.
5. The `__main__` guard decides whether to call the entry function.
6. The process exits with an exit status.

## 9. Common mistakes
- Calling `pip` from a different interpreter environment.
- Committing `.venv` or secrets.
- Assuming a virtual environment pins all packages.
- Naming a local file after a standard-library module (for example, `json.py`).
- Putting complex business logic at module import time.

## 10. Best practices
Use a supported Python version, create one virtual environment per project, declare dependencies, use `python -m`, keep imports side-effect-light, and document exact commands.

## 11. Performance
Interpreter startup and imports matter for short-lived CLI tools, but optimize only after measuring. Most learning projects should prioritize correct environment setup over startup micro-optimization.

## 12. Exercises
**Beginner:** run the REPL; write and run a greeting script; inspect `sys.version`.

**Intermediate:** create a package with `__main__.py`; run with `python -m`; demonstrate that two environments can use distinct package versions.

**Challenge:** write a setup guide that a peer can follow from a clean machine without guessing.

## Self-check / interview
- Is Python the same thing as CPython?
- What is a REPL?
- What does `python -m` do conceptually?
- Why use `python -m pip`?
- What does a virtual environment isolate, and what does it not isolate?

## Flashcards
- **CPython:** a Python implementation written primarily in C.
- **REPL:** read-eval-print loop for interactive evaluation.
- **Virtual environment:** project-local Python environment for installed packages.

## Completion gate
- [ ] Run a script and module.
- [ ] Create and activate a virtual environment.
- [ ] Install a package using the selected interpreter.
- [ ] Explain the `__main__` guard.
- [ ] Complete `04_02`.

## References
- Tutorial: https://docs.python.org/3/tutorial/
- venv: https://docs.python.org/3/library/venv.html
- Packaging guide: https://packaging.python.org/
