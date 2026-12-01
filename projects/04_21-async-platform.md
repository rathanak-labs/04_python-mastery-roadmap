# 04_21 — Async Service Platform

**Level:** L4–L5. **Stack:** asyncio, FastAPI, async HTTP client, pytest.

## Goal
Perform concurrent I/O with bounded resource use and predictable cancellation.

## Requirements
- Async API orchestrates several external I/O calls.
- Concurrency is bounded with semaphores or a worker pool.
- Every network operation has a timeout and explicit error handling.
- Cancellation propagates correctly; cleanup occurs.
- Transient retries are bounded and use backoff; side effects are idempotent.
- Logs include request context without leaking secrets.
- Graceful shutdown handles in-flight work intentionally.

## Experiments
Compare sequential and concurrent latency; saturate the concurrency limit; simulate slow/failing upstreams; cancel requests; inspect resource use.

## Acceptance criteria
- [ ] Bounded concurrency and timeouts are tested.
- [ ] Cancellation and shutdown are tested.
- [ ] Retry behavior cannot create unbounded work.
- [ ] Partial success and failure responses are documented.
- [ ] Measurements include workload and environment.
