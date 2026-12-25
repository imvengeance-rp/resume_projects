# Requirements, UAT and Traceability

## Business requirements
| ID | Requirement | Acceptance criterion | Test |
|---|---|---|---|
| FR-01 | Ingest work-order event CSV | Valid CSV rows are parsed without loss | UAT-01 |
| FR-02 | Detect duplicate event IDs | Every repeated ID after its first occurrence is flagged | UAT-02 |
| FR-03 | Validate mandatory fields and status | Missing fields and unsupported statuses are reported | UAT-03 |
| FR-04 | Produce operational summary | JSON includes row count, exception count, status counts and quantity | UAT-04 |
| NFR-01 | Protect data integrity | Invalid rows are reported, not silently corrected | UAT-03 |
| NFR-02 | Minimize sensitive data | Dataset contains synthetic identifiers only | UAT-05 |

## UAT scenarios
1. **UAT-01 – Standard ingestion:** provide a valid event; verify it contributes to totals.
2. **UAT-02 – Duplicate event:** repeat an event ID; verify the second row is flagged.
3. **UAT-03 – Invalid record:** remove serial number and supply unknown status; verify both issues appear.
4. **UAT-04 – Reporting:** run the CLI; verify summary JSON and exceptions CSV are generated.
5. **UAT-05 – Privacy:** inspect sample data and outputs; verify no names, email addresses, or direct personal identifiers are present.

## Release checklist
- [ ] Unit tests pass.
- [ ] SQL schema and analytical queries reviewed and executed in target PostgreSQL environment.
- [ ] UAT evidence recorded with tester, date, input version and outcome.
- [ ] Exception handling and rollback/reprocessing approach documented.
- [ ] No credentials, secrets or production personal data committed.
- [ ] Release notes and known limitations published.

This document is a sample requirements/UAT artefact; it does not claim customer acceptance or production sign-off.
