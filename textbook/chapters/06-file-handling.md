# Chapter 06 — File Handling

**Level:** Beginner to intermediate · **Prerequisites:** Chapters 01–05 · **Python:** 3.11+

## Learning outcomes
Read and write text and binary files safely, choose encodings and paths explicitly, explain buffering and cursor state, use context managers, and process large files without loading them entirely into memory.

## 1. Why file handling exists
A program's memory is temporary. Files provide persistent storage and a way to exchange data with other programs. A file API must manage an operating-system resource, track a cursor, translate bytes to text when requested, and handle failures such as missing files or permission errors.

The core distinction is **text versus bytes**:
- Text is decoded characters. An encoding such as UTF-8 maps bytes to Unicode text.
- Binary data is raw bytes and must not be decoded unless its format defines an encoding.

## 2. Paths are not just strings
Use pathlib.Path to compose paths and inspect filesystem objects:

~~~python
from pathlib import Path

data_dir = Path("data")
data_dir.mkdir(exist_ok=True)
report_path = data_dir / "report.txt"
~~~

The slash operator joins path components using platform-appropriate rules. A relative path is interpreted relative to the process's current working directory, not necessarily the script's directory. For stable application paths, deliberately choose a base directory, such as a configuration directory or Path(__file__).resolve().parent.

## 3. Read and write text safely

~~~python
from pathlib import Path

path = Path("notes.txt")
path.write_text("Python\nFiles\n", encoding="utf-8")

text = path.read_text(encoding="utf-8")
print(text)
~~~

Line-by-line:
1. Path("notes.txt") creates a path object; it does not create the file.
2. write_text opens, writes, and closes the file internally.
3. encoding="utf-8" makes the byte-to-text representation explicit.
4. read_text reads the content and decodes it with the same encoding.
5. The returned value is a Python str, not bytes.

For large files, stream lines:

~~~python
with Path("large.log").open(encoding="utf-8") as stream:
    for line_number, line in enumerate(stream, start=1):
        if "ERROR" in line:
            print(line_number, line.rstrip())
~~~

This keeps memory use roughly bounded by the current line and processing state rather than the entire file size.

## 4. The with statement and resource lifetime
Opening a file acquires an OS resource. If an exception occurs before close, an unclosed file can leak a descriptor and buffered data may not be flushed. A context manager guarantees cleanup after successful entry:

~~~python
with open("report.txt", "w", encoding="utf-8") as stream:
    stream.write("completed\n")
~~~

The with statement calls the manager's __enter__, executes the suite, and then calls __exit__. The exit method runs during exception unwinding too. Do not rely on garbage collection timing to close files.

## 5. Binary files
Use binary mode for images, archives, compressed data, and other non-text formats:

~~~python
from pathlib import Path

payload = bytes([0, 1, 2, 255])
Path("sample.bin").write_bytes(payload)
assert Path("sample.bin").read_bytes() == payload
~~~

In binary mode, read/write values are bytes-like objects. No text encoding or newline translation is applied.

## 6. Structured formats: JSON and CSV
Do not invent a custom delimiter format when a standard format fits:

~~~python
import json
from pathlib import Path

record = {"id": 7, "active": True}
path = Path("record.json")
path.write_text(json.dumps(record, indent=2), encoding="utf-8")
loaded = json.loads(path.read_text(encoding="utf-8"))
assert loaded == record
~~~

JSON represents common data values, not arbitrary Python objects. Validate data after parsing because external input may be malformed or have the wrong shape. For CSV, use csv.reader or csv.DictReader rather than splitting on commas: quoted fields can contain commas and newlines.

## 7. Internals: buffering, cursor, descriptor
A Python file object wraps a lower-level file descriptor and may buffer data. The object tracks its current position. Buffered writes may not reach storage until flush or close. The context manager closes the stream, which flushes buffered output when possible.

~~~text
Python file object
  |-- encoding / decoding (text mode)
  |-- buffer
  |-- cursor position
  |
OS file descriptor
  |
filesystem
~~~

A file descriptor is an OS-level handle, not a Python object. The Python wrapper owns the responsibility for using and closing it.

