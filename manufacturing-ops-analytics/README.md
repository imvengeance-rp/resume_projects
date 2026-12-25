# Manufacturing Operations Data Quality & Support Toolkit

A portfolio project demonstrating practical workflows relevant to enterprise manufacturing data platforms: SQL investigation, data-quality monitoring, Python automation, operational reporting, UAT, requirements traceability, Linux support runbooks, API integration, and GDPR-aware data handling.

## Scope
- Ingests synthetic manufacturing work-order events from CSV.
- Validates required fields, duplicate event IDs, timestamps, status values, quantities, and serial-number formats.
- Produces exception CSV and an operational summary.
- Includes PostgreSQL schema and investigation queries for backlog, throughput, defect rates, serial history, and recurring failure patterns.
- Documents UAT scenarios, requirements traceability, SOPs, incident triage, and privacy controls.

## Quick start
Requires Python 3.10+. The event validator uses only the Python standard library; the PostgreSQL CI verifier uses `psycopg` (installed from `requirements.txt`).

```bash
cd manufacturing-ops-analytics
python -m unittest discover -s tests -v
python src/analyze_events.py --input sample_data/work_orders.csv --output-dir output
```

Expected sample run: 10 source rows, 3 exception rows, 9 unique event IDs, and total valid quantity of 54. The bundled deterministic dataset contains a duplicate event, an invalid status, and a missing serial number. The tool writes `output/exceptions.csv` and `output/summary.json`.

## SQL
Run `sql/schema.sql` and then queries in `sql/operational_queries.sql` against PostgreSQL 14+. GitHub Actions starts a PostgreSQL 16 service, loads deterministic fixtures, executes all five operational queries, and asserts daily throughput, WIP backlog, defect ratio, serial-number history, and rolling-volume spike results.

## Automated verification
- [Latest Manufacturing Ops CI](https://github.com/imvengeance-rp/resume_projects/actions/runs/51847554938) — successful.
- Python unit tests: **11/11 passed**.
- PostgreSQL 16 integration: **5 operational SQL queries executed and assertions passed**.
- Sample analysis: **10 source rows**, **3 exception rows**, **9 unique event IDs**, **54 total valid quantity**.
- [CI-generated exception and summary reports](https://github.com/imvengeance-rp/resume_projects/actions/runs/51847554938/artifacts/17873050353).

## Evidence and limitations
This is a synthetic-data portfolio exercise, not an Apple system integration, production deployment, or live manufacturing dataset. The Python tests validate local rules; PostgreSQL SQL execution is verified in CI against synthetic fixtures. This does not establish experience with a production manufacturing database. No real personal data is included.

## Skills demonstrated
SQL analytics | Python scripting | data integrity | operational support | root-cause investigation | UAT | SOPs | requirements traceability | API concepts | Linux command-line workflow | GDPR-aware data minimization.
