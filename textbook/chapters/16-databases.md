# Chapter 16 — Databases

**Level:** Intermediate to advanced · **Prerequisites:** Chapters 01–15 · **Python:** 3.11+

## Learning outcomes
Model relational data, write safe SQL, understand keys/indexes/transactions, use sqlite3, inspect query performance, and know where an ORM helps or hides important database behavior.

## 1. Why databases exist
In-memory Python objects disappear when a process exits and are not naturally coordinated across multiple application instances. A database provides durable storage, concurrent access control, constraints, transactions, and query capabilities.

A relational database stores data in tables with rows and columns. Tables represent entities/relationships; keys connect records. SQL describes what data is needed, while the database engine chooses an execution plan.

## 2. Model the data before writing queries
For an inventory system:
- products(id, sku, name)
- stock(id, product_id, warehouse_id, quantity)
- warehouses(id, name)

Use primary keys to identify rows, foreign keys to enforce relationships, UNIQUE constraints for identifiers such as SKU, and CHECK constraints for domain limits when supported. Normalize repeated facts so updates do not create inconsistent copies. Denormalization can be appropriate for measured read performance, but it creates synchronization responsibilities.

## 3. Parameterized SQL prevents injection

~~~python
import sqlite3

with sqlite3.connect(":memory:") as connection:
    connection.execute(
        "CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT NOT NULL)"
    )
    connection.execute(
        "INSERT INTO users (name) VALUES (?)",
        ("Ada",),
    )
    row = connection.execute(
        "SELECT name FROM users WHERE id = ?",
        (1,),
    ).fetchone()
    assert row == ("Ada",)
~~~

The question mark is a parameter placeholder. The driver binds the value separately from the SQL structure. Never build SQL by interpolating untrusted values into the query string. Placeholders protect values, not table/column identifiers; dynamic identifiers require allow-lists or safe identifier composition provided by the database library.

## 4. Transactions and ACID
A transaction groups operations into a unit with database guarantees:
- **Atomicity:** all changes in the transaction commit, or none do.
- **Consistency:** constraints and rules remain satisfied.
- **Isolation:** concurrent transactions are controlled according to the isolation level.
- **Durability:** committed changes survive failures according to the database's durability guarantees.

~~~python
with sqlite3.connect("shop.db") as connection:
    connection.execute(
        "UPDATE stock SET quantity = quantity - ? WHERE product_id = ?",
        (2, 7),
    )
    connection.execute(
        "INSERT INTO stock_movements(product_id, delta) VALUES (?, ?)",
        (7, -2),
    )
~~~

Read the connection context-manager contract for your Python/database version: context-manager exit handles transaction commit/rollback behavior, but does not necessarily close the connection object. Use explicit close or a dedicated connection-lifetime wrapper. Transaction APIs and defaults differ across database drivers and versions.

A transaction should be short. Do not keep it open while waiting for a user or calling a slow remote API. Long transactions hold locks or snapshots and can reduce throughput.

## 5. Isolation and concurrency
Two transactions can read/write the same records. Isolation levels govern which anomalies are possible, such as dirty reads, non-repeatable reads, and phantom reads. The exact guarantees and supported levels differ among engines. A correct application may need constraints, row locks, optimistic version checks, or serializable transactions depending on the invariant.

Do not assume “read then write” is atomic. If two requests both read quantity=1 and then decrement it, both may act on stale state. Enforce the invariant in one atomic statement or transaction and check affected row counts.

## 6. Indexes and query plans
An index is an additional data structure that helps locate rows without scanning every row. It improves some reads but costs storage and slows writes/updates. Index columns used in selective filters, joins, and ordering after inspecting query patterns. Use EXPLAIN or the database's query-plan tool to understand how a query is executed.

An index on (last_name, first_name) may help filters on last_name or both columns, but may not help a query filtering only by first_name. Composite index column order matters.

## 7. Python database layers
The DB-API 2.0 style separates connection, cursor, execute, fetch, commit, and rollback. sqlite3 is part of the standard library and useful for local applications, prototypes, and tests. PostgreSQL/MySQL drivers provide networked database access and engine-specific features.

An ORM maps tables/rows to Python objects and can reduce repetitive SQL. It does not eliminate SQL concepts: indexes, transactions, joins, query plans, constraints, and N+1 query problems still matter. Inspect generated SQL for important operations.

