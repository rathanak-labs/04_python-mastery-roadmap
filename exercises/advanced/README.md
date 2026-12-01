# Advanced Practice Set

1. Async worker pool with bounded queue, timeout, cancellation.
2. Webhook endpoint with signature verification and idempotency.
3. PostgreSQL transaction with competing updates and constraints.
4. Profile a slow endpoint and document before/after evidence.
5. Adapter-based integration with contract tests.
6. Architecture decision records for a modular monolith.
7. Structured logs, metrics, readiness, and recovery notes.

State assumptions and failure modes explicitly.

## Exercise 1 — Async worker pool

### Contract and assumptions

The reference API is implemented in `exercises/solutions/advanced.py` as
`AsyncWorkerPool`.

- Worker count and queue capacity must be positive integers. Booleans are
  rejected even though `bool` subclasses `int`.
- Queue capacity bounds waiting entries, not active jobs or the number of
  producer tasks. Applications must also bound concurrent submitters.
- `submit(operation)` waits for queue capacity and then waits for the final
  outcome. The optional job timeout starts when a worker begins execution; it
  does not include queue wait time.
- Each call returns a `JobResult` containing a job ID and either a value, an
  ordinary exception, or a timeout marker. Returning `None` is a valid success.
- Ordinary operation exceptions are recorded and do not terminate workers.
- Normal context exit stops accepting new submissions, drains accepted work,
  then stops workers.
- `cancel()` forces active worker cancellation and settles queued submissions
  with `CancelledError`.
- Python 3.11 `TaskGroup` and `asyncio.timeout` provide structured task
  ownership and per-operation deadlines.

### Failure modes and limitations

- A coroutine that suppresses cancellation may delay forced shutdown.
- Blocking synchronous work inside a coroutine blocks the event loop; use an
  executor or process for blocking or CPU-heavy operations.
- An unbounded number of producer tasks waiting in `submit()` can still
  consume unbounded memory despite the bounded work queue.
- This educational pool intentionally does not implement retries, persistence,
  fairness guarantees, or crash recovery.
- A pool instance is single-use and must be entered once as an async context
  manager.

### Tests and complexity

Run the tests with:

```bash
python -m pytest tests/test_advanced_solutions.py
```

For `J` submitted jobs, `W` workers, and queue capacity `Q`, the pool owns
`O(W)` worker tasks, at most `O(Q)` waiting queue entries, and up to
`O(W)` active job state. Queue insertion/removal are expected `O(1)`.
Overall processing time depends on job durations and external I/O. Async
concurrency does not make CPU-bound Python code execute in parallel.
