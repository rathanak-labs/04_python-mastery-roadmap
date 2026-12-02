"""SQLite persistence with an atomic inventory and receipt-ledger transaction."""

from contextlib import closing
import sqlite3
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

    def initialize(self) -> None:
        Path(self._database_path).parent.mkdir(parents=True, exist_ok=True)
        with closing(self._connect()) as connection:
            connection.execute("PRAGMA journal_mode = WAL")
            connection.executescript(
                """
                CREATE TABLE IF NOT EXISTS inventory (
                    sku TEXT PRIMARY KEY,
                    quantity INTEGER NOT NULL CHECK (quantity >= 0)
                );

                CREATE TABLE IF NOT EXISTS stock_receipts (
                    idempotency_key TEXT PRIMARY KEY,
                    request_hash TEXT NOT NULL,
                    sku TEXT NOT NULL,
                    quantity INTEGER NOT NULL CHECK (quantity > 0),
                    quantity_after INTEGER NOT NULL CHECK (quantity_after >= 0),
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
                """
            )

    def is_ready(self) -> bool:
        try:
            with closing(self._connect()) as connection:
                connection.execute("SELECT 1").fetchone()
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
