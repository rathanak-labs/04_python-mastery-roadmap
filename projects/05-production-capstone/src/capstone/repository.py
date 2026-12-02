"""SQLite adapter with transactional, checksum-verified schema migrations."""

import sqlite3
from contextlib import closing
from hashlib import sha256
from pathlib import Path

from capstone.domain import IdempotencyConflict, InventoryItem, StockReceipt


class SQLiteInventoryRepository:
    def __init__(self, database_path: str) -> None:
        self._database_path = database_path

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(
            self._database_path,
            timeout=5.0,
            isolation_level=None,
        )
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute("PRAGMA busy_timeout = 5000")
        return connection

    @staticmethod
    def _execute_script(connection: sqlite3.Connection, script: str) -> None:
        statement = ""
        for line in script.splitlines(keepends=True):
            statement += line
            if sqlite3.complete_statement(statement):
                if statement.strip():
                    connection.execute(statement)
                statement = ""
        if statement.strip():
            raise RuntimeError("incomplete SQL migration statement")

    def initialize(self) -> None:
        Path(self._database_path).parent.mkdir(parents=True, exist_ok=True)
        migration_directory = Path(__file__).with_name("migrations")
        migration_files = sorted(migration_directory.glob("[0-9][0-9][0-9]_*.sql"))

        with closing(self._connect()) as connection:
            connection.execute("PRAGMA journal_mode = WAL")
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS schema_migrations (
                    version INTEGER PRIMARY KEY,
                    name TEXT NOT NULL,
                    checksum TEXT NOT NULL,
                    applied_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
                """
            )

            previous_version = 0
            for migration_path in migration_files:
                version = int(migration_path.name.split("_", maxsplit=1)[0])
                if version <= previous_version:
                    raise RuntimeError("migration versions must be unique and increasing")
                previous_version = version
                script = migration_path.read_text(encoding="utf-8")
                checksum = sha256(script.encode("utf-8")).hexdigest()

                connection.execute("BEGIN IMMEDIATE")
                try:
                    applied = connection.execute(
                        "SELECT name, checksum FROM schema_migrations WHERE version = ?",
                        (version,),
                    ).fetchone()
                    if applied is not None:
                        if (
                            applied["name"] != migration_path.name
                            or applied["checksum"] != checksum
                        ):
                            raise RuntimeError(
                                f"applied migration {version} changed; add a new migration instead"
                            )
                        connection.commit()
                        continue

                    self._execute_script(connection, script)
                    connection.execute(
                        """
                        INSERT INTO schema_migrations (version, name, checksum)
                        VALUES (?, ?, ?)
                        """,
                        (version, migration_path.name, checksum),
                    )
                    connection.commit()
                except Exception:
                    connection.rollback()
                    raise

    def is_ready(self) -> bool:
        try:
            with closing(self._connect()) as connection:
                connection.execute("SELECT 1 FROM schema_migrations").fetchone()
        except sqlite3.Error:
            return False
        return True

    def get_inventory(self, sku: str) -> InventoryItem | None:
        with closing(self._connect()) as connection:
            row = connection.execute(
                "SELECT sku, quantity FROM inventory WHERE sku = ?",
                (sku,),
            ).fetchone()
        if row is None:
            return None
        return InventoryItem(sku=row["sku"], quantity=row["quantity"])

    def receive_stock(
        self,
        *,
        idempotency_key: str,
        request_hash: str,
        sku: str,
        quantity: int,
    ) -> StockReceipt:
        connection = self._connect()
        try:
            connection.execute("BEGIN IMMEDIATE")
            existing = connection.execute(
                """
                SELECT request_hash, sku, quantity, quantity_after
                FROM stock_receipts
                WHERE idempotency_key = ?
                """,
                (idempotency_key,),
            ).fetchone()

            if existing is not None:
                if existing["request_hash"] != request_hash:
                    raise IdempotencyConflict
                connection.commit()
                return StockReceipt(
                    idempotency_key=idempotency_key,
                    sku=existing["sku"],
                    quantity=existing["quantity"],
                    quantity_after=existing["quantity_after"],
                    replayed=True,
                )

            row = connection.execute(
                "SELECT quantity FROM inventory WHERE sku = ?",
                (sku,),
            ).fetchone()
            current_quantity = 0 if row is None else row["quantity"]
            quantity_after = current_quantity + quantity

            connection.execute(
                """
                INSERT INTO inventory (sku, quantity)
                VALUES (?, ?)
                ON CONFLICT(sku) DO UPDATE SET quantity = excluded.quantity
                """,
                (sku, quantity_after),
            )
            connection.execute(
                """
                INSERT INTO stock_receipts (
                    idempotency_key, request_hash, sku, quantity, quantity_after
                )
                VALUES (?, ?, ?, ?, ?)
                """,
                (idempotency_key, request_hash, sku, quantity, quantity_after),
            )
            connection.commit()
            return StockReceipt(
                idempotency_key=idempotency_key,
                sku=sku,
                quantity=quantity,
                quantity_after=quantity_after,
            )
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()
