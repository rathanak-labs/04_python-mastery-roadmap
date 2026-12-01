import sqlite3

with sqlite3.connect(":memory:") as connection:
    connection.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT NOT NULL)")
    connection.execute("INSERT INTO users (name) VALUES (?)", ("Ada",))
    row = connection.execute("SELECT name FROM users WHERE id = ?", (1,)).fetchone()
    assert row == ("Ada",)



def create_inventory_schema(connection: sqlite3.Connection) -> None:
    """Create a small schema and enable SQLite foreign-key enforcement."""
    connection.execute("PRAGMA foreign_keys = ON")
    connection.executescript(
        """
        CREATE TABLE products (
            id INTEGER PRIMARY KEY,
            sku TEXT NOT NULL UNIQUE,
            name TEXT NOT NULL
        );
        CREATE TABLE stock (
            product_id INTEGER PRIMARY KEY REFERENCES products(id),
            quantity INTEGER NOT NULL CHECK (quantity >= 0)
        );
        CREATE TABLE movements (
            id INTEGER PRIMARY KEY,
            product_id INTEGER NOT NULL REFERENCES products(id),
            delta INTEGER NOT NULL
        );
        """
    )


def reserve_stock(
    connection: sqlite3.Connection,
    sku: str,
    quantity: int,
) -> bool:
    """Atomically reserve stock and record the movement in one transaction."""
    if quantity <= 0:
        raise ValueError("quantity must be positive")

    with connection:
        cursor = connection.execute(
            """
            UPDATE stock
            SET quantity = quantity - ?
            WHERE product_id = (
                SELECT id FROM products WHERE sku = ?
            ) AND quantity >= ?
            """,
            (quantity, sku, quantity),
        )
        if cursor.rowcount != 1:
            return False

        product_id = connection.execute(
            "SELECT id FROM products WHERE sku = ?",
            (sku,),
        ).fetchone()[0]
        connection.execute(
            "INSERT INTO movements (product_id, delta) VALUES (?, ?)",
            (product_id, -quantity),
        )
    return True


def demonstrate_rollback() -> tuple[int, int]:
    """Return balances before/after a deliberately failed transaction."""
    connection = sqlite3.connect(":memory:")
    try:
        connection.execute(
            "CREATE TABLE accounts (id INTEGER PRIMARY KEY, balance INTEGER NOT NULL)"
        )
        connection.executemany(
            "INSERT INTO accounts VALUES (?, ?)",
            [(1, 100), (2, 25)],
        )
        connection.commit()
        before = connection.execute(
            "SELECT balance FROM accounts WHERE id = 1"
        ).fetchone()[0]

        try:
            with connection:
                connection.execute(
                    "UPDATE accounts SET balance = balance - ? WHERE id = ?",
                    (40, 1),
                )
                raise RuntimeError("simulate failure after debit")
        except RuntimeError:
            pass

        after = connection.execute(
            "SELECT balance FROM accounts WHERE id = 1"
        ).fetchone()[0]
        return before, after
    finally:
        connection.close()


def keyset_page(
    connection: sqlite3.Connection,
    after_id: int,
    page_size: int,
) -> list[tuple[int, str]]:
    """Fetch the next page using a unique, increasing primary key."""
    if page_size <= 0:
        raise ValueError("page_size must be positive")
    rows = connection.execute(
        """
        SELECT id, sku
        FROM products
        WHERE id > ?
        ORDER BY id
        LIMIT ?
        """,
        (after_id, page_size),
    ).fetchall()
    return [(int(row[0]), str(row[1])) for row in rows]


if __name__ == "__main__":
    assert demonstrate_rollback() == (100, 100)

    database = sqlite3.connect(":memory:")
    try:
        create_inventory_schema(database)
        with database:
            database.execute(
                "INSERT INTO products (sku, name) VALUES (?, ?)",
                ("SKU-001", "Keyboard"),
            )
            database.execute(
                "INSERT INTO stock (product_id, quantity) VALUES (?, ?)",
                (1, 8),
            )
        assert reserve_stock(database, "SKU-001", 3)
        assert not reserve_stock(database, "SKU-001", 99)
        remaining = database.execute(
            "SELECT quantity FROM stock WHERE product_id = ?",
            (1,),
        ).fetchone()[0]
        assert remaining == 5
        assert keyset_page(database, after_id=0, page_size=10) == [(1, "SKU-001")]
        print("database examples passed")
    finally:
        database.close()
