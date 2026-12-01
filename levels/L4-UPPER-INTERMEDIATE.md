# L4 — Upper-intermediate

## Goal
Choose Python abstractions and concurrency models based on behavior and workload.

## Learn
- Protocols, descriptors, decorators, lazy evaluation.
- Threading, multiprocessing, asyncio, queues, synchronization, cancellation.
- Timeouts, retries, bounded concurrency, backpressure.
- Architecture, dependency direction, profiling, performance.
- PostgreSQL, connection pools, transactions, integration tests.

## Evidence
- Async service with bounded outbound calls, cancellation, tests, logs.
- Measured comparison of sequential/thread/process/async workloads when relevant.
- Architecture decision record documenting trade-offs.

## Gate
Explain why the concurrency model fits the workload and demonstrate safe timeout/failure behavior.
