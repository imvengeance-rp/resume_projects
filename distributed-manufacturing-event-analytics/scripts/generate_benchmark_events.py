"""Generate deterministic synthetic events for repeatable broker/index benchmarks."""
from __future__ import annotations

import argparse
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path


def generate(count: int) -> list[dict]:
    if count < 1 or count > 100_000:
        raise ValueError("count_must_be_between_1_and_100000")
    base = datetime(2026, 12, 25, 12, 0, tzinfo=timezone.utc)
    return [
        {
            "event_id": f"BENCH-{i:06d}",
            "work_order_id": "WO-BENCH-001",
            "event_type": "operation_update",
            "status": "completed" if i % 3 == 0 else "in_progress",
            "quantity": (i % 20) + 1,
            "occurred_at": (base + timedelta(seconds=i)).isoformat(),
            "site": "BLR-01",
            "serial_number": f"SN-BENCH-{i:06d}",
        }
        for i in range(count)
    ]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--count", type=int, default=100)
    parser.add_argument("--output", default="sample_data/benchmark_events.jsonl")
    args = parser.parse_args()
    events = generate(args.count)
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8") as handle:
        for event in events:
            handle.write(json.dumps(event) + "\n")
    print(json.dumps({"generated": len(events), "output": str(output)}))


if __name__ == "__main__":
    main()
