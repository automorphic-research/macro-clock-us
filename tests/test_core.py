import unittest
from pathlib import Path
from macro_clock.core import asof, load_records

DATA = load_records(Path(__file__).parents[1] / "data" / "vintages.csv")


class MacroClockTest(unittest.TestCase):
    def test_releases(self):
        self.assertEqual([r["release_id"] for r in DATA[:3]],
                         ["USDL-26-1549", "USDL-26-1632", "USDL-26-1747"])
        self.assertEqual(asof(DATA, "retail_mom", "2026-12-16T13:30:00Z")["status"], "ABSTAIN")

    def test_custom_csv_guards(self):
        at = "2026-12-04T13:30:00Z"
        row = dict(DATA[2], first_observed_at="2026-12-04T13:30:01Z")
        self.assertEqual(asof([row], "payroll_jobs", at, True)["status"], "ABSTAIN")
        self.assertEqual(asof([row], "payroll_jobs", row["first_observed_at"], True)["status"], "PASS")
        for value in ("", "NaN", "suppressed"):
            self.assertEqual(asof([dict(row, value=value)], "payroll_jobs", at)["status"], "ABSTAIN")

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

    def test_exact_duplicates(self):
        row = DATA[2]
        for changes, expected in [
            (dict(value="3000.0"), "PASS"),
            (dict(value="3000.0000000000000000001"), "CONFLICT"),
            (dict(value="3e3", unit="thousands"), "CONFLICT"),
            (dict(release_id="another"), "CONFLICT"),
            (dict(version="2"), "CONFLICT"),
            (dict(source_url="other"), "CONFLICT"),
            (dict(value="NaN"), "ABSTAIN"),
        ]:
            with self.subTest(changes=changes):
                out = asof([row, dict(row, **changes)], row["series"], row["published_at"])
                self.assertEqual(out["status"], expected)
                if expected == "PASS":
                    self.assertEqual(out["value"], "3000")
