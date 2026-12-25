import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.support_data import (get_work_order, operations_summary, search_incidents, triage_guidance)


def test_summary_counts_are_consistent():
    summary = operations_summary()
    assert summary["work_order_count"] == 4
    assert sum(summary["work_orders_by_status"].values()) == 4
    assert summary["incident_count"] == 3


def test_incident_filters_and_limit():
    rows = search_incidents(severity="critical", status="open", limit=1)
    assert len(rows) == 1
    assert rows[0]["incident_id"] == "INC-501"


def test_rejects_invalid_filter_and_unbounded_limit():
    with pytest.raises(ValueError):
        search_incidents(severity="urgent")
    with pytest.raises(ValueError):
        search_incidents(limit=1000)


def test_work_order_lookup_is_exact():
    assert get_work_order("WO-1001")["status"] == "blocked"
    assert get_work_order("wo-1001") is None


def test_triage_guidance_is_allow_listed():
    assert len(triage_guidance("availability")["steps"]) >= 3
    with pytest.raises(ValueError):
        triage_guidance("arbitrary")


def test_input_validation_rejects_oversized_text():
    with pytest.raises(ValueError):
        search_incidents(text="x" * 121)
