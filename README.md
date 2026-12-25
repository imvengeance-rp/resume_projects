# Engineering & Technical Operations Project Portfolio

[![Portfolio CI](https://github.com/imvengeance-rp/resume_projects/actions/workflows/ci.yml/badge.svg)](https://github.com/imvengeance-rp/resume_projects/actions/workflows/ci.yml)

A collection of runnable software, data-quality, cloud API, manufacturing analytics, and AI-agent support prototypes. Each project includes source code and scope notes; CI evidence is linked below. Synthetic datasets are used where noted.

## 1. Secure Financial Transaction Platform (Java 21)
- Thread-safe in-memory double-entry transfer ledger using `BigDecimal`.
- Validates accounts, positive decimal amounts, insufficient funds, and idempotency-key reuse.
- Synchronizes transfer operations; checks balance conservation and concurrent duplicate replay behavior.
- Scope: core ledger simulation; the core itself does not provide durable persistence or production banking security controls.

## 2. Cloud-Deployed Financial Services API & Monitoring Platform
- Separate transaction, order-matching, and telemetry API services with Docker and PostgreSQL-backed adapter support.
- Deployment configuration for Railway and Render, with Neon PostgreSQL used by the transaction and matching services.
- Health, transfer, balance, matching, and telemetry endpoints have been exercised in the hosted demo environment.
- [Deployment guide](deployment/README.md) · [Transaction API](deployment/transaction-api/README.md) · [Matching API](deployment/matching-api/README.md) · [Telemetry API](deployment/telemetry-api/README.md)

## 3. Cloud-Edge Telemetry Ingestion Core (Python 3)
- Thread-safe event ingestion with payload, timestamp, numeric-value, duplicate-ID, and per-device ordering validation.
- Tracks accepted/rejected counts, duplicate events, out-of-order events, and device counts.
- Scope: core ingestion logic and a separate HTTP adapter; do not interpret the in-memory core as a durable streaming platform.

## Portfolio CI and deployment verification
- [Latest Portfolio CI — all jobs successful](https://github.com/imvengeance-rp/resume_projects/actions/runs/51847554942)
- Java 21 transaction and matching regression checks passed.
- Python 3.13 telemetry tests passed.
- PostgreSQL-backed Java adapter smoke tests and telemetry API integration tests passed.
- All deployment containers built successfully in CI.
- [Workflow definition](.github/workflows/ci.yml)

## 4. Manufacturing Operations Data Quality & Support Toolkit (Python, PostgreSQL)
- Validates synthetic work-order events for missing fields, duplicate IDs, invalid serial formats, timestamps, statuses, and quantities.
- Generates machine-readable exception reports and operational summaries.
- Executes and asserts five PostgreSQL operational queries covering throughput, WIP backlog, defect ratios, serial history, and volume spikes.
- Includes requirements traceability, UAT scenarios, a Linux investigation runbook, and GDPR-aware data-minimization guidance.
- **Verified:** 11/11 Python unit tests passed; five SQL queries passed against PostgreSQL 16; bundled sample analysis processed 10 rows, flagged 3 exception rows, and reported 9 unique event IDs and 54 valid quantity.
- [Project documentation](manufacturing-ops-analytics/README.md) · [Successful CI run and report artifact](https://github.com/imvengeance-rp/resume_projects/actions/runs/51847554938)

This project uses synthetic data. Kafka and MCP are documented extension patterns in this toolkit, not integrations delivered by this project. No production manufacturing database is connected.

## 5. Enterprise API & AI Agent Support Server (Python, MCP)
- Implements a Python MCP stdio server with five read-only tools for operational summaries, incident search, work-order lookup, cross-record correlation, and triage guidance.
- Adds strict type validation, bounded inputs, allow-listed filters, and metadata-only audit logging with sensitive-input redaction.
- **Verified:** 20 automated tests passed, including malformed-input handling, linked-incident context, and audit-log redaction.
- [Project documentation](enterprise-api-ai-agent-support/README.md) · [MCP CI workflow](.github/workflows/enterprise-support-mcp.yml)

The MCP server and local tools are implemented; they are not connected to enterprise APIs, production databases, ticketing platforms, or a production MCP client. Data is synthetic and all tools are read-only.

## 6. Distributed Manufacturing Event Analytics (Python, Kafka-compatible streaming, Elasticsearch)
- Implements a Python producer/consumer pipeline for manufacturing work-order events using Kafka-compatible Redpanda and Elasticsearch.
- Validates and normalizes event payloads, uses event IDs as idempotent Elasticsearch document IDs, and supports exact work-order history searches.
- Includes Docker Compose services, explicit Elasticsearch mappings, bounded exponential-backoff retries, and unit tests.
- **Verified integration benchmark:** 100 synthetic events published and indexed, zero rejected; measured 119.05 publish events/second and 89.29 consume-and-index events/second on one ephemeral GitHub-hosted runner.
- [Project documentation](distributed-manufacturing-event-analytics/README.md) · [Successful integration benchmark run](https://github.com/imvengeance-rp/resume_projects/actions/runs/51845886396)

The Redpanda-to-Elasticsearch integration is verified end-to-end in ephemeral GitHub Actions containers. Benchmark figures are indicative single-run CI measurements, not production capacity claims. No persistent production infrastructure or enterprise data source is provisioned.

## Run selected projects locally

See each project README for prerequisites and commands:
- [Manufacturing data-quality toolkit](manufacturing-ops-analytics/README.md)
- [MCP operational support server](enterprise-api-ai-agent-support/README.md)
- [Distributed event analytics](distributed-manufacturing-event-analytics/README.md)
- [Deployment adapters](deployment/README.md)
