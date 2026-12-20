# Telemetry API

FastAPI service with `GET /health`, `POST /telemetry/events`, and `GET /metrics`. API docs are available at `/docs`.

Events are stored in process memory. This is a deployment demonstration only: no persistent database, durable queue, authentication, tenant isolation, or external monitoring is configured.