## 8. Common mistakes
- String-formatting untrusted values into SQL.
- Forgetting constraints and relying only on application validation.
- Missing indexes on frequent filters/joins.
- N+1 queries in ORM code.
- Holding transactions open during network calls.
- Assuming a successful read guarantees a later write can succeed.
- Treating SQLite and a production server database as operationally identical.
- Confusing connection lifetime with transaction lifetime.

## 9. Best practices and performance
Use parameterized queries, constraints, explicit transactions, connection pooling for network databases, and migrations for schema evolution. Measure query plans and round trips. Batch writes where safe. Paginate large result sets. Keep transaction boundaries small and explicit. Do not optimize indexes blindly: each index has write and storage costs.

## 10. Language comparison
- **C:** database access uses client libraries and explicit resource handling; Python wraps DB-API patterns.
- **Java:** JDBC and JPA/Hibernate correspond broadly to direct SQL and ORM layers.
- **JavaScript:** Node database drivers and ORMs have similar boundary concerns; async APIs are common.
- **PHP:** PDO and ORM tools provide similar parameterized query and mapping patterns.

## 11. Practice lab
1. Design products, stock, and movements tables with keys/constraints.
2. Write parameterized insert, select, update, and delete statements.
3. Use a transaction to decrement stock and record a movement.
4. Simulate a failed operation and verify rollback.
5. Add an index and compare query plans before/after.

**Challenge:** build an inventory repository with migrations, constraints, parameterized SQL, short transactions, pagination, and integration tests. Include a concurrency-safe stock reservation operation and explain its invariant.

## Interview check
- Explain ACID.
- Why parameterize SQL?
- What is a composite index?
- What is an N+1 query?
- Why isn't read-then-write automatically safe?
- Difference between transaction and connection lifetime?

