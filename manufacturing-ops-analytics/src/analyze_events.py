#!/usr/bin/env python3
"""Validate synthetic manufacturing work-order events and emit operational outputs."""
import argparse
import csv
import json
import re
from collections import Counter
from datetime import datetime
from pathlib import Path

VALID_STATUSES = {"RECEIVED", "IN_PROGRESS", "COMPLETED", "REJECTED"}
REQUIRED = ("event_id", "serial_number", "site", "work_center", "event_time", "status", "quantity")
SERIAL_RE = re.compile(r"^SN-\d{5}$")


def analyze(rows):
    seen = set()
    exceptions = []
    status_counts = Counter()
    total_quantity = 0

    for line, row in enumerate(rows, start=2):
        issues = []
        event_id = (row.get("event_id") or "").strip()
        if not event_id:
            issues.append("missing_event_id")
        elif event_id in seen:
            issues.append("duplicate_event_id")
        else:
            seen.add(event_id)

        for field in REQUIRED:
            if not (row.get(field) or "").strip():
                issues.append(f"missing_{field}")

        serial = (row.get("serial_number") or "").strip()
        if serial and not SERIAL_RE.fullmatch(serial):
            issues.append("invalid_serial_number")

        status = (row.get("status") or "").strip()
        if status and status not in VALID_STATUSES:
            issues.append("invalid_status")

        timestamp = (row.get("event_time") or "").strip()
        try:
            datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
        except ValueError:
            if timestamp:
                issues.append("invalid_event_time")

        quantity_text = (row.get("quantity") or "").strip()
        try:
            quantity = int(quantity_text)
            if quantity < 0:
                issues.append("negative_quantity")
            else:
                total_quantity += quantity
        except (TypeError, ValueError):
            if quantity_text:
                issues.append("invalid_quantity")

        if status in VALID_STATUSES:
            status_counts[status] += 1

        if issues:
            exceptions.append({
                "source_line": line,
                "event_id": event_id,
                "issues": "|".join(issues),
            })

    summary = {
        "source_rows": len(rows),
        "exception_rows": len(exceptions),
        "status_counts": dict(sorted(status_counts.items())),
        "total_quantity": total_quantity,
        "unique_event_ids": len(seen),
    }
    return summary, exceptions


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--output-dir", default="output")
    args = parser.parse_args()
    with open(args.input, newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    summary, exceptions = analyze(rows)
    out = Path(args.output_dir)
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "summary.json", "w", encoding="utf-8") as handle:
        json.dump(summary, handle, indent=2)
    with open(out / "exceptions.csv", "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["source_line", "event_id", "issues"])
        writer.writeheader()
        writer.writerows(exceptions)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
