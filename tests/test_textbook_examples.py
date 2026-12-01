# ruff: noqa: I001
import importlib.util
import pathlib
import subprocess
import sys
import tempfile
import unittest


ROOT = pathlib.Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "textbook" / "examples"

EXAMPLE_FILES = [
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
]

OPTIONAL_DEPENDENCIES = {
    "18-18-data-analysis.py": "pandas",
    "19-19-visualization.py": "matplotlib",
    "20-20-machine-learning-basics.py": "sklearn",
}


class TextbookExampleTests(unittest.TestCase):
    def run_example(self, filename: str) -> None:
        dependency = OPTIONAL_DEPENDENCIES.get(filename)
        if dependency and importlib.util.find_spec(dependency) is None:
            self.skipTest(f"optional dependency {dependency!r} is not installed")

        with tempfile.TemporaryDirectory() as working_directory:
            completed = subprocess.run(
                [sys.executable, str(EXAMPLES / filename)],
                cwd=working_directory,
                capture_output=True,
                text=True,
                timeout=30,
                check=False,
            )

        self.assertEqual(
            completed.returncode,
            0,
            (
                f"{filename} failed\n"
                f"stdout:\n{completed.stdout}\n"
                f"stderr:\n{completed.stderr}"
            ),
        )


def make_example_test(filename: str):
    def test_example(self: TextbookExampleTests) -> None:
        self.run_example(filename)

    test_example.__name__ = f"test_{filename.replace('-', '_').replace('.', '_')}"
    return test_example


for example_filename in EXAMPLE_FILES:
    generated_method = make_example_test(example_filename)
    setattr(TextbookExampleTests, generated_method.__name__, generated_method)
