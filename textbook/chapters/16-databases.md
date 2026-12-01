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
