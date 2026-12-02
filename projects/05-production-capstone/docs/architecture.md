# Capstone Architecture

## Current request path

1. The WSGI adapter assigns or validates a bounded request-correlation ID.
2. The adapter enforces method/path, bearer authentication for writes, content type, and body-size limits.
3. The application use case normalizes and validates SKU, quantity, and idempotency key.
4. The use case hashes the normalized logical request; the token itself is never included.
5. The SQLite repository opens a connection and starts a write transaction using BEGIN IMMEDIATE.
6. The repository checks the idempotency ledger. A matching key/hash replays the stored result; a different hash conflicts.
7. A new receipt updates inventory and inserts the ledger record in one transaction.
8. The adapter returns a bounded JSON response and correlation ID; the JSON logger records response status and request ID.

## Dependency direction

~~~text
main -> config -> HTTP adapter -> application use case -> InventoryRepository
                                          |                    |
                                          v                    v
                                        domain             SQLite adapter
~~~

The domain types do not import HTTP or database modules. The HTTP adapter depends on the use case. The application depends on the InventoryRepository Protocol in capstone.ports. SQLiteInventoryRepository is the selected adapter, constructed by the composition root. A different adapter can satisfy the same structural contract without changing the use case.

## Persistence invariant

For each newly accepted receipt, the inventory increment and receipt-ledger insert commit together. If either write fails, the transaction rolls back. The unique idempotency key is enforced by SQLite, not merely by an in-memory check.

## Schema migration policy

Migrations are numbered SQL files. The database records each version, filename, and SHA-256 checksum. Each migration's DDL and its tracking row commit in the same transaction. An applied migration whose name or checksum changes causes startup to fail; schema evolution must add a new migration rather than editing history. The initial migration uses idempotent table creation so an existing milestone-1 database can be adopted without losing rows.

For a future multi-instance deployment, run migrations as a coordinated deployment job rather than allowing every application replica to race at startup.

## Concurrency model

SQLite's BEGIN IMMEDIATE obtains a reserved write lock before reading current stock, so competing writers cannot both calculate from the same stale quantity and overwrite one another. This serializes writers and is suitable for a small, single-node learning service. It is not a multi-node database architecture.

## Observability

JSON log records include UTC timestamp, severity, logger, message, request ID, and response status where available. The formatter emits only approved fields and never serializes the environment, authorization header, or request body. Database failures include exception details in server logs, so production log destinations must be access-controlled and have retention policies.

Metrics, distributed tracing, and rate limiting are still future hardening tasks.

## Known limitations

- Single shared bearer token; no end-user identity, roles, or per-resource authorization.
- Local development server only; production needs a supported WSGI server, TLS, process supervision, and deployment automation.
- No backup automation or restore drill yet.
- SQLite WAL and file storage assume a suitable local filesystem; do not place this database on an arbitrary network filesystem.

## Failure behavior

- Invalid request/configuration fails with a bounded error and does not mutate inventory.
- Database exceptions roll back the current transaction and produce a generic 503 response; detailed exception data goes to protected server logs.
- Repeating the same idempotency key and request is safe and returns the stored receipt result.
- Reusing a key for different request data returns 409.
