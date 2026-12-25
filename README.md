# Microsoft Software Engineering Apprentice — Validated Project Portfolio

[![Portfolio CI](https://github.com/imvengeance-rp/resume_projects/actions/workflows/ci.yml/badge.svg)](https://github.com/imvengeance-rp/resume_projects/actions/workflows/ci.yml)

Six runnable educational and operational-support prototypes with source, documentation, and repeatable CI validation. Both GitHub Actions jobs passed on the first push-triggered run: Java 21 compilation/regression checks and Python 3.13 telemetry tests.

## 1. Secure Financial Transaction Platform (Java 21)
- Thread-safe in-memory double-entry transfer ledger using `BigDecimal`.
- Validates accounts, positive decimal amounts, insufficient funds, and idempotency-key reuse.
- Synchronizes transfer operations; checks balance conservation and concurrent duplicate replay behavior.
- Scope: core ledger simulation only. No Spring Boot HTTP layer, authentication, authorization, database persistence, or durable audit store is included.

## 2. Concurrent Order Matching Engine (Java 21)
- Price-time priority order book using priority queues and a hash map.
- Supports crossing orders, partial fills, cancellation, invalid-order rejection, and synchronized concurrent submissions.
- Scope: in-memory single-process simulator; not a production exchange, distributed matcher, or low-latency benchmark.

## 3. Cloud-Edge Telemetry Ingestion Core (Python 3)
- Thread-safe event ingestion with payload, timestamp, numeric-value, duplicate-ID, and per-device ordering validation.
- Tracks accepted/rejected counts, duplicate events, out-of-order events, and device counts.
- Scope: in-memory ingestion core. No deployed FastAPI service, durable queue, database, cloud deployment, or external monitoring stack is included.

## CI and validation
- [Latest GitHub Actions run — all jobs successful](https://github.com/imvengeance-rp/resume_projects/actions/runs/50678244977)
- [Detailed validation report](VALIDATION_REPORT.md)
- [Workflow definition](.github/workflows/ci.yml)

## Run validation locally

```bash
cd transaction-platform
javac -Xlint:all -d out $(find src -name '*.java')
java -cp out com.ayush.ledger.LedgerTest

cd ../order-matching-engine
javac -Xlint:all -d out $(find src -name '*.java')
java -cp out com.ayush.matching.MatchingEngineTest

cd ../telemetry-platform
python -m pytest -q
```

The Java code uses only the JDK and therefore compiles without Maven or external downloads. Python tests require pytest.


## Deployment adapters (portfolio demonstrations)

The `deployment/` directory adds three independently runnable HTTP adapters and container definitions. These are explicitly demonstration adapters, not production replacements for the original in-memory cores:

- [Deployment guide](deployment/README.md)
- [Transaction API](deployment/transaction-api/README.md)
- [Matching API](deployment/matching-api/README.md)
- [Telemetry API](deployment/telemetry-api/README.md)
- [Docker Compose](deployment/docker-compose.yml)
- [Render Blueprint](deployment/render.yaml)
- [Railway service configurations](deployment/railway/)

### Local container run

```sh
docker compose -f deployment/docker-compose.yml up --build
```

The APIs listen locally on ports 8081 (transaction), 8082 (matching), and 8000 (telemetry). The telemetry API exposes interactive OpenAPI docs at `/docs`.


- [Manual Render / OCI deployment workflow](.github/workflows/deploy.yml)
- [Deployment CI workflow](.github/workflows/ci.yml)

### Hosting status

Deployment manifests and Docker build steps in CI are included; container builds are not yet locally verified in this environment. No Render, Railway, or OCI resources have been provisioned and no live endpoint is claimed. Follow the [deployment guide](deployment/README.md) to create hosting resources in your accounts. The adapters use in-memory state and are not suitable for real financial, trading, or sensitive telemetry workloads.


## 4. Manufacturing Operations Data Quality & Support Toolkit (Python, PostgreSQL)
- Validates synthetic work-order events for missing fields, duplicate IDs, invalid serial formats, timestamps, statuses and quantities.
- Generates machine-readable exception reports and operational summaries.
- Includes PostgreSQL schema and analytical queries for throughput, work-in-progress, defect ratios, serial history and volume spikes; all five SQL queries are now executed and asserted against a PostgreSQL 16 CI service using deterministic synthetic fixtures.
- Includes requirements traceability, UAT scenarios, a Linux investigation runbook, GDPR-aware data-minimization guidance, and API/Kafka/MCP integration design notes.
- [Project documentation](manufacturing-ops-analytics/README.md)
- [Manufacturing Ops CI workflow](.github/workflows/manufacturing-ops-analytics.yml)
- [Successful PostgreSQL 16 SQL integration run](https://github.com/imvengeance-rp/resume_projects/actions/runs/51846761380)

The manufacturing project uses synthetic data. Kafka and MCP are documented extension patterns, not deployed integrations. Python validation and PostgreSQL SQL execution are verified in GitHub Actions; this does not represent a production manufacturing database integration.


## 5. Enterprise API & AI Agent Support Server (Python, MCP)
- Implements a Python MCP stdio server with five read-only tools for operational summaries, incident search, work-order lookup, cross-record work-order/incident correlation, and triage guidance.
- Adds strict type validation, bounded inputs, allow-listed filters, cross-record operational triage, and metadata-only success/failure audit logging.
- Includes synthetic operational data, 20 unit tests covering malformed input, linked-incident context, and audit-log redaction, plus GitHub Actions CI and an MCP server smoke test.
- [Project documentation](enterprise-api-ai-agent-support/README.md)
- [MCP CI workflow](.github/workflows/enterprise-support-mcp.yml)

The MCP server and its local tools are implemented; it is not connected to enterprise APIs or a production MCP client. Data is synthetic and all tools are read-only.


## 6. Distributed Manufacturing Event Analytics (Python, Kafka-compatible streaming, Elasticsearch)
- Implements a Python producer/consumer pipeline for manufacturing work-order events using Kafka-compatible Redpanda and Elasticsearch.
- Validates and normalizes event payloads, uses event IDs as idempotent Elasticsearch document IDs, and supports exact work-order history searches.
- Includes Docker Compose services, synthetic JSONL events, explicit Elasticsearch mappings, bounded exponential-backoff retries, and 14 unit tests covering validation, search, retry recovery/exhaustion, and benchmark generation. GitHub Actions verifies live Redpanda-to-Elasticsearch flow and a 100-event synthetic benchmark: 100 published, 100 indexed, zero rejected; measured 119.05 publish events/second and 89.29 consume-and-index events/second on one ephemeral GitHub-hosted runner.
- [Project documentation](distributed-manufacturing-event-analytics/README.md)
- [Analytics CI workflow](.github/workflows/distributed-manufacturing-analytics.yml)

The Kafka and Elasticsearch integration is verified end-to-end in GitHub Actions using ephemeral Redpanda and Elasticsearch containers. Benchmark measurements are indicative single-run CI results, not production capacity claims. No persistent production infrastructure or enterprise data source is provisioned.
