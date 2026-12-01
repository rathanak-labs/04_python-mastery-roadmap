# Chapter 04 — Modules & Packages

**Level:** Beginner to intermediate · **Prerequisites:** Chapters 01–03 · **Python:** 3.11+

## Learning outcomes
Organize code into modules/packages, explain import resolution and caching, build an executable package, manage dependencies in a virtual environment, and avoid circular imports and import-time side effects.

## 1. Why modules exist
A single file is convenient for a small script. As a program grows, one file becomes difficult to navigate, test, reuse, and change. A **module** groups definitions in a namespace; a **package** organizes related modules under a package namespace. Good boundaries make dependencies explicit.

## 2. Practical package layout

~~~text
inventory_app/
├── pyproject.toml
├── README.md
├── src/
│   └── inventory_app/
│       ├── __init__.py
│       ├── models.py
│       ├── service.py
│       └── cli.py
└── tests/
    └── test_service.py
~~~

models.py defines core data; service.py implements application operations; cli.py translates command-line arguments into service calls. __init__.py marks a regular package and may expose a deliberate public API. pyproject.toml holds project/build metadata and tool configuration. A src layout helps tests import the installed package rather than accidentally importing from the repository root.

## 3. Import behavior

~~~python
import math
from pathlib import Path
from inventory_app.service import add_item
~~~

An import resolves a module name, loads a module if necessary, and binds a name in the importing namespace. Imported modules are cached in sys.modules. Re-importing normally reuses the cached module object instead of executing the module body again.

Absolute imports start from the package's importable name. Relative imports refer to the current package hierarchy:

~~~python
# inside inventory_app/cli.py
from .service import add_item
~~~

Relative imports require package context. Executing a package file as an arbitrary script can break that context; prefer an installed package or module entry point.

## 4. The main guard

~~~python
def main() -> int:
    print("Inventory system ready")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
~~~

When imported, __name__ is the module's import name. When executed as the top-level program, it is "__main__". The guard prevents the CLI from running merely because a test imports the module. SystemExit communicates the process exit code.

Keep module-level code mostly declarative: imports, constants, classes, and function definitions. Avoid connecting to databases, making network calls, or starting threads during import.

## 5. What happens inside the import system

~~~text
import statement
      |
sys.modules cache?
  | yes       | no
reuse       find module
               |
           create module
               |
           execute body
               |
           cache / bind name
~~~

The import machinery consults sys.modules, then uses finders and loaders to locate and execute a module. A module object has its own namespace, often exposed through module.__dict__. During a circular import, one module may be visible in a partially initialized state before all definitions have executed.

Circular imports often reveal a design problem: two modules know too much about each other. Move shared abstractions to a lower-level module, invert a dependency, or combine tightly coupled code rather than hiding the cycle with delayed imports.

## 6. Virtual environments and dependencies
A virtual environment isolates a project's package installation area:

~~~bash
python -m venv .venv
# macOS / Linux
source .venv/bin/activate
# Windows PowerShell
.venv\Scripts\Activate.ps1
python -m pip install pytest
~~~

Use python -m pip so pip is associated with the intended interpreter. Do not commit the environment directory; record dependencies in project metadata and a lock workflow. A virtual environment isolates packages; it is not a security sandbox.

## 7. Common mistakes
- Naming a local file json.py, typing.py, or random.py and shadowing a standard module.
- Running a package file directly when it uses relative imports.
- Creating circular imports through tightly coupled modules.
- Performing expensive side effects at import time.
- Re-exporting every internal name from __init__.py.
- Installing packages into a different interpreter's environment.

## 8. Best practices
Use a module for a cohesive purpose. Keep import direction intentional: domain modules should not depend on CLI or web framework layers. Keep public APIs small, use explicit imports, avoid wildcard imports in application code, and document installation and execution.

Use a package when related modules need a namespace. A one-file script does not need a package hierarchy. Avoid splitting code into tiny modules that create more navigation cost than conceptual clarity.

## 9. Language comparison
- **C:** header/source files and linking provide some similar organization; Python imports load module objects at runtime.
- **Java:** packages organize classes; Python modules can contain functions, classes, and executable statements.
- **JavaScript:** ES modules have explicit import/export syntax and different loading semantics.
- **PHP:** namespaces/autoloaders organize code; Python uses finders/loaders and sys.modules.

## 10. Practice lab
1. Split a script into models.py, service.py, and cli.py.
2. Add a main guard and verify importing cli does not execute the CLI.
3. Create a virtual environment and install pytest into it.
4. Inspect sys.path and sys.modules.
5. Create a circular import in a disposable experiment, observe the error, and redesign the dependency graph.

**Challenge:** package an inventory library with pyproject.toml, tests, and a CLI entry point. Build a wheel and install it into a clean environment.

