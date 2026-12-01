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


## 12. Module identity, import caching, and reload

An import name is a key used by the import system; it is not the file itself. Once a module is successfully loaded, its module object is normally cached in sys.modules under its fully qualified import name. Later imports using that name usually return the same object rather than executing the module body again.

~~~python
import importlib
import math

first = importlib.import_module("math")
second = importlib.import_module("math")

assert first is second
assert first is math
~~~

The is operator checks object identity, not equality. Repeated imports using the same name normally give callers access to one shared module object and one module namespace.

importlib.reload(module) asks the import system to re-execute a module's code in the existing module object. It is primarily a development tool, not a safe general-purpose hot-reload mechanism:

- Names that the new source no longer defines can remain in the module dictionary.
- Other modules that imported an object directly may still hold the old object reference.
- Existing instances of classes defined by the old code are not automatically converted to instances of newly defined classes.
- Reloading is not a substitute for restarting a process after code changes.

Do not delete arbitrary entries from sys.modules in production to force a fresh import. That can create multiple live module objects for what application code assumes is one module, splitting global state and class identity.

## 13. Import search paths, finders, and namespace packages

When an import name is not already available in sys.modules, Python consults its import machinery. The search path in sys.path is important for top-level imports; package imports also use package-specific search locations. Finders locate a module specification, and loaders create and execute the module.

~~~python
import importlib.util
import sys

print(sys.path[0])
print(importlib.util.find_spec("json"))
~~~

sys.path is a list of locations, not a list of installed package names. Its entries can include the script directory, configured paths, and site-package locations. The exact initial entries depend on how Python is launched and configured.

A **namespace package** can span multiple directories and does not require an __init__.py in each contributing directory. This is useful when independently distributed components contribute subpackages under one shared namespace. It is different from the familiar regular package with an __init__.py.

Do not casually modify sys.path inside application code to make imports work. Prefer installing the project, using a correct package layout, and invoking it through its supported entry point. Path manipulation can make behavior depend on the current working directory and can accidentally load an unintended module with the same name.

## 14. Import-time side effects and dependency direction

Importing a module executes its top-level statements once for that module object. Module-level code is not merely a collection of declarations: it is executable code with observable effects.

Avoid doing these things at import time:
- Opening persistent database connections.
- Starting background threads or event loops.
- Making network requests.
- Parsing large external files.
- Reading secrets or environment-dependent configuration when a function call could do it explicitly.

Prefer explicit initialization:

~~~python
def create_client(base_url: str):
    # Construct the external client when the application starts.
    return ApiClient(base_url)


def main() -> int:
    client = create_client("https://api.example.test")
    run_application(client)
    return 0
~~~

The names ApiClient and run_application represent application-specific dependencies. The design point is that importing this module should define the functions without contacting the service.

A maintainable dependency graph usually points inward toward stable domain logic:

~~~text
entry point / CLI / web adapter
              |
              v
      application services
              |
              v
        domain logic
              |
              v
     standard library / small
       stable abstractions
~~~

If a low-level module imports a high-level entry point, the dependency direction is likely reversed. Move shared contracts or data structures into a lower-level module, or pass dependencies into functions rather than importing the concrete outer layer.

## 15. Packaging metadata and command-line entry points

A package that works from a developer's checkout is not automatically a distributable project. Packaging metadata describes the project, its build backend, dependencies, and optional command-line entry points.

A minimal modern pyproject.toml can look like this:

~~~toml
[build-system]
requires = ["setuptools>=68"]
build-backend = "setuptools.build_meta"

[project]
name = "inventory-demo"
version = "0.1.0"
description = "A small inventory example"
requires-python = ">=3.11"

[project.scripts]
inventory-demo = "inventory_demo.cli:main"

[tool.setuptools.packages.find]
where = ["src"]
~~~

The build-system table tells packaging tools which backend builds the project. The project table records metadata and interpreter requirements. The scripts table creates a console command that calls the specified function after installation. The package-discovery setting tells setuptools to find packages under src.

The target inventory_demo.cli:main means: import the inventory_demo.cli module, then call its main attribute. A console-script function should normally return an integer exit status (or None); the generated launcher handles process termination appropriately.

Useful development commands, run from the project root:

~~~bash
python -m venv .venv
python -m pip install --upgrade pip
python -m pip install -e .
python -m pip install build
python -m build
python -m pip install dist/inventory_demo-0.1.0-py3-none-any.whl
inventory-demo --help
~~~

An editable install is convenient while developing because the installed project points to the working source tree. A wheel is a built distribution artifact that can be installed elsewhere. Test a wheel in a clean environment to catch files or dependencies that were accidentally available only in the repository checkout.

