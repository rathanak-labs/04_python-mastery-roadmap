-- Baseline schema. IF NOT EXISTS permits adopting databases created by milestone 1.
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

CREATE INDEX IF NOT EXISTS idx_stock_receipts_sku_created_at
    ON stock_receipts (sku, created_at);
