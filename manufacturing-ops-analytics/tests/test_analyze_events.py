import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from analyze_events import analyze


def valid_row(**overrides):
    row = {
        "event_id": "E1",
        "serial_number": "SN-12345",
        "site": "BLR",
        "work_center": "TEST",
        "event_time": "2026-12-20T08:00:00Z",
        "status": "COMPLETED",
        "defect_code": "",
        "quantity": "2",
    }
    row.update(overrides)
    return row


class AnalyzeEventsTests(unittest.TestCase):
    def test_valid_row_has_no_exception(self):
        summary, exceptions = analyze([valid_row()])
        self.assertEqual(summary["source_rows"], 1)
        self.assertEqual(summary["exception_rows"], 0)
        self.assertEqual(summary["total_quantity"], 2)
        self.assertEqual(exceptions, [])

    def test_duplicate_event_is_flagged(self):
        _, exceptions = analyze([valid_row(), valid_row()])
        self.assertIn("duplicate_event_id", exceptions[0]["issues"])

    def test_duplicate_event_ids_are_trimmed_before_comparison(self):
        _, exceptions = analyze([valid_row(event_id="E1"), valid_row(event_id=" E1 ")])
        self.assertIn("duplicate_event_id", exceptions[1]["issues"])

    def test_missing_serial_and_invalid_status_are_flagged(self):
        _, exceptions = analyze([valid_row(serial_number="", status="UNKNOWN")])
        self.assertIn("missing_serial_number", exceptions[0]["issues"])
        self.assertIn("invalid_status", exceptions[0]["issues"])

    def test_invalid_serial_format_is_flagged(self):
        _, exceptions = analyze([valid_row(serial_number="SERIAL-12345")])
        self.assertIn("invalid_serial_number", exceptions[0]["issues"])

    def test_negative_quantity_is_flagged_and_excluded_from_total(self):
        summary, exceptions = analyze([valid_row(quantity="-1")])
        self.assertIn("negative_quantity", exceptions[0]["issues"])
        self.assertEqual(summary["total_quantity"], 0)

    def test_non_integer_quantity_is_flagged_and_excluded_from_total(self):
        summary, exceptions = analyze([valid_row(quantity="1.5")])
        self.assertIn("invalid_quantity", exceptions[0]["issues"])
        self.assertEqual(summary["total_quantity"], 0)

    def test_blank_required_fields_are_reported(self):
        _, exceptions = analyze([valid_row(site=" ", work_center="")])
        self.assertIn("missing_site", exceptions[0]["issues"])
        self.assertIn("missing_work_center", exceptions[0]["issues"])

    def test_invalid_timestamp_is_flagged(self):
        _, exceptions = analyze([valid_row(event_time="not-a-timestamp")])
        self.assertIn("invalid_event_time", exceptions[0]["issues"])

    def test_empty_input_returns_zeroed_summary(self):
        summary, exceptions = analyze([])
        self.assertEqual(summary["source_rows"], 0)
        self.assertEqual(summary["exception_rows"], 0)
        self.assertEqual(summary["total_quantity"], 0)
        self.assertEqual(summary["unique_event_ids"], 0)
        self.assertEqual(exceptions, [])

    def test_valid_status_counts_and_valid_quantities_are_preserved(self):
        rows = [
            valid_row(event_id="E1", status="RECEIVED", quantity="3"),
            valid_row(event_id="E2", status="COMPLETED", quantity="4"),
            valid_row(event_id="E3", status="INVALID", quantity="bad"),
        ]
        summary, _ = analyze(rows)
        self.assertEqual(summary["status_counts"], {"COMPLETED": 1, "RECEIVED": 1})
        self.assertEqual(summary["total_quantity"], 7)


if __name__ == "__main__":
    unittest.main()
