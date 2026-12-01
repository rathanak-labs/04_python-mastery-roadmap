"""Demonstrate imports and a safe executable module entry point."""

from pathlib import Path
import json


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
