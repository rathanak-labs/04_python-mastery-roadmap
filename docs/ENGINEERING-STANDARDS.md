# Engineering Standards

- Readability: PEP 8, descriptive names, focused functions.
- Correctness: validate boundaries and encode invariants in domain logic and database constraints.
- Testing: cover behavior, boundaries, errors, and integration seams.
- Typing: annotate public interfaces and run a checker where useful.
- Security: least privilege, parameterized SQL, TLS verification, secret management, safe logs.
- Maintainability: composition, clear module boundaries, small public APIs, documented decisions.
- Performance: measure first; record workload, environment, baseline, and result.
- Operations: structured logs, health/readiness, metrics, backups, migrations, rollback, incident notes.
