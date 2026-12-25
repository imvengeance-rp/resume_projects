from decimal import Decimal

def reconcile(vendor_rows: list[dict], internal_rows: list[dict], *, tolerance: Decimal = Decimal("0.01")) -> list[dict]:
    """Compare supplied rows by instrument; report missing and out-of-tolerance values."""
    if tolerance < 0:
        raise ValueError("tolerance cannot be negative")
    vendor = {row["instrument_id"]: row for row in vendor_rows}
    internal = {row["instrument_id"]: row for row in internal_rows}
    report = []
    for instrument in sorted(set(vendor) | set(internal)):
        if instrument not in vendor:
            report.append({"instrument_id": instrument, "status": "missing_vendor"})
        elif instrument not in internal:
            report.append({"instrument_id": instrument, "status": "missing_internal"})
        else:
            delta = abs(vendor[instrument]["price"] - internal[instrument]["price"])
            report.append({"instrument_id": instrument,
                           "status": "match" if delta <= tolerance else "price_break",
                           "absolute_difference": delta})
    return report
