# Project 05 — Production Capstone

Build and operate a small inventory service as a portfolio-grade production system. Each milestone leaves a runnable, tested system.

## Product scope

The service tracks stock by SKU and accepts stock receipts. Every write requires authentication and an idempotency key so a client can safely retry after an uncertain network outcome.

### First vertical slice

- Python 3.11+, standard library only; WSGI HTTP interface.
- Validated startup configuration; no secrets committed to source.
- SQLite persistence with transactional inventory and receipt-ledger writes.
- Idempotency keys replay the original result for the same request and return 409 if reused for different data.
- Bearer-token authentication for writes using hmac.compare_digest.
- Liveness/readiness endpoints, bounded request bodies, request IDs, and safe error responses.
- Automated tests for success, validation, authentication, replay, conflicts, readiness, and persistence.

## Run locally

From this directory:

~~~bash
python -m venv .venv
. .venv/bin/activate
python -m pip install -e .
export DATABASE_PATH="$PWD/inventory.db"
export API_TOKEN="replace-this-with-a-long-random-development-token"
python -m capstone.main
~~~

The local development server listens on 127.0.0.1:8000. It uses Python's development WSGI server; do not expose it directly to the public internet. Production deployment needs a maintained WSGI server, TLS termination, process supervision, and platform-specific secret injection.

Example requests:

~~~bash
curl -i http://127.0.0.1:8000/health/live
curl -i http://127.0.0.1:8000/health/ready
curl -i -X POST http://127.0.0.1:8000/v1/stock-receipts \
  -H "Authorization: Bearer $API_TOKEN" \
  -H "Content-Type: application/json" \
  -H "Idempotency-Key: receipt-demo-0001" \
  -d '{"sku":"WIDGET-01","quantity":12}'
curl -i http://127.0.0.1:8000/v1/inventory/WIDGET-01
~~~

Run tests from the repository root:

~~~bash
python -m pip install -e ".[dev]"
pytest -q tests/test_production_capstone.py
ruff check projects/05-production-capstone tests/test_production_capstone.py
~~~

## HTTP contract

| Method | Path | Purpose |
|---|---|---|
| GET | /health/live | Process liveness; independent of the database |
| GET | /health/ready | Database readiness |
| GET | /v1/inventory/{sku} | Read quantity; 404 for unknown SKU |
| POST | /v1/stock-receipts | Authenticated, idempotent stock receipt |

Receipt JSON:

~~~json
{"sku": "WIDGET-01", "quantity": 12}
~~~

A successful receipt returns its idempotency key, normalized SKU, accepted quantity, resulting stock, and whether the response was replayed. Repeating a key with the same payload returns the original result; using the key with different data returns 409 Conflict.

## Architecture

~~~text
HTTP client
    |
    v
WSGI application ---- configuration / auth / request bounds
    |
    v
ReceiveStock use case ---- domain validation and idempotency digest
    |
    v
SQLite repository ---- one transaction: inventory + receipt ledger
    |
    +---- inventory table
    +---- stock_receipts table (unique idempotency key)
~~~

The HTTP layer contains no SQL. The use case owns application rules. The repository owns persistence and transaction boundaries. Startup constructs dependencies explicitly.

See docs/architecture.md and docs/adr-001-storage-and-http.md.

## Milestones

1. **Working vertical slice:** configuration, domain, SQLite repository, WSGI API, tests. (Current)
2. **Hardening:** migration tooling, structured logging, metrics/tracing, rate limits, security review, dependency and build checks.
3. **Operations:** container image, production WSGI server, health probes, graceful shutdown, CI artifact, staging deployment.
4. **Recovery:** automated backup, restore drill, RPO/RTO, rollback and incident runbooks.
5. **Scale and evidence:** representative load test, p95/p99 latency and memory measurements, query plans, concurrency/failure drills.

Do not claim a later milestone is complete until there is runnable evidence for it.

## Security and operational boundaries

- The API token is a simple service credential for this learning project, not a complete identity or role system.
- Use a long random token from a secret manager in deployed environments; rotate and revoke it. Never commit or log it.
- The local WSGI server is for development only.
- SQLite suits a single-node first slice; multi-instance production should move to a managed database with a migration plan.
- Idempotency does not replace authorization, backups, reconciliation, or monitoring.
- Liveness and readiness are separate: a temporary database outage should not cause restart loops through liveness failures.

## Definition of done

Another developer can install the project, configure it without editing source, run tests, start it locally, exercise the HTTP contract, understand architectural boundaries, and explain known production limitations. Each later milestone adds verifiable deployment and recovery evidence.
