"""Read-only support data access and validation logic."""
from __future__ import annotations

import csv
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "sample_data"
MAX_RESULTS = 50
SEVERITIES = {"critical", "high", "medium", "low"}
STATUSES = {"open", "investigating", "resolved", "closed"}


def _read_csv(name: str) -> list[dict[str, str]]:
    with (DATA / name).open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def _bounded_limit(limit: int) -> int:
    if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= MAX_RESULTS:
        raise ValueError(f"limit must be an integer between 1 and {MAX_RESULTS}")
    return limit


def operations_summary() -> dict[str, Any]:
    orders = _read_csv("work_orders.csv")
    incidents = _read_csv("incidents.csv")
    by_status: dict[str, int] = {}
    by_severity: dict[str, int] = {}
    for row in orders:
        by_status[row["status"]] = by_status.get(row["status"], 0) + 1
    for row in incidents:
        by_severity[row["severity"]] = by_severity.get(row["severity"], 0) + 1
    return {"work_order_count": len(orders), "work_orders_by_status": by_status,
            "incident_count": len(incidents), "incidents_by_severity": by_severity}


def search_incidents(severity: str | None = None, status: str | None = None,
                     text: str = "", limit: int = 10) -> list[dict[str, str]]:
    limit = _bounded_limit(limit)
    if severity is not None and (not isinstance(severity, str) or severity not in SEVERITIES):
        raise ValueError("unsupported severity")
    if status is not None and (not isinstance(status, str) or status not in STATUSES):
        raise ValueError("unsupported status")
    if not isinstance(text, str) or len(text) > 120:
        raise ValueError("text must be a string of at most 120 characters")
    needle = text.casefold()
    rows = _read_csv("incidents.csv")
    matches = [row for row in rows
               if (severity is None or row["severity"] == severity)
               and (status is None or row["status"] == status)
               and (not needle or needle in (row["summary"] + " " + row["category"]).casefold())]
    return matches[:limit]


def get_work_order(work_order_id: str) -> dict[str, str] | None:
    if not isinstance(work_order_id, str) or len(work_order_id) > 24:
        raise ValueError("work_order_id must be a string of at most 24 characters")
    return next((row for row in _read_csv("work_orders.csv")
                 if row["work_order_id"] == work_order_id), None)


def triage_guidance(category: str) -> dict[str, Any]:
    guidance = {
        "availability": ["Confirm service health and recent changes", "Check dependency reachability",
                         "Capture timestamps and correlation IDs", "Escalate using the service runbook"],
        "data_quality": ["Check required fields and source freshness", "Compare source and target records",
                         "Quantify affected work orders", "Record evidence before correcting source data"],
        "integration": ["Check endpoint health and response codes", "Review sanitized request and response metadata",
                        "Verify retry and idempotency behavior", "Escalate persistent failures to the API owner"],
    }
    if not isinstance(category, str) or category not in guidance:
        raise ValueError("unsupported category")
    return {"category": category, "steps": guidance[category]}



def work_order_context(work_order_id: str) -> dict[str, Any] | None:
    """Return one work order with its linked incidents for cross-system triage."""
    order = get_work_order(work_order_id)
    if order is None:
        return None
    linked = [
        row for row in _read_csv("incidents.csv")
        if row["work_order_id"] == work_order_id
    ]
    return {"work_order": order, "related_incidents": linked,
            "related_incident_count": len(linked)}
