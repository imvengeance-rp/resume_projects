import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.support_data import (get_work_order, operations_summary, search_incidents, triage_guidance, work_order_context)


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



def test_work_order_context_correlates_linked_incidents():
    context = work_order_context("WO-1004")
    assert context is not None
    assert context["work_order"]["priority"] == "critical"
    assert context["related_incident_count"] == 1
    assert context["related_incidents"][0]["incident_id"] == "INC-501"


def test_work_order_context_returns_none_for_unknown_order():
    assert work_order_context("WO-9999") is None


@pytest.mark.parametrize("severity", [["critical"], 7, True])
def test_incident_search_rejects_non_string_severity(severity):
    with pytest.raises(ValueError, match="unsupported severity"):
        search_incidents(severity=severity)


@pytest.mark.parametrize("status", [["open"], 7, True])
def test_incident_search_rejects_non_string_status(status):
    with pytest.raises(ValueError, match="unsupported status"):
        search_incidents(status=status)


@pytest.mark.parametrize("category", [["availability"], 7, None])
def test_triage_rejects_non_string_category(category):
    with pytest.raises(ValueError, match="unsupported category"):
        triage_guidance(category)


def test_limit_rejects_boolean_and_float():
    with pytest.raises(ValueError):
        search_incidents(limit=True)
    with pytest.raises(ValueError):
        search_incidents(limit=1.5)


def test_mcp_audit_does_not_log_raw_invalid_input(caplog):
    from src.server import search_incidents as mcp_search_incidents

    secret_query = "private-customer-reference-123"
    with pytest.raises(ValueError):
        mcp_search_incidents(severity="not-a-severity", text=secret_query)
    assert "outcome=error" in caplog.text
    assert "ValueError" in caplog.text
    assert secret_query not in caplog.text


def test_mcp_work_order_context_tool_returns_linked_incidents():
    from src.server import get_work_order_context as mcp_work_order_context

    result = mcp_work_order_context("WO-1004")
    assert result["related_incident_count"] == 1
    assert result["related_incidents"][0]["incident_id"] == "INC-501"
