import sqlite3
from contextlib import closing
from decimal import Decimal

def reconcile(vendor_rows: list[dict], internal_rows: list[dict], *, tolerance: Decimal = Decimal("0.01")) -> list[dict]:
    """Compare supplied rows by instrument; report missing and out-of-tolerance values."""
    if tolerance < 0:
        raise ValueError("tolerance cannot be negative")
    vendor = {row["instrument_id"]: str(row["price"]) for row in vendor_rows}
    internal = {row["instrument_id"]: str(row["price"]) for row in internal_rows}
    with closing(sqlite3.connect(":memory:")) as db:
        db.execute("CREATE TABLE vendor (instrument_id TEXT PRIMARY KEY, price TEXT)")
        db.execute("CREATE TABLE internal (instrument_id TEXT PRIMARY KEY, price TEXT)")
        db.executemany("INSERT INTO vendor VALUES (?, ?)", vendor.items())
        db.executemany("INSERT INTO internal VALUES (?, ?)", internal.items())
        joined = db.execute("""
            SELECT v.instrument_id, v.price, i.price
            FROM vendor AS v LEFT JOIN internal AS i USING (instrument_id)
            UNION ALL
            SELECT i.instrument_id, NULL, i.price
            FROM internal AS i LEFT JOIN vendor AS v USING (instrument_id)
            WHERE v.instrument_id IS NULL
            ORDER BY 1
        """).fetchall()
    report = []
    for instrument, vendor_price, internal_price in joined:
        if vendor_price is None:
            report.append({"instrument_id": instrument, "status": "missing_vendor"})
        elif internal_price is None:
            report.append({"instrument_id": instrument, "status": "missing_internal"})
        else:
            delta = abs(Decimal(vendor_price) - Decimal(internal_price))
            report.append({"instrument_id": instrument,
                           "status": "match" if delta <= tolerance else "price_break",
                           "absolute_difference": delta})
    return report
