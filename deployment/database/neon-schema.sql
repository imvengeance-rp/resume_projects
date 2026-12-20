-- Neon PostgreSQL schema for the three deployable APIs.
-- Safe to run more than once.

CREATE TABLE IF NOT EXISTS accounts (
    account_id TEXT PRIMARY KEY,
    balance NUMERIC(19, 2) NOT NULL CHECK (balance >= 0),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
INSERT INTO accounts (account_id, balance)
VALUES ('demo-source', 1000.00), ('demo-destination', 100.00)
ON CONFLICT (account_id) DO NOTHING;

CREATE TABLE IF NOT EXISTS transactions (
    transaction_id BIGSERIAL PRIMARY KEY,
    from_account TEXT NOT NULL REFERENCES accounts(account_id),
    to_account TEXT NOT NULL REFERENCES accounts(account_id),
    amount NUMERIC(19, 2) NOT NULL CHECK (amount > 0),
    status TEXT NOT NULL DEFAULT 'posted' CHECK (status IN ('posted')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE TABLE IF NOT EXISTS orders (
    order_id BIGSERIAL PRIMARY KEY,
    side TEXT NOT NULL CHECK (side IN ('BUY', 'SELL')),
    price NUMERIC(19, 8) NOT NULL CHECK (price > 0),
    quantity NUMERIC(19, 8) NOT NULL CHECK (quantity > 0),
    status TEXT NOT NULL DEFAULT 'accepted',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE TABLE IF NOT EXISTS telemetry_events (
    event_id TEXT PRIMARY KEY,
    device_id TEXT NOT NULL,
    event_timestamp TIMESTAMPTZ NOT NULL,
    value DOUBLE PRECISION NOT NULL,
    received_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE TABLE IF NOT EXISTS telemetry_rejections (
    rejection_id BIGSERIAL PRIMARY KEY,
    event_id TEXT,
    reason TEXT NOT NULL,
    rejected_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_transactions_created_at ON transactions(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_orders_created_at ON orders(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_telemetry_device_timestamp ON telemetry_events(device_id, event_timestamp DESC);
CREATE INDEX IF NOT EXISTS idx_telemetry_rejections_time ON telemetry_rejections(rejected_at DESC);
