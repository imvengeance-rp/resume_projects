"""End-of-day pricing workflow and exception export."""
from __future__ import annotations
import csv
from pathlib import Path
from datetime import datetime, timedelta
from decimal import Decimal
from .ingestion import load_prices
from .data_quality import inspect_prices
from .reconciliation import reconcile

def run_eod(vendor_path: str | Path, internal_path: str | Path, output_dir: str | Path,
            *, now: datetime, tolerance: Decimal, max_age: timedelta = timedelta(hours=24)) -> dict:
    vendor = load_prices(vendor_path)
    internal = load_prices(internal_path)
    quality = inspect_prices(vendor, now=now, max_age=max_age)
    breaks = reconcile(vendor, internal, tolerance=tolerance)
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    with (out / "quality_exceptions.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["instrument_id", "issue"])
        writer.writeheader()
        writer.writerows(quality)
    with (out / "reconciliation.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["instrument_id", "status", "absolute_difference"])
        writer.writeheader()
        for row in breaks:
            writer.writerow({**row, "absolute_difference": row.get("absolute_difference", "")})
    return {"vendor_rows": len(vendor), "internal_rows": len(internal),
            "quality_exceptions": len(quality),
            "price_breaks": sum(r["status"] == "price_break" for r in breaks),
            "reconciliation_rows": len(breaks)}
