# Transaction API adapter

Standalone Java 21 HTTP adapter for portfolio demonstration. It starts with two in-memory demo accounts: `demo-source` (1000.00) and `demo-destination` (100.00).

- `GET /health`
- `GET /accounts/{id}`
- `POST /transactions/transfer` with JSON `{"from":"demo-source","to":"demo-destination","amount":"10.00"}`

This is deliberately a non-production demonstration adapter. State is in memory, resets on restart, and it does not provide authentication, durable idempotency, database transactions, or a durable audit log. Do not use real funds or sensitive data.