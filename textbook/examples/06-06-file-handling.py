import csv
import json
import os
import tempfile
from io import StringIO
from pathlib import Path


def atomic_write_text(path: Path, content: str) -> None:
    """Replace a text file without exposing a partially written destination."""
    temporary_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            newline="",
            dir=path.parent,
            delete=False,
        ) as stream:
            temporary_path = Path(stream.name)
            stream.write(content)

        os.replace(temporary_path, path)
        temporary_path = None
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)


with tempfile.TemporaryDirectory() as temporary_directory:
    root = Path(temporary_directory)

    # Explicit encoding turns Unicode text into a predictable byte sequence.
    text_path = root / "greeting.txt"
    text_path.write_text("Hello, café\n", encoding="utf-8")
    assert text_path.read_bytes() == "Hello, café\n".encode()
    assert text_path.read_text(encoding="utf-8") == "Hello, café\n"

    # Append preserves old content; exclusive creation refuses to overwrite.
    with text_path.open("a", encoding="utf-8") as stream:
        stream.write("Welcome\n")
    assert text_path.read_text(encoding="utf-8") == "Hello, café\nWelcome\n"
    try:
        text_path.open("x", encoding="utf-8")
    except FileExistsError:
        pass
    else:
        raise AssertionError("exclusive creation must reject an existing path")

    # Binary mode reads and writes bytes without text decoding.
    binary_path = root / "payload.bin"
    payload = bytes([0, 1, 127, 255])
    binary_path.write_bytes(payload)
    assert binary_path.read_bytes() == payload

    # The text-stream position is a cookie to save and restore.
    memory_stream = StringIO("alpha\nbeta\n")
    first_line = memory_stream.readline()
    saved_position = memory_stream.tell()
    second_line = memory_stream.readline()
    memory_stream.seek(saved_position)
    assert memory_stream.readline() == second_line
    assert first_line == "alpha\n"

    # CSV handles commas, quotes, and embedded newlines correctly.
    csv_path = root / "people.csv"
    with csv_path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=["name", "note"])
        writer.writeheader()
        writer.writerow({"name": "Ada", "note": 'likes "quoted", comma text'})
        writer.writerow({"name": "Grace", "note": "first line\nsecond line"})

    with csv_path.open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    assert rows == [
        {"name": "Ada", "note": 'likes "quoted", comma text'},
        {"name": "Grace", "note": "first line\nsecond line"},
    ]

    # JSON parsing gives Python values; validate the expected structure.
    record = {"name": "Ada", "active": True}
    json_path = root / "record.json"
    json_path.write_text(json.dumps(record), encoding="utf-8")
    loaded = json.loads(json_path.read_text(encoding="utf-8"))
    assert loaded == record
    assert isinstance(loaded["name"], str)
    assert isinstance(loaded["active"], bool)

    # Stream records rather than materializing every line at once.
    log_path = root / "events.log"
    log_path.write_text("INFO started\nERROR failed\nINFO stopped\n", encoding="utf-8")
    error_lines = []
    with log_path.open(encoding="utf-8") as stream:
        for line_number, line in enumerate(stream, start=1):
            if "ERROR" in line:
                error_lines.append((line_number, line.rstrip()))
    assert error_lines == [(2, "ERROR failed")]

    # Replace the destination only after the complete temporary write closes.
    config_path = root / "config.txt"
    config_path.write_text("old value\n", encoding="utf-8")
    atomic_write_text(config_path, "new value\n")
    assert config_path.read_text(encoding="utf-8") == "new value\n"

print("file handling examples passed")
