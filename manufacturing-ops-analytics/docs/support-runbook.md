# Operations Support Runbook

## Initial triage
1. Confirm affected site, work center, time window, event IDs and business impact.
2. Establish whether the issue is ingestion delay, malformed data, duplicate delivery, API failure or reporting discrepancy.
3. Capture a minimal reproducible sample; avoid copying personal or confidential data into tickets.
4. Check service health, recent deployment/change history and application logs.
5. Re-run validation against a controlled sample; compare source counts with accepted and rejected counts.
6. Record root cause, workaround, permanent corrective action, owner and next update.

## Linux investigation commands
```bash
date -u
hostname
df -h
free -m
ps -ef | head
grep -iE 'error|timeout|exception' application.log | tail -n 50
awk -F, 'NR>1 {count[$6]++} END {for (s in count) print s,count[s]}' work_orders.csv
```

Use least-privilege access. Redact tokens, credentials, serials and partner-confidential values before sharing logs.

## Escalation
Escalate to platform engineering when errors persist after a controlled retry, data loss is suspected, integrity constraints fail, or multiple sites are affected. Include timestamps in UTC, correlation/event IDs, impact, evidence, attempted steps and a clear ask.

## GDPR-aware handling checklist
- Collect only fields needed for the stated operational purpose.
- Prefer synthetic or pseudonymized identifiers in development and support examples.
- Restrict access by role and retain exports only for an approved period.
- Do not place personal data or secrets in logs, tickets or source control.
- Route data-subject requests, suspected breaches and cross-border transfer questions to the organization's privacy/legal process; this project is not legal advice.
