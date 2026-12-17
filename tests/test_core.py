import unittest
from pathlib import Path
from macro_clock.core import asof, load_records

DATA = load_records(Path(__file__).parents[1] / "data" / "vintages.csv")


class MacroClockTest(unittest.TestCase):
    def test_publication_boundaries(self):
        self.assertEqual(asof(DATA, "payroll_jobs", "2026-11-06T13:29:59Z")["value"], "29000")
        self.assertEqual(asof(DATA, "payroll_jobs", "2026-11-06T13:30:00Z")["value"], "60000")
        self.assertEqual(asof(DATA, "retail_mom", "2026-12-16T13:29:59Z", reference_period="2026-10")["value"], "0.2")
        self.assertEqual(asof(DATA, "retail_mom", "2026-12-16T13:30:00Z", reference_period="2026-10")["value"], "0.3")
        self.assertEqual(asof(DATA, "retail_mom", "2026-12-16T13:30:00Z", reference_period="2026-11")["value"], "0.0")

    def test_receipt_is_fail_closed(self):
        self.assertEqual(asof(DATA, "payroll_jobs", "2026-12-04T13:30:00Z", True)["status"], "ABSTAIN")

    def test_conflict(self):
        conflict = DATA + [dict(DATA[2], value="999")]
        self.assertEqual(asof(conflict, "payroll_jobs", "2026-12-04T13:30:00Z")["status"], "CONFLICT")

    def test_timezone_required(self):
        with self.assertRaises(ValueError):
            asof(DATA, "payroll_jobs", "2026-12-04T13:30:00")
