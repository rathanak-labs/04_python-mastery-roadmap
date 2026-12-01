import json
from pathlib import Path

path = Path("example-data.json")
record = {"name": "Ada", "active": True}
path.write_text(json.dumps(record), encoding="utf-8")
loaded = json.loads(path.read_text(encoding="utf-8"))
assert loaded == record
path.unlink()  # clean up the demonstration file
