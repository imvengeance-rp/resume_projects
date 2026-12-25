from __future__ import annotations
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
import pandas as pd

REQUIRED = {"instrument_id", "asset_class", "currency", "price", "as_of"}

def _decimal(value: str, row_number: int) -> Decimal:
    try:
        result = Decimal(value)
    except (InvalidOperation, TypeError):
        raise ValueError(f"row {row_number}: price must be numeric") from None
    if not result.is_finite() or result <= 0:
        raise ValueError(f"row {row_number}: price must be finite and greater than zero")
    return result

def load_prices(path: str | Path) -> list[dict]:
    """Load a CSV file and reject malformed headers or invalid required fields."""
    # Read every field as text so prices reach Decimal without float rounding.
    frame = pd.read_csv(path, dtype=str, keep_default_na=False, index_col=False,
                        encoding="utf-8-sig").fillna("")
    missing = REQUIRED - set(frame.columns)
    if missing:
        raise ValueError("missing required columns: " + ", ".join(sorted(missing)))
    rows = []
    for number, raw in enumerate(frame.to_dict("records"), start=2):
        row = {key: raw[key].strip() for key in REQUIRED}
        empty = [key for key, value in row.items() if not value]
        if empty:
            raise ValueError(f"row {number}: empty required fields: {', '.join(sorted(empty))}")
        try:
            as_of = datetime.fromisoformat(row["as_of"].replace("Z", "+00:00"))
        except ValueError:
            raise ValueError(f"row {number}: as_of must be ISO-8601") from None
        if as_of.tzinfo is None:
            raise ValueError(f"row {number}: as_of must include a timezone")
        rows.append({"instrument_id": row["instrument_id"],
                     "asset_class": row["asset_class"].upper(),
                     "currency": row["currency"].upper(),
                     "price": _decimal(row["price"], number), "as_of": as_of})
    return rows
