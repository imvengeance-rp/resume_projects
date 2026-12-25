"""Regression tests execute the query sections from sql/analytics.sql."""
from pathlib import Path
import sqlite3

SQL_PATH = Path(__file__).parents[1] / "sql" / "analytics.sql"


def section(sql: str, start: str, end: str | None = None) -> str:
    # Drop the rest of the heading line: it is comment text, not SQL.
    result = sql.split(start, 1)[1].split("\n", 1)[1]
    return result.split(end, 1)[0].strip() if end else result.strip()


def db():
    conn = sqlite3.connect(":memory:")
    conn.executescript("""
        CREATE TABLE vendor_prices (
            instrument_id TEXT PRIMARY KEY, asset_class TEXT, currency TEXT,
            price TEXT, as_of TEXT
        );
        CREATE TABLE internal_prices (
            instrument_id TEXT PRIMARY KEY, asset_class TEXT, currency TEXT,
            price TEXT, as_of TEXT
        );
        CREATE TABLE price_history (
            instrument_id TEXT, asset_class TEXT, currency TEXT,
            price TEXT, source TEXT, as_of TEXT
        );
    """)
    return conn


def test_reconciliation_tolerance_boundary_is_match():
    sql = SQL_PATH.read_text()
    query = section(sql, "-- 1. Vendor-versus-internal reconciliation.",
                    "-- 2. Latest observation")
    conn = db()
    conn.execute("INSERT INTO vendor_prices VALUES (?,?,?,?,?)",
                 ("BOND-1", "BOND", "USD", "100.00", "2026-12-25T16:00:00Z"))
    conn.execute("INSERT INTO internal_prices VALUES (?,?,?,?,?)",
                 ("BOND-1", "BOND", "USD", "99.99", "2026-12-25T16:00:00Z"))
    row = conn.execute(query, {"tolerance": 0.01}).fetchone()
    assert row[5] == 0.01
    assert row[8] == "match"


def test_feed_freshness_counts_only_latest_instrument_source_row():
    sql = SQL_PATH.read_text()
    query = section(sql, "-- 4. Feed freshness monitoring.",
                    "-- 5. Daily control summary")
    conn = db()
    conn.executemany("INSERT INTO price_history VALUES (?,?,?,?,?,?)", [
        ("BOND-1", "BOND", "USD", "100.00", "VENDOR_A", "2026-12-26T03:00:00Z"),
        ("BOND-1", "BOND", "USD", "99.00", "VENDOR_A", "2026-12-25T03:00:00Z"),
    ])
    row = conn.execute(query, {
        "as_of_utc": "2026-12-26T04:00:00Z", "max_age_hours": 12
    }).fetchone()
    assert row[2] == 1
    assert row[3] == 0


def test_daily_summary_groups_prices_per_instrument():
    sql = SQL_PATH.read_text()
    query = section(sql, "-- 5. Daily control summary")
    conn = db()
    conn.executemany("INSERT INTO price_history VALUES (?,?,?,?,?,?)", [
        ("BOND-1", "BOND", "USD", "100.00", "VENDOR_A", "2026-12-26T03:00:00Z"),
        ("BOND-2", "BOND", "USD", "200.00", "VENDOR_A", "2026-12-26T03:00:00Z"),
    ])
    rows = conn.execute(query).fetchall()
    assert len(rows) == 2
    assert {row[1] for row in rows} == {"BOND-1", "BOND-2"}
    assert {row[5] for row in rows} == {100.0, 200.0}