## Interview check
- Module versus package?
- What is sys.modules?
- Why can circular imports fail?
- Why use a main guard?
- What does a virtual environment isolate and not isolate?

## Further reading
- [The import system](https://docs.python.org/3/reference/import.html)
- [Python tutorial: modules](https://docs.python.org/3/tutorial/modules.html)
- [venv](https://docs.python.org/3/library/venv.html)
- [Packaging Python Projects](https://packaging.python.org/en/latest/tutorials/packaging-projects/)

## Study checkpoint

**Key takeaways**
- Modules provide namespaces; packages organize related modules.
- Imports are cached in sys.modules.
- Import-time side effects and circular dependencies make systems harder to test.

**Flashcards**
- Q: What is sys.modules? A: The module cache mapping import names to module objects.
- Q: What does the main guard protect? A: CLI execution from running during import.
- Q: What does venv isolate? A: Project package installations from other environments.

**Mini quiz**
1. Why can a circular import expose a partially initialized module?
2. Why is a src layout useful?
3. Why is a virtual environment not a security sandbox?

## 11. Deep worked lab: follow a package import from disk to namespace

This lab demonstrates a small package with a clear dependency direction. It also shows why the `if __name__ == "__main__"` guard matters.

### Project layout

~~~text
inventory_demo/
├── pyproject.toml
└── src/
    └── inventory_demo/
        ├── __init__.py
        ├── pricing.py
        └── __main__.py
~~~

### File: `src/inventory_demo/pricing.py`

~~~python
TAX_RATE = 0.10


def total_with_tax(subtotal: float) -> float:
    if subtotal < 0:
        raise ValueError("subtotal cannot be negative")
    return subtotal * (1 + TAX_RATE)
~~~

### File: `src/inventory_demo/__init__.py`

~~~python
from .pricing import total_with_tax

__all__ = ["total_with_tax"]
~~~

### File: `src/inventory_demo/__main__.py`

~~~python
from . import total_with_tax


def main() -> int:
    print(f"{total_with_tax(100):.2f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
~~~

### Line-by-line import and execution flow

1. Running `python -m inventory_demo` asks Python to locate the package on its import path and execute its `__main__` module.
2. Python checks `sys.modules` for the package name. If it is not loaded, the import machinery uses finders and loaders to locate the package.
3. Python creates a module object and places it in `sys.modules` while initialization proceeds. This early cache entry helps prevent uncontrolled recursive loading, but it means circular imports can encounter a partially initialized module.
4. The package initializer `__init__.py` executes. Its relative import `from .pricing import total_with_tax` loads the sibling `pricing` module in the package context.
5. In `pricing.py`, `TAX_RATE = 0.10` binds a module-global name. The `def` statement creates a function object and binds `total_with_tax`; it does not call the function.
6. Back in `__init__.py`, the imported function is bound in the package namespace. `__all__` documents the intended names for wildcard imports; it does not enforce access control.
7. Python loads and executes `__main__.py`. Its relative import obtains the function exposed by the package initializer.
8. The `def main` statement creates a function object. The body waits until `main()` is called.
9. When executed with `-m`, the module's `__name__` is `"__main__"`, so the guard condition is true.
10. `main()` calls the pricing function with 100. The function checks the precondition and returns 110.0; the format specifier `:.2f` displays two decimal places.
11. `SystemExit(0)` terminates the process with success status. Importing the package from another module does not run the guarded CLI call.

### Import map

~~~text
python -m inventory_demo
          |
          v
inventory_demo.__main__
          |
          v
inventory_demo package
          |
          v
inventory_demo.pricing
          |
          v
total_with_tax function object
~~~

### Namespaces and caching

Each module has its own global namespace, available through its `__dict__`. The same function object can be reachable through both `inventory_demo.pricing.total_with_tax` and `inventory_demo.total_with_tax`; these are two access paths to one object, not two separately defined functions. `sys.modules` caches module objects by import name, so a normal repeated import reuses the initialized module.

### Common mistakes and design rules

- Do not name an application module after a standard-library module such as `email.py` or `typing.py`; it can shadow the intended module.
- Do not run `src/inventory_demo/__main__.py` directly. Use an installed package and `python -m inventory_demo` so package-relative imports have context.
- Do not put network calls or database connections at module top level. Importing should normally define capabilities, not start the application.
- Keep dependency direction one-way. A pricing module should not import the CLI that calls it.
- A `src` layout requires the package to be installed (for example, with `python -m pip install -e .`) or its source directory to be deliberately added to the import path.

**Challenge:** add a `discount.py` module and a unit test. Make the CLI depend on the pricing API, but ensure the pricing module never imports the CLI. Explain the module cache and the difference between importing a package and executing it with `-m`.