## 8. Atomic writes and durability
For important configuration or state files, writing directly over the destination can leave a partial file if the process fails. A common safer pattern is write a temporary file in the same directory, flush/close it, then replace the destination with Path.replace or os.replace. Exact crash-durability guarantees depend on the operating system and filesystem; atomic replacement is not the same as a database transaction.

## 9. Common mistakes
- Omitting encoding and relying on machine defaults.
- Assuming a relative path is relative to the source file.
- Reading a multi-gigabyte file with read() when streaming is appropriate.
- Forgetting to close streams.
- Treating binary bytes as text without decoding.
- Using split(",") to parse CSV.
- Trusting unvalidated JSON from an external source.
- Building paths from untrusted user input without restricting traversal.

## 10. Best practices, complexity, and security
Use with for resource management. Specify text encodings. Stream large inputs. Validate parsed structures. Avoid unsafe deserialization of untrusted data; do not use pickle for untrusted files. Treat filenames and paths as untrusted input in web applications. Reading n bytes is O(n) time; reading the entire file requires O(n) memory, while line streaming can use O(k) memory where k is the largest line plus processing state.

Use pathlib for filesystem paths, text mode for human-readable encoded data, and binary mode for raw bytes. Do not use local files as a substitute for a transactional database when concurrent writes and consistency matter.

## 11. Language comparison
- **C:** uses file descriptors and FILE streams; Python wraps resources in file objects and context managers.
- **Java:** try-with-resources has a similar deterministic cleanup purpose to Python with.
- **JavaScript:** Node streams support chunked asynchronous I/O; Python offers file iterators and async libraries for specific cases.
- **PHP:** file functions and streams provide access; Python's with protocol gives a general cleanup abstraction.

## 12. Practice lab
1. Copy a text file while preserving UTF-8.
2. Count lines and words in a large file by streaming.
3. Read/write JSON and validate required keys and value types.
4. Parse a CSV file with quoted commas.
5. Implement a safe replace-based configuration update.

**Challenge:** build a log analyzer that streams a large log, counts severity levels, reports malformed lines, and writes a JSON summary. Measure peak memory and explain why it scales with line size rather than total file size.

## Interview check
- Text mode versus binary mode?
- Why specify encoding?
- What does a context manager guarantee?
- Why stream a large file?
- Why is pickle unsafe for untrusted data?

