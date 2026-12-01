from __future__ import annotations

import importlib.util
import subprocess
import sys
import pathlib

import pytest


ROOT = pathlib.Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "textbook" / "examples"

# These examples are safe to execute locally. The networking example only
# defines a function; it does not make a request unless explicitly called.
OPTIONAL_DEPENDENCIES = {
    "18-18-data-analysis.py": "pandas",
    "19-19-visualization.py": "matplotlib",
}


@pytest.mark.parametrize(
    "filename",
    [
        "01-python-fundamentals.py",
        "02-control-flow.py",
        "03-functions.py",
        "04-modules-and-packages.py",
        "05-object-oriented-programming.py",
        "06-06-file-handling.py",
        "07-07-exception-handling.py",
        "08-08-iterators-generators.py",
        "09-09-decorators.py",
        "10-10-context-managers.py",
        "11-11-type-hints.py",
        "12-12-testing.py",
        "13-13-data-structures-algorithms.py",
        "14-14-concurrency.py",
        "15-15-networking.py",
        "16-16-databases.py",
        "17-17-web-development.py",
        "18-18-data-analysis.py",
        "19-19-visualization.py",
        "20-20-machine-learning-basics.py",
        "21-21-design-patterns.py",
        "22-22-performance-optimization.py",
        "23-23-cpython-internals.py",
        "24-24-software-architecture.py",
        "25-25-production-best-practices.py",
    ],
)
def test_textbook_example_runs(filename: str, tmp_path: pathlib.Path) -> None:
    dependency = OPTIONAL_DEPENDENCIES.get(filename)
    if dependency and importlib.util.find_spec(dependency) is None:
        pytest.skip(f"optional dependency {dependency!r} is not installed")

    completed = subprocess.run(
        [sys.executable, str(EXAMPLES / filename)],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    assert completed.returncode == 0, (
        f"{filename} failed\n"
        f"stdout:\n{completed.stdout}\n"
        f"stderr:\n{completed.stderr}"
    )