## Further reading
- [sqlite3](https://docs.python.org/3/library/sqlite3.html)
- [PostgreSQL tutorial: transactions](https://www.postgresql.org/docs/current/tutorial-transactions.html)
- [Django transaction management](https://docs.djangoproject.com/en/5.2/topics/db/transactions/)
- [DB-API 2.0, PEP 249](https://peps.python.org/pep-0249/)

## 12. Line-by-line worked lab: atomic stock reservation

~~~python
import sqlite3

with sqlite3.connect(":memory:") as db:
    db.execute("CREATE TABLE stock (sku TEXT PRIMARY KEY, quantity INTEGER CHECK(quantity >= 0))")
    db.execute("INSERT INTO stock VALUES (?, ?)", ("A-1", 5))
    cursor = db.execute(
        "UPDATE stock SET quantity = quantity - ? WHERE sku = ? AND quantity >= ?",
        (2, "A-1", 2),
    )
    if cursor.rowcount != 1:
        raise ValueError("stock unavailable")
    remaining = db.execute(
        "SELECT quantity FROM stock WHERE sku = ?", ("A-1",)
    ).fetchone()[0]
    assert remaining == 3
~~~

1. Open an in-memory SQLite database for this isolated example.
2. Create a table with a primary key and a CHECK constraint preventing negative stock.
3. Insert a row using placeholders; values are bound separately from SQL syntax.
4. Execute one conditional UPDATE: decrement only if enough stock remains.
5. Inspect rowcount to verify exactly one row was updated.
6. If no row matched, raise a domain failure; the connection context manager rolls back pending work when the exception escapes under its transaction contract.
7. Query the resulting quantity with a parameterized SELECT.
8. fetchone returns a row tuple; [0] selects its first column.

For a concurrent production database, confirm the engine's isolation/locking semantics and enforce the invariant transactionally.
## Study checkpoint

**Key takeaways**
- Constraints protect invariants at the data layer.
- Parameterized queries separate SQL structure from values.
- Transactions group related changes; keep them short and understand isolation.

**Flashcards**
- Q: What does ACID stand for? A: Atomicity, Consistency, Isolation, Durability.
- Q: Why parameterize SQL? A: Prevent values from being interpreted as SQL syntax.
- Q: What is an index trade-off? A: Faster reads for some queries, with storage and write costs.

**Mini quiz**
1. Why isn't read-then-write automatically concurrency-safe?
2. What is an N+1 query?
3. Why inspect a query plan before adding indexes?


## 13. Worked execution trace: transaction rollback on failure

~~~python
import sqlite3


def transfer(connection, source_id, target_id, amount):
    if amount <= 0:
        raise ValueError("amount must be positive")

    try:
        connection.execute("BEGIN")
        debit = connection.execute(
            "UPDATE accounts SET balance = balance - ? "
            "WHERE id = ? AND balance >= ?",
            (amount, source_id, amount),
        )
        if debit.rowcount != 1:
            raise ValueError("insufficient funds or missing source")

        credit = connection.execute(
            "UPDATE accounts SET balance = balance + ? WHERE id = ?",
            (amount, target_id),
        )
        if credit.rowcount != 1:
            raise ValueError("missing destination")

        connection.commit()
    except Exception:
        connection.rollback()
        raise


with sqlite3.connect(":memory:") as db:
    db.execute(
        "CREATE TABLE accounts (id INTEGER PRIMARY KEY, balance INTEGER NOT NULL CHECK(balance >= 0))"
    )
    db.executemany(
        "INSERT INTO accounts VALUES (?, ?)",
        [(1, 100), (2, 25)],
    )
    db.commit()  # finish setup before transfer() explicitly begins a transaction
    transfer(db, 1, 2, 40)
    balances = db.execute(
        "SELECT id, balance FROM accounts ORDER BY id"
    ).fetchall()
    assert balances == [(1, 60), (2, 65)]
~~~

**Why this works:** a transfer has two related writes. If the debit succeeds but the credit fails, the database must not be left with only half the transfer. The explicit transaction groups both updates into one atomic unit.

**Execution flow**
1. Validate the domain input before starting database work.
2. Begin the transaction.
3. Debit only if the source has enough balance; the conditional update avoids a separate vulnerable read-then-write check.
4. Verify that exactly one source row changed.
5. Credit the destination and verify that exactly one row changed.
6. Commit only after both operations succeed.
7. On any exception, roll back and re-raise the original failure.

**Test the failure path:** create a destination ID that does not exist, attempt the transfer, then query the source balance. It must remain unchanged because the debit was rolled back.

**Production considerations:** define currency representation carefully (usually integer minor units or a suitable decimal type), handle concurrent transfers using the target engine's isolation/locking semantics, and avoid catching exceptions merely to continue with a partially valid transaction. Connection lifetime and transaction lifetime are separate concerns.


## 14. The DB-API execution model and resource ownership

Python's DB-API 2.0 (PEP 249) gives different database drivers a broadly familiar interface. The exact capabilities and behavior still depend on the driver.

```text
Application service
       |
       v
Connection  -- owns a database session / transaction context
       |
       +---- Cursor / execute operation
                    |
                    v
             SQL + bound parameters
                    |
                    v
               Database engine
                    |
             rows / row count
                    |
                    v
              fetch methods
```

A connection represents a session with the database. A cursor represents an execution context for statements and fetching results. A cursor is not the database itself, and a Python connection object is not necessarily a single physical network socket in a pooled driver.

Important DB-API concepts:
- `connect()` creates or obtains a connection.
- `cursor()` creates a cursor when the driver requires one; SQLite conveniently allows executing directly on its connection.
- `execute()` runs one statement with parameters.
- `executemany()` applies a statement to multiple parameter sets; driver implementations may optimize it differently.
- `fetchone()`, `fetchmany()`, and `fetchall()` retrieve result rows.
- `commit()` makes the current transaction durable according to engine settings.
- `rollback()` abandons the current transaction's uncommitted changes.
- `close()` releases the connection/cursor resource.

A connection context manager commonly controls transaction commit/rollback, not necessarily connection closure. In `sqlite3`, leaving `with connection:` commits on success or rolls back on an exception, but does not close the connection. Make ownership and closure explicit. A common pattern for a short-lived SQLite connection is `contextlib.closing()` around the connection, with the connection context nested inside it.

## 15. SQLite: embedded database, not a miniature PostgreSQL server

SQLite is an embedded relational database engine. It stores data in a local database file (or in-memory database) and runs inside the application process. It is excellent for learning, tests, desktop/mobile applications, local tools, and many single-node workloads.

SQLite and PostgreSQL are both relational databases, but differ operationally:
- SQLite is embedded and file-based; PostgreSQL is a separate server process accessed over a network.
- SQLite has database-file locking and a different concurrency model; PostgreSQL coordinates concurrent sessions with MVCC and row-level locking mechanisms.
- SQLite's dynamic typing and type affinity differ from PostgreSQL's richer static type system.
- PostgreSQL provides server-side roles, privileges, extensions, replication, and operational tooling beyond SQLite's scope.

Enable SQLite foreign-key enforcement on each connection when using it; do not assume a declared foreign key is being enforced unless the setting is enabled. Configure connection options deliberately, including timeout and journaling policy, and test with the same settings used in deployment.

WAL (write-ahead logging) can improve reader/writer coexistence for many SQLite workloads, but it does not make SQLite a multi-writer server database. Choose it based on workload and operational constraints, not as a magic performance switch.

## 16. PostgreSQL connection and parameter conventions

PostgreSQL is a client/server database. A Python application typically uses a driver such as Psycopg. Install and configure the driver as an application dependency; do not assume it is part of the standard library.

A simplified Psycopg 3 example:

```python
import psycopg

with psycopg.connect("postgresql://app:secret@localhost/shop") as connection:
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT id, sku FROM products WHERE sku = %s",
            ("SKU-001",),
        )
        rows = cursor.fetchall()
```

The `%s` is Psycopg's parameter placeholder, not Python string interpolation. Do not replace it with an f-string. Placeholder syntax is driver-specific: SQLite uses `?` in the examples in this chapter; Psycopg uses `%s` for values.

Do not hard-code credentials in source code or commit them to Git. Use a secrets manager or deployment-provided environment/configuration, rotate credentials, grant least privilege, and require encrypted transport when connecting across untrusted networks. A connection string can contain credentials; redact it from logs and exception reporting.

## 17. Transactions: ownership, savepoints, and failure boundaries

A transaction should have one clear owner. Decide which layer begins, commits, or rolls back it. A repository method that silently commits each statement can make it impossible for a service to combine several repository operations into one atomic business action.

A savepoint provides a rollback point inside a larger transaction. It is useful when one sub-operation may fail while the caller wants to recover and continue the outer transaction. Savepoints do not replace a well-designed transaction boundary.

```sql
BEGIN;
UPDATE orders SET status = 'processing' WHERE id = 10;
SAVEPOINT optional_step;
-- attempt an optional operation
ROLLBACK TO SAVEPOINT optional_step;
RELEASE SAVEPOINT optional_step;
COMMIT;
```

The example rolls back only work after the savepoint; the earlier order status change remains eligible to commit. Savepoint syntax and behavior are broadly standardized but check the target engine and driver.

Never hold a transaction open while waiting for a user, making an HTTP call, or performing slow unrelated work. The longer a transaction lives, the longer it can retain locks or snapshots and interfere with other sessions.

## 18. Isolation anomalies and concurrency-safe invariants

Isolation levels describe how concurrent transactions observe each other's changes. Common anomaly terms:
- **Dirty read:** observe another transaction's uncommitted changes.
- **Non-repeatable read:** repeat a row read and see a different committed value.
- **Phantom:** repeat a predicate query and see a changed set of matching rows.
- **Lost update:** one transaction overwrites another transaction's update based on stale data.
- **Write skew:** individually valid concurrent writes jointly violate a multi-row invariant.

Engine names for isolation levels do not guarantee identical behavior across vendors. Read the target database's documentation and test critical invariants under concurrent load.

Prefer expressing a simple invariant in one conditional write when possible:

```sql
UPDATE inventory
SET available = available - :requested
WHERE sku = :sku AND available >= :requested;
```

Then verify exactly one row was updated. This removes the unsafe gap between a separate read and write for this single-row reservation. For multi-row invariants, use suitable constraints, locking, optimistic version columns, or stronger isolation. Retry serialization/deadlock failures only by retrying the entire transaction, with bounded attempts and a safe transaction function.

## 19. Index structures, selectivity, and query plans

An index is an auxiliary structure the engine maintains to locate rows efficiently. Many relational engines use B-tree indexes by default, though other index types exist for specialized workloads.

Index design is a workload decision:
1. Identify frequent and slow queries.
2. Inspect predicates, joins, ordering, and selected columns.
3. Examine the query plan with representative data.
4. Add or adjust an index.
5. Measure read improvement and write/storage cost.
6. Recheck plans after data volume and distribution change.

Selectivity describes how effectively a predicate narrows candidate rows. An index on a column with very few distinct values may be less useful than one on a selective column, depending on the engine, table size, and query.

A composite index on `(customer_id, created_at)` can support a lookup by customer and a date range/order within that customer. It may not efficiently support a predicate on `created_at` alone because the leading column is not constrained. This is the leftmost-prefix intuition; exact planner choices depend on the database.

Use `EXPLAIN` to inspect a plan. Some engines support `EXPLAIN ANALYZE`, which actually executes the query and reports observed work; use it carefully for expensive or mutating statements. A sequential scan is not automatically bad—scanning a small table can be cheaper than using an index.

## 20. Pagination: offset versus keyset

Offset pagination is simple:

```sql
SELECT id, created_at, total
FROM orders
ORDER BY created_at, id
LIMIT :page_size OFFSET :offset;
```

But a large offset may require the engine to walk past many rows, and concurrent inserts/deletes can make pages shift between requests.

Keyset (seek) pagination asks for rows after the last seen ordering key:

```sql
SELECT id, created_at, total
FROM orders
WHERE (created_at, id) > (:last_created_at, :last_id)
ORDER BY created_at, id
LIMIT :page_size;
```

The ordering must be deterministic and include a unique tie-breaker such as the primary key. The comparison syntax shown is supported by PostgreSQL; for portable SQL or SQLite versions where row-value comparisons are unsuitable, write the equivalent lexicographic predicate explicitly. Keyset pagination is often more stable and efficient for deep traversal, but it is less convenient for jumping directly to an arbitrary page number.

## 21. ORM behavior: identity maps, lazy loading, and N+1

An ORM can map rows to Python objects and track changes, but it introduces its own runtime behavior. Some ORMs maintain an identity map so one database row corresponds to one in-memory object within a session. Lazy relationships may execute SQL only when an attribute is accessed.

The N+1 problem occurs when code performs one query to load N parent records and then one additional query per parent to load related data. A loop that appears to access Python attributes can therefore issue hundreds of SQL round trips.

Use eager loading, joins, batching, or explicit projections when the access pattern is known. Inspect generated SQL and count queries in tests. An ORM does not remove the need to understand joins, transaction ownership, indexes, locking, and query plans.

Use raw SQL when it expresses a critical query more clearly or when the ORM abstraction becomes awkward; keep parameter binding and transaction rules intact. Do not mix ad hoc commits with an ORM-managed session unless its transaction contract explicitly supports that pattern.

## 22. Schema migrations and compatibility

A schema migration is a versioned change to the database structure or data. A migration history lets each environment move from a known schema version to another reproducibly.

A safe production change often follows an expand-and-contract sequence:
1. Add a new nullable column/table or compatible structure.
2. Deploy application code that can read old and new forms.
3. Backfill data in bounded batches.
4. Switch reads/writes to the new representation.
5. Verify no old code depends on the old structure.
6. Remove obsolete schema only in a later migration.

Large table rewrites and index creation can lock or consume resources depending on the engine. Learn the database's online/concurrent migration features. Back up data, rehearse migrations against realistic copies, monitor duration and lock waits, and have a tested recovery plan. A rollback script is not always equivalent to restoring data after a destructive migration.

## 23. Connection pooling and service architecture

Creating a network database connection can involve DNS, TCP, TLS, authentication, and session initialization. A connection pool amortizes that cost by reusing a bounded set of connections.

A pool should have explicit maximum size, acquisition timeout, idle/lifetime policy, and health handling. Pool size is a concurrency limit: if every request can open an unbounded connection, the application can overwhelm the database. The correct pool size depends on database capacity, number of application instances, workload, and other clients.

A typical architecture separates concerns:

```text
HTTP / CLI boundary
        |
        v
Application service  -- owns business transaction
        |
        v
Repository           -- SQL and row mapping
        |
        v
Connection / pool
        |
        v
Database
```

Repositories should not hide transaction boundaries if a business operation spans multiple repositories. Pass a connection/session or unit-of-work explicitly when the service owns the transaction. Avoid sharing one connection concurrently across unrelated tasks unless the driver explicitly guarantees that usage.

## 24. Testing database behavior

Use a real database engine for integration tests of constraints, transactions, SQL dialect, locking, and query plans. SQLite in-memory tests are fast but cannot prove PostgreSQL behavior. Keep fast unit tests for pure validation and mapping, then add integration tests against the production engine in CI or a controlled test environment.

Test:
- constraints reject invalid rows;
- parameter values are treated as data;
- a failure midway through a transaction rolls back earlier writes;
- concurrent reservations cannot overdraw inventory;
- migrations apply from the previous supported schema;
- pagination handles equal sort keys and changing data;
- repository methods do not accidentally issue N+1 queries;
- connections are returned/closed after failures.

Tests should create isolated schemas or databases, use deterministic fixtures, and clean up reliably. Avoid sharing mutable database state between tests. For concurrency tests, coordinate workers with barriers/events rather than arbitrary sleeps.

## 25. Memory, execution flow, and performance

A database query crosses a process or library boundary. Python constructs SQL and parameter objects; the driver encodes and sends a request; the engine parses/plans/executes it; rows are transferred and decoded into Python objects.

```text
Python values + SQL text
          |
          v
DB driver parameter binding
          |
          v
Database parse / plan / execute
          |
          v
Rows encoded for transport
          |
          v
Driver decodes Python row objects
          |
          v
Application consumes rows
```

For a result with N rows, `fetchall()` can require O(N) Python-side memory. `fetchmany(k)` or cursor iteration can bound application-side batches, although driver buffering behavior differs. A query that returns too many columns or rows wastes database work, network bandwidth, decoding time, and Python memory.

The dominant cost is often round trips, not Python syntax. Reduce unnecessary queries, select only needed columns, batch writes, paginate, and use a pool when appropriate. Measure query latency and rows examined/returned, not only the Python function's total duration.

## 26. Advanced practice, review, and references

**Level 1 — Beginner**
- Create a table, insert rows with parameters, select and update data.
- Explain connection, cursor, row, and transaction.

**Level 2 — Easy**
- Add primary/foreign keys, UNIQUE, NOT NULL, and CHECK constraints.
- Demonstrate commit and rollback.

**Level 3 — Intermediate**
- Implement a repository with pagination and row mapping.
- Compare offset and keyset pagination.

**Level 4 — Advanced**
- Implement concurrency-safe inventory reservation.
- Inspect query plans and design a composite index based on actual queries.

**Level 5 — Interview**
- Explain ACID, isolation anomalies, MVCC, optimistic locking, and lost updates.
- Explain N+1, connection pooling, migration expand/contract, and why SQLite tests do not prove PostgreSQL behavior.

**Level 6 — Real-world project**
Build an inventory service backed by PostgreSQL and a local SQLite development/test adapter only where semantics are compatible. Include versioned migrations, repository/service separation, bounded connection pooling, safe transaction ownership, keyset pagination, query-count tests, and a concurrent reservation invariant.

**Flashcards**
- Q: Does `with sqlite3.connect(...)` close the connection? A: No; it manages transaction commit/rollback. Close the connection explicitly.
- Q: What does a cursor do? A: Executes statements and exposes result-fetching operations.
- Q: Why can an index slow writes? A: The engine must maintain the index when indexed data changes.
- Q: What is keyset pagination? A: Fetching rows after the last seen ordered key rather than skipping an offset.
- Q: What is the N+1 problem? A: One parent query followed by one query per parent for related data.
- Q: Who should own a business transaction? A: Usually the application service that knows the full unit of work.

**Mini quiz**
1. Why should a connection context manager not be assumed to close every driver connection?
2. Why is a conditional UPDATE safer than read-then-write for a single-row inventory invariant?
3. Why might a sequential scan be the best query plan?
4. Why must keyset pagination use a deterministic unique ordering?
5. Why can a passing SQLite test still fail to represent PostgreSQL behavior?

**Challenge:** implement a transfer service and inventory reservation service with rollback tests, concurrent workers, migrations, query-plan evidence, and an explanation of the isolation guarantees relied upon.

**Additional official references**
- [PEP 249 — Python Database API Specification v2.0](https://peps.python.org/pep-0249/)
- [SQLite transactions](https://www.sqlite.org/lang_transaction.html)
- [SQLite foreign key support](https://www.sqlite.org/foreignkeys.html)
- [SQLite query planner](https://www.sqlite.org/queryplanner.html)
- [PostgreSQL MVCC](https://www.postgresql.org/docs/current/mvcc.html)
- [PostgreSQL indexes](https://www.postgresql.org/docs/current/indexes.html)
- [PostgreSQL EXPLAIN](https://www.postgresql.org/docs/current/using-explain.html)
- [Psycopg 3 documentation](https://www.psycopg.org/psycopg3/docs/)
