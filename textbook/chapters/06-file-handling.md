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
