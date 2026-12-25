# Multi-Asset Pricing & Financial Data Quality Analytics

A reproducible Python project demonstrating reference-price ingestion, schema validation, data-quality controls, vendor/internal reconciliation, end-of-day (EOD) exception reporting, and fixed-income calculations.

## Capabilities

- **Price ingestion:** validates required CSV columns, blank fields, ISO-8601 timestamps, and finite positive prices; normalizes asset-class and currency codes.
- **Data quality:** detects duplicate instrument IDs, invalid prices/timestamps, future-dated records, and stale prices.
- **Reconciliation:** compares vendor and internal reference prices, flags missing records and price breaks, and applies a configurable Decimal tolerance.
- **EOD workflow:** writes quality-exception and reconciliation CSV reports plus a machine-readable summary.
- **Bond analytics:** calculates coupon payments, dirty price, accrued interest, clean price, and yield to maturity (YTM) using Decimal arithmetic and bisection.
- **SQL analytics:** includes a reusable SQLite query pack for vendor/internal full-outer-join-style reconciliation, latest-record ranking with ROW_NUMBER, sequential price-movement detection with LAG, latest-row feed-freshness monitoring, and daily per-instrument pricing summaries.
- **Automated tests:** exercises valid and invalid ingestion, quality boundaries, reconciliation, bond pricing, YTM round trips, and EOD report generation.

Pandas handles CSV ingestion and report export. The application reconciliation routine executes a SQL join in an in-memory SQLite database. Additional analytical SQL examples are in [sql/analytics.sql](sql/analytics.sql); they are also exercised by dedicated SQLite regression tests.

## Run locally

Requires Python 3.10+.

    python -m venv .venv
    source .venv/bin/activate
    python -m pip install -e '.[test]'
    python -m pytest

All included prices are **synthetic demonstration data**, not live market data or licensed vendor feeds. Reconciliation compares rows supplied in each file; it does not connect to Bloomberg, Refinitiv, exchanges, or production reference-data systems. Bond pricing assumes regular coupon periods and a plain-vanilla fixed-rate instrument; it is an educational calculation module, not a production valuation library.

## Project structure

    multi-asset-pricing-analytics/
    ├── data/
    ├── pricing_analytics/
    ├── sql/
    │   └── analytics.sql
    ├── pricing_analytics/
    ├── tests/
    └── pyproject.toml

**Verified on the previous application revision:** 25 tests passed on each of Python 3.10, 3.11, and 3.12 (75 test executions) in [GitHub Actions run 51856451346](https://github.com/imvengeance-rp/resume_projects/actions/runs/51856451346). The latest Pandas/SQLite update and SQL query pack have not yet been re-run in CI.