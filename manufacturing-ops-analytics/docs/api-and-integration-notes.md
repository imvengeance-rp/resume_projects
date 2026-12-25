# API and Integration Notes

A production ingestion service could expose:

- `POST /v1/work-order-events` – accept a validated event.
- `GET /v1/sites/{site}/summary?from=&to=` – return an aggregate summary.
- `GET /health` – readiness/health probe.

Recommended integration controls:
- Validate schema and enum values at the boundary.
- Require an idempotency key or stable event ID.
- Return structured errors with correlation IDs.
- Use TLS, authentication, authorization and rate limits.
- Keep secrets in managed secret storage, never in source control.

## Event streaming extension
For Kafka, use a topic such as `manufacturing.work-order-events`, partition by site or work-order key, and use a consumer group for scalable processing. Make consumers idempotent, monitor consumer lag, define retention, and route poison messages to a dead-letter topic with controlled replay. Kafka is an architectural extension described here; no Kafka broker or consumer is included in this project.

## MCP extension
An MCP server could expose read-only tools such as `get_site_summary` and `find_event_exceptions`. Enforce caller authorization, input validation, tenant/site scoping, audit logging and output minimization. This repository documents the integration pattern; it does not claim a deployed MCP server.
