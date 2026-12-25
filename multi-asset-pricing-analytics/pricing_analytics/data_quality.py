from __future__ import annotations
from datetime import datetime, timedelta, timezone
from decimal import Decimal

def inspect_prices(rows: list[dict], *, now: datetime, max_age: timedelta = timedelta(hours=24)) -> list[dict]:
    """Return one exception per detected issue; input rows are never mutated."""
    if now.tzinfo is None:
        raise ValueError("now must be timezone-aware")
    exceptions, seen = [], set()
    for row in rows:
        instrument = row.get("instrument_id", "")
        if instrument in seen:
            exceptions.append({"instrument_id": instrument, "issue": "duplicate_instrument"})
        seen.add(instrument)
        price = row.get("price")
        if not isinstance(price, Decimal) or not price.is_finite() or price <= 0:
            exceptions.append({"instrument_id": instrument, "issue": "invalid_price"})
        timestamp = row.get("as_of")
        if not isinstance(timestamp, datetime) or timestamp.tzinfo is None:
            exceptions.append({"instrument_id": instrument, "issue": "invalid_timestamp"})
        else:
            age = now.astimezone(timezone.utc) - timestamp.astimezone(timezone.utc)
            if age < timedelta(0):
                exceptions.append({"instrument_id": instrument, "issue": "future_timestamp"})
            elif age > max_age:
                exceptions.append({"instrument_id": instrument, "issue": "stale_price"})
    return exceptions