## Further reading
- [Reading and writing files](https://docs.python.org/3/tutorial/inputoutput.html#reading-and-writing-files)
- [pathlib](https://docs.python.org/3/library/pathlib.html)
- [io and text encodings](https://docs.python.org/3/library/io.html)
- [csv](https://docs.python.org/3/library/csv.html)
- [json](https://docs.python.org/3/library/json.html)

## 13. Line-by-line worked lab: streaming a text file

~~~python
from pathlib import Path

path = Path("events.log")
with path.open(encoding="utf-8") as stream:
    for line_number, line in enumerate(stream, start=1):
        if "ERROR" in line:
            print(line_number, line.rstrip())
~~~

1. Import Path, a filesystem path abstraction.
2. Construct a relative path. It is resolved against the current working directory.
3. open the file in text-read mode and decode bytes as UTF-8.
4. The with statement owns the stream lifetime; the file closes after the block even if its body raises.
5. Iterating the stream reads one line at a time instead of loading the whole file.
6. enumerate pairs each line with a one-based line number.
7. The membership test searches the current line.
8. rstrip removes trailing whitespace/newline characters before printing.

**Memory:** the stream buffer and current line are retained during iteration; no list of every line is constructed. Time is O(n) in bytes read; extra memory is bounded by buffering and the largest line.
## Study checkpoint

**Key takeaways**
- Text is decoded bytes; binary mode exposes bytes directly.
- Explicit encoding and pathlib make file handling more portable.
- with makes resource lifetime visible and cleanup reliable.

**Flashcards**
- Q: Why specify UTF-8? A: To make byte/text decoding explicit and portable.
- Q: What does with guarantee after successful entry? A: The context manager's exit protocol runs when leaving the block.
- Q: When stream a file? A: When the whole input need not fit in memory.

**Mini quiz**
1. Why is splitting a CSV line on commas unsafe?
2. What is the difference between a path and an open file object?
3. What can atomic replacement protect against, and what does it not guarantee?


## 14. File modes: choose the operation deliberately

The mode passed to `open()` controls whether a stream reads, writes, appends, or creates a file. It also controls whether Python performs text decoding/encoding.

| Mode | Meaning | Important behavior |
|---|---|---|
| `"r"` | Read text | File must exist; cursor starts at the beginning |
| `"w"` | Write text | Creates or truncates an existing file |
| `"a"` | Append text | Creates if missing; writes go to the end |
| `"x"` | Exclusive create | Fails if the destination already exists |
| `"rb"` / `"wb"` | Read/write bytes | No text decoding or newline translation |
| `"r+"` | Read and write | Existing file required; does not truncate |
| `"w+"` | Read and write | Creates or truncates |
| `"a+"` | Read and append | Writes append; reads use the current cursor |

A mode can include `b` for binary or `t` for text; text is the default. The `+` modifier enables both reading and writing. Avoid `"w"` when existing content must be preserved: truncation happens when the file is opened, before the first call to `write()`.

**Creation safety:** `"x"` is useful when overwriting an existing file would be a bug. It performs an exclusive-create operation; do not emulate this with “check whether it exists, then open,” because another process could create the file between those two operations (a time-of-check/time-of-use race).

## 15. Text encoding, decoding, and newline translation

A text stream is a transformation layer over bytes:

```text
file bytes --decode(encoding)--> Python str
Python str  --encode(encoding)--> file bytes
```

UTF-8 is a strong default for interoperable text, but the correct encoding is ultimately determined by the file's format or contract. If bytes are decoded with the wrong encoding, Python may raise `UnicodeDecodeError` or produce incorrect text when an error-handling mode permits replacement.

Text mode also has newline handling. With the default `newline=None`, universal-newline input recognizes common line endings and translates them to `\n` in returned strings. Output translates `\n` to the platform's text newline. Passing `newline=""` enables universal-newline recognition without translating the line endings. Binary mode performs neither operation.

For CSV, open with `newline=""`: the `csv` module needs to control newline handling itself, especially for quoted fields containing embedded newlines.

## 16. Buffering, flush, and the difference between close and durability

A write may pass through several layers:

```text
your write() call
      |
      v
Python text wrapper (encoding / newline handling)
      |
      v
buffered binary stream
      |
      v
operating-system file descriptor
      |
      v
filesystem and storage device
```

Buffering reduces the number of lower-level writes. `flush()` asks Python to push its buffered data to the underlying stream; `close()` flushes and releases the stream resource. Neither operation alone is a universal promise that data has physically reached durable storage. For stronger durability requirements, operating-system facilities such as `os.fsync()` may be needed, and the exact guarantees depend on the platform and filesystem.

Do not call `flush()` after every tiny write without a reason: it can defeat buffering and reduce throughput. Prefer one clear ownership boundary with `with`; explicitly flush only when another reader must observe buffered output before the stream closes.

## 17. Cursor state: tell, seek, and read sizes

An open stream has a current position. A read advances it; a write usually advances it too. `tell()` reports the current position, and `seek()` changes it.

For binary streams, positions are byte offsets. For text streams, the value returned by `tell()` should be treated as an opaque position cookie: save it and pass it back to `seek()`, rather than assuming it is a character count or byte offset. Text decoding and newline translation make that distinction important.

```python
from io import StringIO

stream = StringIO("alpha\nbeta\n")
first = stream.readline()
position = stream.tell()
second = stream.readline()
stream.seek(position)
assert stream.readline() == second
```

The example uses an in-memory text stream to isolate cursor behavior from filesystem concerns. In real files, seekability depends on the underlying object; pipes and sockets generally do not support arbitrary repositioning.

## 18. Correct CSV handling and data validation

CSV is a family of conventions, not simply “values separated by commas.” Quoting, embedded commas, quotes, and newlines make manual `split(",")` parsing incorrect. Use the standard library:

```python
import csv
from pathlib import Path

with Path("people.csv").open(
    "w", encoding="utf-8", newline=""
) as stream:
    writer = csv.DictWriter(stream, fieldnames=["name", "note"])
    writer.writeheader()
    writer.writerow({"name": "Ada", "note": "likes commas, too"})

with Path("people.csv").open(
    encoding="utf-8", newline=""
) as stream:
    rows = list(csv.DictReader(stream))
```

The `csv` reader returns strings. Convert and validate values at the application boundary: check required columns, parse numbers and dates explicitly, and decide how malformed rows should be reported. A syntactically valid CSV row can still violate your domain rules.

For large CSV inputs, iterate the reader instead of wrapping it in `list()`. Materializing every row changes memory use from streaming-scale to proportional to the complete dataset.

## 19. Safer replacement: temporary file, then replace

When updating a small configuration file, avoid exposing a half-written destination. A common pattern is:

1. Create a temporary file in the destination directory.
2. Write the complete new content.
3. Flush and close the temporary file.
4. Replace the destination with `os.replace()`.
5. Remove the temporary file if the operation fails before replacement.

Keeping the temporary file in the same directory usually keeps the replacement on the same filesystem, which is important for atomic rename semantics. Atomic visibility means readers generally see either the old name target or the new one, not a partially copied file. It does **not** provide multi-file transactions, protect against every power-loss scenario, or replace database transaction guarantees.

For critical data, define the required failure model first: process crash, machine crash, concurrent writers, and storage failure are different cases. Add appropriate synchronization and durability operations rather than assuming one rename solves all of them.

## 20. Resource and path safety in real applications

A path is a name interpreted by the filesystem, not proof that the target is safe. In a server, do not concatenate an untrusted filename onto a trusted directory and assume it stays inside that directory. Resolve and validate the candidate against an allowed root, account for symlinks and platform-specific path rules, and use restrictive permissions where appropriate. For security-sensitive operations, path validation followed by a later open can still have race conditions; use APIs and directory-handle strategies appropriate to the threat model.

A file object should have one clear owner responsible for closing it. Avoid returning an already-open stream from a function unless the API explicitly transfers ownership to the caller. Prefer returning a path or parsed value for simple helpers, or document the lifetime and ownership of a stream.

## 21. Additional labs, interview prompts, and review

**Labs**
1. Demonstrate `"w"`, `"a"`, and `"x"` in a temporary directory; assert which operations preserve, append, truncate, or reject.
2. Write text containing non-ASCII characters as UTF-8, inspect the bytes, and decode them back.
3. Use `tell()` and `seek()` to revisit a position in a text stream without assuming the cookie is a byte offset.
4. Round-trip CSV containing commas, quotes, and embedded newlines using `newline=""`.
5. Implement a temporary-file replacement helper and test both success and cleanup after a simulated write failure.

**Interview prompts**
- Why is `"w"` dangerous when you need to preserve existing data?
- Why does the CSV module recommend opening files with `newline=""`?
- What is the difference between `flush()`, `close()`, and durable storage?
- Why is a text stream's `tell()` result not necessarily a byte offset?
- What race can occur in “check exists, then create” logic?
- What does atomic replacement guarantee, and what does it not guarantee?

**Flashcards**
- Q: What does `"x"` do? A: Creates a new file exclusively and fails if it already exists.
- Q: What does `newline=""` do for CSV? A: Lets the CSV module handle newline conventions without text-layer newline translation.
- Q: Is `flush()` a disk-durability guarantee? A: No; it flushes Python's buffers to the underlying stream.
- Q: What is a text-stream position cookie? A: A position token to save and restore with `seek()`, not a general-purpose byte or character count.
- Q: Why use a temp file in the destination directory? A: It makes same-filesystem replacement more likely and avoids exposing partially written destination content.

**Mini quiz**
1. Which mode should be used to fail rather than overwrite when creating a new file?
2. Why should CSV not be parsed using `line.split(",")`?
3. What does `seek(tell_value)` allow you to do?
4. Does `close()` prove the bytes survived sudden power loss?
5. Why is a “check path, then open path” sequence potentially unsafe?

**Challenge extension:** build a CSV-to-JSONL converter that validates required columns, reports malformed rows with line numbers, streams input and output, and writes the result using temporary-file replacement. State its time and space complexity and explain what happens if validation fails halfway through.