## 16. Dependency declarations, reproducibility, and environment boundaries

A virtual environment isolates Python package installations for a project, but it does not by itself guarantee that two installations are identical. Reproducibility also depends on declared dependencies, version constraints, interpreter version, platform, and the way transitive dependencies are resolved.

Keep the distinction clear:
- **Runtime dependency:** required for the application to run.
- **Development dependency:** used for tests, formatting, linting, type checking, or building.
- **Optional dependency:** needed only for a feature or extra.
- **Lock file:** records a resolved dependency set according to the project's chosen tool and workflow.

Avoid copying an arbitrary site-packages directory between environments. Install declared dependencies into the target environment using that environment's interpreter, for example python -m pip install -e ".[dev]".

Do not over-constrain every dependency without a reason. Constraints should communicate compatibility and protect reproducibility while still allowing intentional updates. A lock workflow should be updated and tested as part of dependency maintenance.

## 17. Debugging import errors systematically

When an import fails, do not immediately add the current directory to sys.path. Gather evidence in a repeatable order:

1. Confirm the interpreter: python --version and python -c "import sys; print(sys.executable)".
2. Confirm the working directory and launch command.
3. Inspect sys.path to understand where Python searches.
4. Inspect module.__file__ for an imported module, or use importlib.util.find_spec("name") to see what Python can locate.
5. Check for local files or directories shadowing the intended module.
6. Check package context when relative imports fail; use python -m package.module or an installed entry point.
7. For circular imports, draw the dependency graph and identify which module imports back into a partially initialized module.
8. Verify that the intended package is installed in the interpreter shown by sys.executable.

**Common diagnostic distinction**
- ModuleNotFoundError: Python could not find a requested module name (or a nested import raised the same exception).
- ImportError: a module was found but the requested name or import operation could not be completed.
- A circular import may produce an error about importing a name from a partially initialized module; the root cause is often a dependency cycle, not a missing installation.

## 18. Additional labs, interview prompts, and references

**Practice**
1. Create a temporary package with __init__.py and a sibling module. Import the same module twice and check object identity.
2. Use importlib.util.find_spec() to inspect where a standard-library module is located.
3. Create a namespace package spread across two temporary directories and inspect its __path__.
4. Build a wheel from a src layout and install it in a fresh virtual environment.
5. Add a console-script entry point and test its exit status.
6. Create an import-time side effect in a disposable module, observe it, then move the effect into an explicit function.

**Interview prompts**
- What is the relationship between sys.modules, sys.path, finders, and loaders?
- Why does deleting a module from sys.modules not safely reset all references?
- What problems can importlib.reload() leave behind?
- How does a namespace package differ from a regular package?
- Why should importing a module normally be safe and predictable?
- What does a console-script entry point refer to?
- Why test an installed wheel instead of only running code from the repository root?

**Flashcards**
- Q: What does sys.modules map? A: Import names to loaded module objects.
- Q: What does sys.path contain? A: Search locations used for top-level module discovery.
- Q: What does a finder produce? A: A module specification describing how a module can be loaded.
- Q: What does a namespace package allow? A: A package namespace contributed by multiple directories without a required __init__.py in each portion.
- Q: What does an editable install provide? A: An installed project that refers to the working source tree during development.
- Q: What does [project.scripts] declare? A: Installed command-line launchers mapped to importable callables.

**Mini quiz**
1. Why can two different import names for the same source file create confusing identity behavior?
2. Why can a directly imported function remain old after its source module is reloaded?
3. Why is adding . to sys.path a fragile production fix?
4. What is the difference between a source checkout and an installed wheel?
5. Why should a module avoid opening a database connection at import time?

**Challenge — distributable package:** turn the worked inventory package into a distributable project. Add pyproject.toml, a console-script entry point, a test suite, and a runtime dependency (if genuinely needed). Build a wheel, install it into a new virtual environment outside the repository, run the command, and verify the exit status. Record the exact commands and explain why the clean environment is meaningful evidence.

**Official references**
- [The import system](https://docs.python.org/3/reference/import.html)
- [The importlib package](https://docs.python.org/3/library/importlib.html)
- [The module cache: sys.modules](https://docs.python.org/3/library/sys.html#sys.modules)
- [The module search path: sys.path](https://docs.python.org/3/library/sys.html#sys.path)
- [venv](https://docs.python.org/3/library/venv.html)
- [Packaging Python Projects](https://packaging.python.org/en/latest/tutorials/packaging-projects/)
- [Entry points specification](https://packaging.python.org/en/latest/specifications/entry-points/)
- [PEP 420 — Implicit Namespace Packages](https://peps.python.org/pep-0420/)
