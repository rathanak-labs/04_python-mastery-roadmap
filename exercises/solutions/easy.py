"""Reference solutions for the Level 2 easy practice set.

Parsing and iteration are kept independent of command-line I/O so callers can
reuse the functions and tests can exercise them deterministically.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
from collections.abc import Iterable, Iterator, Mapping, Sequence
from itertools import islice
from pathlib import Path
from typing import Generic, TypeVar


class DataFormatError(ValueError):
    """Raised when serialized input cannot be parsed as the expected format."""


class RecordValidationError(ValueError):
    """Raised when parsed input has a valid format but an invalid record."""

    def __init__(self, message: str, *, record_number: int) -> None:
        super().__init__(f"record {record_number}: {message}")
        self.record_number = record_number


def load_json_records(source: str) -> list[dict[str, object]]:
    """Parse a JSON array containing only JSON objects."""
    try:
        payload = json.loads(source)
    except json.JSONDecodeError as exc:
        raise DataFormatError("input is not valid JSON") from exc

    if not isinstance(payload, list):
        raise RecordValidationError("JSON root must be an array", record_number=1)

    records: list[dict[str, object]] = []
    for number, item in enumerate(payload, start=1):
        if not isinstance(item, dict):
            raise RecordValidationError(
                "each JSON array item must be an object",
                record_number=number,
            )
        records.append(dict(item))
    return records


def parse_csv_records(source: str) -> list[dict[str, str]]:
    """Parse CSV rows using the first row as unique, non-empty column names."""
    if not source.strip():
        return []

    reader = csv.reader(io.StringIO(source, newline=""), strict=True)
    try:
        headers = next(reader)
        normalized_headers = [header.strip() for header in headers]
        if not normalized_headers or any(not header for header in normalized_headers):
            raise DataFormatError("CSV headers must be non-empty")
        if len(set(normalized_headers)) != len(normalized_headers):
            raise DataFormatError("CSV headers must be unique")

        records: list[dict[str, str]] = []
        for row_number, row in enumerate(reader, start=2):
            if len(row) != len(normalized_headers):
                raise RecordValidationError(
                    f"expected {len(normalized_headers)} fields, got {len(row)}",
                    record_number=row_number,
                )
            records.append(dict(zip(normalized_headers, row, strict=True)))
        return records
    except csv.Error as exc:
        raise DataFormatError("input is not valid CSV") from exc
    except StopIteration:
        return []


def select_records_by_status(
    records: Iterable[Mapping[str, object]],
    status: str,
) -> list[dict[str, object]]:
    """Return copies of records whose status exactly matches the requested value."""
    return [dict(record) for record in records if record.get("status") == status]


def iter_json_lines(lines: Iterable[str]) -> Iterator[dict[str, object]]:
    """Yield one JSON object per non-blank line, reporting 1-based line numbers."""
    for line_number, line in enumerate(lines, start=1):
        if not line.strip():
            continue
        try:
            record = json.loads(line)
        except json.JSONDecodeError as exc:
            raise DataFormatError(f"invalid JSON on line {line_number}") from exc
        if not isinstance(record, dict):
            raise RecordValidationError(
                "JSON Lines entries must be objects",
                record_number=line_number,
            )
        yield record


T = TypeVar("T")


class BatchIterator(Iterator[list[T]], Generic[T]):
    """Yield fixed-size lists from an iterable without reading ahead."""

    def __init__(self, items: Iterable[T], batch_size: int) -> None:
        if isinstance(batch_size, bool) or not isinstance(batch_size, int):
            raise TypeError("batch_size must be an integer")
        if batch_size < 1:
            raise ValueError("batch_size must be at least 1")
        self._items = iter(items)
        self._batch_size = batch_size

    def __iter__(self) -> BatchIterator[T]:
        return self

    def __next__(self) -> list[T]:
        batch = list(islice(self._items, self._batch_size))
        if not batch:
            raise StopIteration
        return batch


def main(argv: Sequence[str] | None = None) -> int:
    """Run a small JSON/CSV record-count command."""
    parser = argparse.ArgumentParser(description="Count records in a JSON or CSV file.")
    parser.add_argument("--format", choices=("json", "csv"), required=True)
    parser.add_argument("path", type=Path)
    args = parser.parse_args(argv)

    source = args.path.read_text(encoding="utf-8")
    records = (
        load_json_records(source)
        if args.format == "json"
        else parse_csv_records(source)
    )
    print(json.dumps({"record_count": len(records)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
