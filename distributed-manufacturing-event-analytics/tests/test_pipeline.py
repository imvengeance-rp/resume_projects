import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.pipeline import build_search_query, elastic_document_id, index_with_retry, load_events, normalize_event

VALID = {
    "event_id": "EVT-1", "work_order_id": "WO-1", "event_type": "started",
    "status": "IN_PROGRESS", "quantity": 3, "occurred_at": "2026-12-21T08:15:00Z",
    "site": "BLR-01", "serial_number": "SN-1",
}


def test_normalizes_valid_event_and_uses_event_id_for_idempotency():
    event = normalize_event(VALID)
    assert event["status"] == "in_progress"
    assert event["occurred_at"].endswith("+00:00")
    assert elastic_document_id(event) == "EVT-1"


@pytest.mark.parametrize("patch,reason", [
    ({"status": "unknown"}, "invalid_status"),
    ({"quantity": -1}, "invalid_quantity"),
    ({"quantity": True}, "invalid_quantity"),
    ({"occurred_at": "not-a-date"}, "invalid_occurred_at"),
    ({"occurred_at": "2026-12-21T08:15:00"}, "occurred_at_requires_timezone"),
    ({"event_id": ""}, "invalid_event_id"),
])
def test_rejects_invalid_events(patch, reason):
    event = {**VALID, **patch}
    with pytest.raises(ValueError, match=reason):
        normalize_event(event)


def test_rejects_missing_fields():
    with pytest.raises(ValueError, match="missing_required_fields"):
        normalize_event({"event_id": "x"})


def test_query_is_scoped_to_exact_work_order_and_sorted():
    query = build_search_query("WO-1")
    assert query["query"]["term"]["work_order_id"] == "WO-1"
    assert query["sort"] == [{"occurred_at": "asc"}]


def test_rejects_blank_search_key():
    with pytest.raises(ValueError):
        build_search_query(" ")


def test_sample_file_loads_four_events():
    sample = Path(__file__).resolve().parents[1] / "sample_data" / "events.jsonl"
    assert len(load_events(str(sample))) == 4



def test_index_with_retry_recovers_after_transient_failures(monkeypatch):
    import src.pipeline as pipeline

    calls = {"count": 0}

    class FlakyElasticsearch:
        def index(self, **kwargs):
            calls["count"] += 1
            if calls["count"] < 3:
                raise ConnectionError("temporary unavailable")

    monkeypatch.setattr(pipeline.time, "sleep", lambda _: None)
    index_with_retry(FlakyElasticsearch(), normalize_event(VALID), attempts=3)
    assert calls["count"] == 3


def test_index_with_retry_fails_after_retry_budget(monkeypatch):
    import src.pipeline as pipeline

    class UnavailableElasticsearch:
        def index(self, **kwargs):
            raise ConnectionError("unavailable")

    monkeypatch.setattr(pipeline.time, "sleep", lambda _: None)
    with pytest.raises(RuntimeError, match="failed_after_retries"):
        index_with_retry(UnavailableElasticsearch(), normalize_event(VALID), attempts=2)


def test_index_with_retry_rejects_zero_attempts():
    class Dummy:
        pass

    with pytest.raises(ValueError, match="attempts_must_be_positive"):
        index_with_retry(Dummy(), normalize_event(VALID), attempts=0)
