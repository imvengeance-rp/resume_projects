from datetime import datetime, timedelta, timezone
from decimal import Decimal as D
import pytest
from pricing_analytics.ingestion import load_prices
from pricing_analytics.data_quality import inspect_prices
from pricing_analytics.reconciliation import reconcile
from pricing_analytics.bond_pricing import coupon_payment, dirty_price, accrued_interest, clean_price, yield_to_maturity
from pricing_analytics.eod import run_eod

NOW = datetime(2026, 12, 26, 12, tzinfo=timezone.utc)

def row(i="ABC", p="100", age=1):
    return {"instrument_id": i, "price": D(p), "as_of": NOW - timedelta(hours=age)}

def test_ingestion_reads_and_normalizes_csv():
    rows = load_prices("data/vendor_prices.csv")
    assert len(rows) == 3 and rows[0]["asset_class"] == "BOND"
    assert rows[0]["price"] == D("98.75")

def test_ingestion_rejects_missing_header(tmp_path):
    p = tmp_path / "bad.csv"
    p.write_text("instrument_id,price\nABC,10\n")
    with pytest.raises(ValueError, match="missing required columns"):
        load_prices(p)

@pytest.mark.parametrize("price", ["0", "-1", "NaN", "Infinity", "bad"])
def test_ingestion_rejects_invalid_prices(tmp_path, price):
    p = tmp_path / "bad.csv"
    p.write_text("instrument_id,asset_class,currency,price,as_of\nA,EQ,USD," + price + ",2026-12-25T00:00:00+00:00\n")
    with pytest.raises(ValueError, match="price"):
        load_prices(p)

def test_ingestion_rejects_invalid_timestamp(tmp_path):
    p = tmp_path / "bad.csv"
    p.write_text("instrument_id,asset_class,currency,price,as_of\nA,EQ,USD,10,not-a-date\n")
    with pytest.raises(ValueError, match="ISO-8601"):
        load_prices(p)

def test_ingestion_rejects_blank_required_value(tmp_path):
    p = tmp_path / "bad.csv"
    p.write_text("instrument_id,asset_class,currency,price,as_of\nA,,USD,10,2026-12-25T00:00:00+00:00\n")
    with pytest.raises(ValueError, match="empty required"):
        load_prices(p)

def test_quality_clean_row():
    assert inspect_prices([row()], now=NOW) == []

def test_quality_duplicate():
    assert inspect_prices([row(), row()], now=NOW) == [{"instrument_id":"ABC","issue":"duplicate_instrument"}]

def test_quality_stale_and_future():
    result = inspect_prices([row(age=30), row("FUT", age=-1)], now=NOW)
    assert {x["issue"] for x in result} == {"stale_price", "future_timestamp"}

def test_quality_invalid_timestamp_and_price():
    result = inspect_prices([{"instrument_id":"X","price":D("-1"),"as_of":NOW.replace(tzinfo=None)}], now=NOW)
    assert {x["issue"] for x in result} == {"invalid_price", "invalid_timestamp"}

def test_quality_requires_timezone_aware_now():
    with pytest.raises(ValueError, match="timezone-aware"):
        inspect_prices([], now=datetime(2026, 12, 26))

def test_reconciliation_match_and_break():
    result = reconcile([row(p="100")], [row(p="99.5")], tolerance=D("0.25"))
    assert result[0]["status"] == "price_break" and result[0]["absolute_difference"] == D("0.5")

def test_reconciliation_missing_sources():
    result = reconcile([row()], [row("OTHER")])
    assert [r["status"] for r in result] == ["missing_internal", "missing_vendor"]

def test_reconciliation_tolerance_boundary():
    assert reconcile([row(p="100")], [row(p="99.99")], tolerance=D("0.01"))[0]["status"] == "match"

def test_reconciliation_rejects_negative_tolerance():
    with pytest.raises(ValueError):
        reconcile([], [], tolerance=D("-0.01"))

def test_coupon_payment():
    assert coupon_payment(D("1000"), D("0.06"), 2) == D("30.00")

def test_bond_par_price():
    assert abs(dirty_price(D("1000"), D("0.06"), D("0.06"), 10, 2) - D("1000")) < D("0.000001")

def test_bond_premium_and_discount():
    assert dirty_price(D("1000"), D("0.08"), D("0.05"), 10) > D("1000")
    assert dirty_price(D("1000"), D("0.04"), D("0.06"), 10) < D("1000")

def test_accrued_and_clean_dirty_relationship():
    accrued = accrued_interest(D("1000"), D("0.06"), D("0.5"))
    assert accrued == D("15.000")
    assert clean_price(D("1015"), accrued) == D("1000.000")

def test_accrued_fraction_bounds():
    with pytest.raises(ValueError):
        accrued_interest(D("1000"), D("0.05"), D("1.2"))

def test_ytm_round_trip():
    price = dirty_price(D("1000"), D("0.05"), D("0.07"), 12)
    solved = yield_to_maturity(price, D("1000"), D("0.05"), 12)
    assert abs(solved - D("0.07")) < D("0.000001")

def test_eod_writes_reports(tmp_path):
    summary = run_eod("data/vendor_prices.csv", "data/internal_prices.csv", tmp_path,
                      now=NOW, tolerance=D("0.10"))
    assert summary["vendor_rows"] == 3 and summary["price_breaks"] == 1
    assert (tmp_path / "quality_exceptions.csv").exists()
    assert (tmp_path / "reconciliation.csv").exists()
