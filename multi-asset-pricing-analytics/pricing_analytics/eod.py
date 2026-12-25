"""End-of-day pricing workflow and exception export."""
from __future__ import annotations
from pathlib import Path
from datetime import datetime, timedelta
from decimal import Decimal
import pandas as pd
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
    pd.DataFrame(quality, columns=["instrument_id", "issue"]).to_csv(
        out / "quality_exceptions.csv", index=False)
    pd.DataFrame(breaks, columns=["instrument_id", "status", "absolute_difference"]).to_csv(
        out / "reconciliation.csv", index=False)
    return {"vendor_rows": len(vendor), "internal_rows": len(internal),
            "quality_exceptions": len(quality),
            "price_breaks": sum(r["status"] == "price_break" for r in breaks),
            "reconciliation_rows": len(breaks)}
