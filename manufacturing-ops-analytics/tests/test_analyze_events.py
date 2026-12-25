import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from analyze_events import analyze


class AnalyzeEventsTests(unittest.TestCase):
    def test_valid_row_has_no_exception(self):
        row = {"event_id":"E1","serial_number":"SN-12345","site":"BLR",
               "work_center":"TEST","event_time":"2026-12-20T08:00:00Z",
               "status":"COMPLETED","defect_code":"","quantity":"2"}
        summary, exceptions = analyze([row])
        self.assertEqual(summary["source_rows"], 1)
        self.assertEqual(summary["exception_rows"], 0)
        self.assertEqual(exceptions, [])

    def test_duplicate_event_is_flagged(self):
        row = {"event_id":"E1","serial_number":"SN-12345","site":"BLR",
               "work_center":"TEST","event_time":"2026-12-20T08:00:00Z",
               "status":"COMPLETED","defect_code":"","quantity":"2"}
        _, exceptions = analyze([row, row])
        self.assertIn("duplicate_event_id", exceptions[1]["issues"])

    def test_missing_serial_and_invalid_status_are_flagged(self):
        row = {"event_id":"E2","serial_number":"","site":"BLR",
               "work_center":"TEST","event_time":"2026-12-20T08:00:00Z",
               "status":"UNKNOWN","defect_code":"","quantity":"1"}
        _, exceptions = analyze([row])
        self.assertIn("missing_serial_number", exceptions[0]["issues"])
        self.assertIn("invalid_status", exceptions[0]["issues"])

    def test_negative_quantity_is_flagged(self):
        row = {"event_id":"E3","serial_number":"SN-12345","site":"BLR",
               "work_center":"TEST","event_time":"2026-12-20T08:00:00Z",
               "status":"RECEIVED","defect_code":"","quantity":"-1"}
        _, exceptions = analyze([row])
        self.assertIn("negative_quantity", exceptions[0]["issues"])


if __name__ == "__main__":
    unittest.main()
