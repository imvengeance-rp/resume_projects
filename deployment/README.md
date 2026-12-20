# Deployment guide

## PostgreSQL persistence (Neon)

The transaction, matching, and telemetry APIs now use PostgreSQL. Create a Neon database and run [the idempotent schema](database/neon-schema.sql) in the Neon SQL Editor. Runtime services require a PostgreSQL connection URL in the environment variable `DATABASE_URL`.

Use Neon's pooled connection string for web services where available. Keep the URL private; configure it as a secret environment variable independently on:
- Railway `transaction-api`
- Railway `matching-api`
- Render `telemetry-api` (or the Railway telemetry service if that is the active host)

The JDBC services accept Neon `postgresql://` URLs and add `sslmode=require` if it is absent. Python psycopg accepts Neon's standard PostgreSQL URL. Never commit credentials or paste them into source files.

The transaction service locks both account rows in a stable order, updates balances, and inserts the transaction in one database transaction. The matching service stores accepted orders and reads them back in ID order; it is still an order-acceptance demo, not a matching/fill engine. Telemetry events are stored with a unique event ID; duplicate and invalid-timezone attempts are counted in a persistent rejection table.

## Local Docker Compose

Set `DATABASE_URL` in your shell and ensure the Neon schema has been applied, then run:

```sh
docker compose -f deployment/docker-compose.yml up --build
```

- Transaction API: http://localhost:8081/health
- Matching API: http://localhost:8082/health
- Telemetry API: http://localhost:8000/health and http://localhost:8000/docs

## Railway hosting

Create three Railway services from this repository:

| Service | Dockerfile path | Health check |
|---|---|---|
| transaction-api | `deployment/transaction-api/Dockerfile` | `/health` |
| matching-api | `deployment/matching-api/Dockerfile` | `/health` |
| telemetry-api | `deployment/telemetry-api/Dockerfile` | `/health` |

For each service, configure the Dockerfile path, set `DATABASE_URL` as a secret, set the health check path to `/health`, and ensure the service listens on `0.0.0.0` using the injected `PORT`. Deploy and verify the public health URL. Hosting and database usage may incur charges depending on current plan allowances.

## Optional Render hosting

The Render Blueprint in `deployment/render.yaml` deploys the telemetry API. Add `DATABASE_URL` as a secret environment variable on the Render service before deploying the PostgreSQL-backed version. Render Free services may spin down when idle.

## Scope and security

These are portfolio demonstration APIs, not production financial, exchange, or telemetry services. Persistence is now durable in PostgreSQL, but authentication, authorization, idempotency keys for money transfers, rate limiting, secrets rotation, and production-grade observability are not supplied. Never send real financial or sensitive data. The transaction API is a demo ledger adapter; the matching API accepts and lists orders but does not execute matches.

## CI/CD

GitHub Actions starts a disposable PostgreSQL 16 service, applies the schema, runs Java HTTP integration checks and telemetry API tests against it, and builds all three containers. Production credentials are not used in CI.
