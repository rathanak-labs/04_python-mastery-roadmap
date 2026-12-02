# ADR-001: Standard-library WSGI and SQLite for the first vertical slice

- **Status:** Accepted for milestone 1
- **Context:** The capstone should provide a runnable, inspectable end-to-end service without requiring a database server or optional framework installation. The first milestone focuses on architecture boundaries, transaction correctness, input validation, and testability.
- **Decision:** Use a small WSGI adapter from the Python standard library and SQLite for local persistence. Keep HTTP parsing, application rules, and persistence in separate modules. Use a receipt ledger with a unique idempotency key and commit the inventory update and ledger insert atomically.
- **Consequences:** Setup is simple and tests can use temporary database files. SQLite serializes writers and is appropriate for a single-node learning deployment. The standard-library WSGI server is development-only. Before multi-instance deployment, evaluate PostgreSQL, a production WSGI server, schema migrations, observability, and operational recovery.
- **Revisit when:** the service needs multiple application instances, higher write concurrency, managed backups, role-based authorization, or production traffic.
