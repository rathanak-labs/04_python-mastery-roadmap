"""Command-line interface for record-tools."""
from __future__ import annotations

import argparse
import json
from collections.abc import Sequence
from pathlib import Path

from record_tools import count_names


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Count names from a text file.")
    parser.add_argument("path", type=Path, help="UTF-8 file containing one name per line")
    args = parser.parse_args(argv)
    names = args.path.read_text(encoding="utf-8").splitlines()
    print(json.dumps(count_names(names), sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
