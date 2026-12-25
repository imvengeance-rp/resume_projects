# Manufacturing Operations Data Quality & Support Toolkit

A portfolio project demonstrating practical workflows relevant to enterprise manufacturing data platforms: SQL investigation, data-quality monitoring, Python automation, operational reporting, UAT, requirements traceability, Linux support runbooks, API integration, and GDPR-aware data handling.

## Scope
- Ingests synthetic manufacturing work-order events from CSV.
- Validates required fields, duplicate event IDs, timestamps, status values, and serial-number formats.
- Produces exception CSV and an operational summary.
- Includes PostgreSQL schema and investigation queries for backlog, throughput, defect rates, and recurring failure patterns.
- Documents UAT scenarios, requirements traceability, SOPs, incident triage, and privacy controls.

## Quick start
Requires Python 3.10+; runtime uses only the Python standard library.

```bash
cd manufacturing-ops-analytics
python -m unittest discover -s tests -v
python src/analyze_events.py --input sample_data/work_orders.csv --output-dir output
```

Expected sample run: 10 source rows, 1 duplicate event, 1 invalid status, 1 missing serial number; the tool writes `output/exceptions.csv` and `output/summary.json`. Counts are deterministic for the bundled synthetic dataset.

## SQL
Run `sql/schema.sql` and then queries in `sql/operational_queries.sql` against PostgreSQL. The SQL is written for PostgreSQL 14+.

## Evidence and limitations
This is a synthetic-data portfolio exercise, not an Apple system integration, production deployment, or live manufacturing dataset. The Python tests validate the local rules; SQL scripts are provided for review and should be executed against a PostgreSQL instance before claiming database execution experience. No real personal data is included.

## Skills demonstrated
SQL analytics | Python scripting | data integrity | operational support | root-cause investigation | UAT | SOPs | requirements traceability | API concepts | Linux command-line workflow | GDPR-aware data minimization.
