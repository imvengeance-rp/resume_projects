# Engineering & Technical Operations Project Portfolio

[![Portfolio CI](https://github.com/imvengeance-rp/resume_projects/actions/workflows/ci.yml/badge.svg)](https://github.com/imvengeance-rp/resume_projects/actions/workflows/ci.yml)

A collection of runnable software, data-quality, cloud API, manufacturing analytics, and AI-agent support prototypes. Each project includes source code and scope notes; CI evidence is linked below. Synthetic datasets are used where noted.

## 1. Secure Financial Transaction Platform (Java 21)
- Thread-safe in-memory double-entry transfer ledger using BigDecimal.
- Validates accounts, positive decimal amounts, insufficient funds, and idempotency-key reuse.
- Synchronizes transfer operations; checks balance conservation and concurrent duplicate replay behavior.
- Scope: core ledger simulation; the core itself does not provide durable persistence or production banking security controls.

## 2. Cloud-Deployed Financial Services API & Monitoring Platform
- Separate transaction, order-matching, and telemetry API services with Docker and PostgreSQL-backed adapter support.
- Deployment configuration for Railway and Render, with Neon PostgreSQL used by the transaction and matching services.
- Health, transfer, balance, matching, and telemetry endpoints have been exercised in the hosted demo environment.
- [Deployment guide](deployment/README.md)

## 3. Cloud-Edge Telemetry Ingestion Core (Python 3)
- Thread-safe event ingestion with payload, timestamp, numeric-value, duplicate-ID, and per-device ordering validation.
- Tracks accepted/rejected counts, duplicate events, out-of-order events, and device counts.
- Scope: core ingestion logic and a separate HTTP adapter; do not interpret the in-memory core as a durable streaming platform.

## 4. Manufacturing Operations Data Quality & Support Toolkit (Python, PostgreSQL)
- Validates synthetic work-order events for missing fields, duplicate IDs, invalid serial formats, timestamps, statuses, and quantities.
- Generates machine-readable exception reports and operational summaries.
- Executes five PostgreSQL operational queries covering throughput, WIP backlog, defect ratios, serial history, and volume spikes.
- Includes requirements traceability, UAT scenarios, a Linux investigation runbook, and GDPR-aware data-minimization guidance.
- Verified: 11 Python unit tests and five PostgreSQL 16 query integration checks passed.
- [Project documentation](manufacturing-ops-analytics/README.md)

## 5. Enterprise API & AI Agent Support Server (Python, MCP)
- Implements a Python MCP stdio server with five read-only tools for operational summaries, incident search, work-order lookup, cross-record correlation, and triage guidance.
- Adds strict type validation, bounded inputs, allow-listed filters, and metadata-only audit logging with sensitive-input redaction.
- Verified: 20 automated tests passed.
- [Project documentation](enterprise-api-ai-agent-support/README.md)

## 6. Distributed Manufacturing Event Analytics (Python, Redpanda, Elasticsearch)
- Implements a Python producer/consumer pipeline for synthetic manufacturing events using Kafka-compatible Redpanda and Elasticsearch.
- Validates and normalizes payloads, uses event IDs as idempotent document IDs, and supports work-order history searches.
- Includes Docker Compose, explicit Elasticsearch mappings, bounded retries, and unit tests.
- Verified integration benchmark: 100 synthetic events published and indexed, zero rejected; 119.05 publish events/sec and 89.29 indexing events/sec on one ephemeral CI runner.
- [Project documentation](distributed-manufacturing-event-analytics/README.md)

## 7. Multi-Asset Pricing & Financial Data Quality Analytics (Python)
- Validates vendor/internal CSV price feeds, required schema, timestamps, currencies, and finite positive prices.
- Detects duplicate instruments, invalid and stale prices, future-dated records, and vendor/internal price breaks.
- Produces EOD quality-exception and reconciliation CSV reports.
- Includes fixed-income coupon, dirty-price, accrued-interest, clean-price, and YTM calculations using Decimal arithmetic.
- **Verified:** 25 tests passed on each of Python 3.10, 3.11, and 3.12 (75 executions) in [CI run 51856451346](https://github.com/imvengeance-rp/resume_projects/actions/runs/51856451346). Uses synthetic demonstration prices; no live vendor feed or production market-data connection is configured.
- [Project documentation and source code](multi-asset-pricing-analytics/README.md)

## CI and verification
- [Portfolio CI](.github/workflows/ci.yml)
- [Manufacturing Operations CI](.github/workflows/manufacturing-ops-analytics.yml)
- [Enterprise MCP CI](.github/workflows/enterprise-support-mcp.yml)
- [Distributed Manufacturing Analytics CI](.github/workflows/distributed-manufacturing-analytics.yml)
- [Multi-Asset Pricing CI](.github/workflows/multi-asset-pricing.yml)

All quantitative results are scoped to the documented synthetic datasets and CI environment. They are not claims of live-market performance or production-scale capacity.
