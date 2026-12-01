# Runnable Textbook Examples

The examples are small, self-contained demonstrations for the 25 chapters. Most use the Python standard library. Optional dependencies are identified in the relevant files.

## Run from the repository root

~~~bash
python textbook/examples/01-python-fundamentals.py
python textbook/examples/02-control-flow.py
python textbook/examples/03-functions.py
python textbook/examples/04-modules-and-packages.py
python textbook/examples/05-object-oriented-programming.py
~~~

Examples 06–25 follow the same numbered convention in this directory.

## Optional topic dependencies

Install only the dependency group needed for the chapter you are studying:

~~~bash
python -m pip install -e ".[analysis]"  # NumPy, pandas, Matplotlib
python -m pip install -e ".[ml]"        # scikit-learn
python -m pip install -e ".[web]"       # FastAPI and Pydantic
~~~

The networking example defines a helper but does not issue a request unless called. The plotting example writes an image file. CI skips pandas/Matplotlib examples when those optional packages are absent.

## Example index

- [01 — 01-python-fundamentals.py](./01-python-fundamentals.py)
- [02 — 02-control-flow.py](./02-control-flow.py)
- [03 — 03-functions.py](./03-functions.py)
- [04 — 04-modules-and-packages.py](./04-modules-and-packages.py)
- [05 — 05-object-oriented-programming.py](./05-object-oriented-programming.py)
- [06 — file-handling](./06-06-file-handling.py)
- [07 — exception-handling](./07-07-exception-handling.py)
- [08 — iterators-generators](./08-08-iterators-generators.py)
- [09 — decorators](./09-09-decorators.py)
- [10 — context-managers](./10-10-context-managers.py)
- [11 — type-hints](./11-11-type-hints.py)
- [12 — testing](./12-12-testing.py)
- [13 — data-structures-algorithms](./13-13-data-structures-algorithms.py)
- [14 — concurrency](./14-14-concurrency.py)
- [15 — networking](./15-15-networking.py)
- [16 — databases](./16-16-databases.py)
- [17 — web-development](./17-17-web-development.py)
- [18 — data-analysis](./18-18-data-analysis.py)
- [19 — visualization](./19-19-visualization.py)
- [20 — machine-learning-basics](./20-20-machine-learning-basics.py)
- [21 — design-patterns](./21-21-design-patterns.py)
- [22 — performance-optimization](./22-22-performance-optimization.py)
- [23 — cpython-internals](./23-23-cpython-internals.py)
- [24 — software-architecture](./24-24-software-architecture.py)
- [25 — production-best-practices](./25-25-production-best-practices.py)
