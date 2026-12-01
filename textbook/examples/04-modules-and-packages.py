"""Demonstrate imports and a safe executable module entry point."""

import importlib
import json
import sys
import tempfile
from pathlib import Path


def load_json(path: Path) -> dict:
    """Load a JSON object from a UTF-8 file."""
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("expected a JSON object")
    return data


def main() -> int:
    example = Path(__file__).with_name("sample.json")
    example.write_text(
        json.dumps({"module": "json", "active": True}),
        encoding="utf-8",
    )
    try:
        print(load_json(example))
    finally:
        example.unlink(missing_ok=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


# Isolated package-import experiment: caching and relative imports.


def verify_import_cache_and_package_context() -> None:
    with tempfile.TemporaryDirectory() as temporary_directory:
        root = Path(temporary_directory)
        package = root / "sample_import_package"
        package.mkdir()
        (package / "__init__.py").write_text(
            "from .helpers import add\n",
            encoding="utf-8",
        )
        (package / "helpers.py").write_text(
            "def add(left, right):\n"
            "    return left + right\n",
            encoding="utf-8",
        )

        sys.path.insert(0, temporary_directory)
        try:
            importlib.invalidate_caches()
            first_import = importlib.import_module("sample_import_package")
            second_import = importlib.import_module("sample_import_package")
            helper_module = importlib.import_module(
                "sample_import_package.helpers"
            )

            assert first_import is second_import
            assert first_import.add is helper_module.add
            assert first_import.add(2, 3) == 5
        finally:
            sys.path.remove(temporary_directory)
            for module_name in tuple(sys.modules):
                if module_name == "sample_import_package" or module_name.startswith(
                    "sample_import_package."
                ):
                    del sys.modules[module_name]


verify_import_cache_and_package_context()
