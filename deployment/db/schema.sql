-- PostgreSQL schema for the portfolio deployment adapters.
-- Apply once to the shared database before enabling DATABASE_URL on services.

CREATE TABLE IF NOT EXISTS accounts (
  account_id TEXT PRIMARY KEY,
  balance NUMERIC(20, 2) NOT NULL CHECK (balance >= 0),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

INSERT INTO accounts(account_id, balance) VALUES
  ('demo-source', 1000.00),
  ('demo-destination', 100.00)
ON CONFLICT (account_id) DO NOTHING;

CREATE TABLE IF NOT EXISTS transfer_requests (
  idempotency_key TEXT PRIMARY KEY,
  from_account TEXT NOT NULL REFERENCES accounts(account_id),
  to_account TEXT NOT NULL REFERENCES accounts(account_id),
  amount NUMERIC(20, 2) NOT NULL CHECK (amount > 0),
  response_json JSONB NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS orders (
  order_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  side TEXT NOT NULL CHECK (side IN ('BUY', 'SELL')),
  price NUMERIC(20, 8) NOT NULL CHECK (price > 0),
  quantity NUMERIC(20, 8) NOT NULL CHECK (quantity > 0),
  remaining_quantity NUMERIC(20, 8) NOT NULL CHECK (remaining_quantity >= 0),
  status TEXT NOT NULL DEFAULT 'OPEN' CHECK (status IN ('OPEN', 'PARTIALLY_FILLED', 'FILLED')),
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS orders_book_idx
  ON orders(side, price, created_at, order_id)
  WHERE remaining_quantity > 0;

CREATE TABLE IF NOT EXISTS trades (
  trade_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  buy_order_id BIGINT NOT NULL REFERENCES orders(order_id),
  sell_order_id BIGINT NOT NULL REFERENCES orders(order_id),
  price NUMERIC(20, 8) NOT NULL,
  quantity NUMERIC(20, 8) NOT NULL CHECK (quantity > 0),
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS telemetry_events (
  event_id TEXT PRIMARY KEY,
  device_id TEXT NOT NULL,
  event_timestamp TIMESTAMPTZ NOT NULL,
  value DOUBLE PRECISION NOT NULL,
  received_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS telemetry_events_received_idx ON telemetry_events(received_at DESC);
