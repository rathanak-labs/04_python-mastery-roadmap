# Easy Practice Set

These six reference exercises operationalize the Level 2 topics listed in
[the progressive exercise roadmap](../README.md). They are intentionally small
and importable; the CLI is a module entry point rather than an installed
console-script entry point.

1. **JSON records:** parse a JSON array of objects and distinguish malformed
   JSON from a valid JSON document with the wrong shape.
2. **CSV records:** parse a header-based CSV document, validate row widths, and
   preserve values as strings.
3. **Comprehensions:** select records by status without mutating the input.
4. **Custom exceptions and generators:** process JSON Lines lazily, skip blank
   lines, and report the source line for invalid records.
5. **Custom iterator:** consume an iterable in fixed-size batches without
   reading ahead into the next batch.
6. **Runnable module:** expose a small JSON/CSV summary command through
   `python -m exercises.solutions.easy`.

## Contracts and error behavior

- Empty JSON text is invalid JSON. The JSON root must be a list and every
  element must be an object.
- Empty or whitespace-only CSV text represents zero records. A non-empty CSV
  document must have unique, non-empty column names. Every data row must have
  exactly the header width.
- CSV values remain strings; conversion to numbers or dates belongs in a
  separate validation step.
- JSON Lines ignores blank lines, but every non-blank line must contain one
  JSON object. Errors include the 1-based source line number.
- The batch iterator validates a positive integer batch size and does not
  consume elements beyond the current batch.
- File-system errors from the CLI are allowed to propagate; malformed content
  is reported as a clear data-format or record-validation error.

## Run

From the repository root:

```bash
python -m pytest tests/test_easy_solutions.py
python -m exercises.solutions.easy --format json path/to/records.json
python -m exercises.solutions.easy --format csv path/to/records.csv
```

The command prints a JSON object containing the number of records. The parsing
functions remain usable independently of the CLI.

## Complexity

Let n be the number of input characters, r the number of records, and b the
requested batch size.

- JSON and CSV parsing: O(n) time and O(n) memory for the materialized input
  and parsed records.
- Status filtering: O(r) time and O(k) output space for k matching records.
- JSON Lines iteration: O(n) total time; O(m) additional memory for the
  largest individual line/object, not the entire stream.
- BatchIterator: O(b) auxiliary space per returned batch; it advances only
  as the caller requests each batch.

## Design notes

- Parsing, transformation, iteration, and command-line I/O are separate
  responsibilities.
- Custom exceptions give callers a stable domain-level error category while
  preserving the original JSON or CSV exception as the cause when applicable.
- Comprehensions express a simple filter/transform; they should not hide
  validation or side effects.
- A generator is useful for a stream because it processes one line at a time.
  The custom iterator demonstrates the iterator protocol directly.
