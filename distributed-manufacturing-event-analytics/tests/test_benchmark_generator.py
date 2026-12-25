import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.generate_benchmark_events import generate


def test_generates_requested_number_of_unique_idempotency_keys():
    events = generate(25)
    assert len(events) == 25
    assert len({event["event_id"] for event in events}) == 25
    assert all(event["work_order_id"] == "WO-BENCH-001" for event in events)


def test_rejects_unbounded_benchmark_size():
    import pytest

    with pytest.raises(ValueError, match="count_must_be_between"):
        generate(100001)
