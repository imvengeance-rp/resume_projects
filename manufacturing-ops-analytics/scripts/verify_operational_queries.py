"""Execute the portfolio's five PostgreSQL operational queries against deterministic fixtures."""
from __future__ import annotations

import os
from datetime import date
from decimal import Decimal

import psycopg


ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def statements(sql: str) -> list[str]:
    return [part.strip() for part in sql.split(";") if part.strip()]


def main() -> None:
    database_url = os.environ["DATABASE_URL"]
    with psycopg.connect(database_url) as conn:
        schema = open(os.path.join(ROOT, "sql", "schema.sql"), encoding="utf-8").read()
        for statement in statements(schema):
            conn.execute(statement)

        fixture = []
        for day in range(1, 9):
            fixture.append((
                f"EVT-{day:02d}", "SN-00001" if day == 1 else f"SN-{day:05d}",
                "BLR-01", "ASSEMBLY", f"2026-12-{day:02d}T08:00:00+00:00",
                "RECEIVED", None, 1,
            ))
        fixture.extend([
            ("EVT-09", "SN-00001", "BLR-01", "ASSEMBLY",
             "2026-12-09T08:00:00+00:00", "COMPLETED", None, 2),
            ("EVT-10", "SN-00010", "BLR-01", "ASSEMBLY",
             "2026-12-09T09:00:00+00:00", "REJECTED", "DEF-01", 1),
        ])
        with conn.cursor() as cursor:
            cursor.executemany(
                """INSERT INTO manufacturing_events
               (event_id, serial_number, site, work_center, event_time, status, defect_code, quantity)
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""",
                fixture,
            )

        query_file = open(os.path.join(ROOT, "sql", "operational_queries.sql"), encoding="utf-8").read()
        results = []
        for statement in statements(query_file):
            cursor = conn.execute(statement)
            results.append(cursor.fetchall())

    daily, backlog, defect_rate, serial_history, spikes = results
    assert len(daily) == 9, daily
    assert any(row[0].date() == date(2026, 12, 9) and row[2] == 2 and row[3] == 1 for row in daily), daily
    assert backlog == [("BLR-01", "ASSEMBLY", 8, 8)], backlog
    assert len(defect_rate) == 1 and abs(float(defect_rate[0][1]) - (1 / 11)) < 1e-9, defect_rate
    assert any(row[0] == "SN-00001" and row[1] == "EVT-09" and row[4] == "RECEIVED"
               for row in serial_history), serial_history
    assert len(spikes) == 1 and spikes[0][0] == "BLR-01" and spikes[0][2] == 2, spikes
    print({
        "sql_queries_executed": len(results),
        "daily_throughput_groups": len(daily),
        "wip_backlog_rows": len(backlog),
        "defect_rate_rows": len(defect_rate),
        "serial_history_rows": len(serial_history),
        "volume_spikes": len(spikes),
        "status": "passed",
    })


if __name__ == "__main__":
    main()
