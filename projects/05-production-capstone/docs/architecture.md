# Capstone Architecture

## Current request path

1. The WSGI adapter assigns or validates a bounded request-correlation ID.
2. The adapter enforces method/path, bearer authentication for writes, content type, and body-size limits.
3. The application use case normalizes and validates SKU, quantity, and idempotency key.
4. The use case hashes the normalized logical request; the token itself is never included.
5. The SQLite repository opens a connection and starts a write transaction using BEGIN IMMEDIATE.
6. The repository checks the idempotency ledger. A matching key/hash replays the stored result; a different hash conflicts.
7. A new receipt updates inventory and inserts the ledger record in one transaction.
8. The adapter returns a bounded JSON response and correlation ID.

## Dependency direction

~~~text
main -> config -> HTTP adapter -> application use case -> repository
                                          |                    |
                                          v                    v
                                        domain             SQLite
~~~

The domain types do not import HTTP or database modules. The HTTP adapter depends on the use case. The use case currently depends on the concrete SQLite repository; extracting a repository Protocol is a planned refactoring milestone.

## Persistence invariant

For each newly accepted receipt, the inventory increment and receipt-ledger insert commit together. If either write fails, the transaction rolls back. The unique idempotency key is enforced by SQLite, not merely by an in-memory check.

## Concurrency model

SQLite's BEGIN IMMEDIATE obtains a reserved write lock before reading current stock, so competing writers cannot both calculate from the same stale quantity and overwrite one another. This serializes writers and is suitable for a small, single-node learning service. It is not a multi-node database architecture.

## Known limitations

- Single shared bearer token; no end-user identity, roles, or per-resource authorization.
- No schema migration runner yet; initial schema creation is idempotent but production schema evolution needs versioned migrations.
- No metrics exporter, distributed tracing, rate limiting, or structured JSON log formatter yet.
- Local development server only; production needs a supported WSGI server, TLS, process supervision, and deployment automation.
- No backup automation or restore drill yet.
- SQLite WAL and file storage assume a suitable local filesystem; do not place this database on an arbitrary network filesystem.

## Failure behavior

- Invalid request/configuration fails with a bounded error and does not mutate inventory.
- Database exceptions roll back the current transaction and produce a generic 503 response; detailed exception data goes to protected server logs.
- Repeating the same idempotency key and request is safe and returns the stored receipt result.
- Reusing a key for different request data returns 409.
