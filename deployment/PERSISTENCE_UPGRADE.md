# Persistent and secured deployment upgrade

This upgrade introduces a shared PostgreSQL schema for the transaction, matching, and telemetry adapters.

## Database

Use a PostgreSQL provider with a free tier (for example, Neon). Create one database and apply `deployment/db/schema.sql` once using the provider SQL editor. Do not commit the database URL or credentials.

Configure each service with:
- `DATABASE_URL`: PostgreSQL connection URI (use the provider's pooled URI for serverless hosting where offered).
- `API_KEY`: a long, randomly generated secret unique to each service.

The current live deployments remain unchanged until the application code is switched to the database-backed implementation and the environment variables are configured.

## Data model

- `accounts` and `transfer_requests`: account balances and durable idempotency records.
- `orders` and `trades`: persistent order book and execution records.
- `telemetry_events`: durable event ingestion with a unique event ID.

## Required application behavior before enabling the database

1. Require `X-API-Key` on all non-health endpoints and compare in constant time.
2. Use a database transaction and row locks for transfers; require `Idempotency-Key` and persist the response in the same transaction.
3. Match incoming orders against the best opposing price, then FIFO by `created_at, order_id`; persist fills and remaining quantities atomically.
4. Insert telemetry events with a unique `event_id`; map unique violations to HTTP 409.
5. Keep `/health` lightweight and add `/ready` for database connectivity. Never expose credentials in logs or health output.

## Rollout

Do not set `DATABASE_URL` on the live services until the database has been provisioned and the application release that understands this schema is deployed. The current adapters are in-memory demos; applying the schema alone does not make them persistent.
