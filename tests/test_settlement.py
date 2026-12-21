"""Review the bounded transition example separately from the tracker CLI."""
from datetime import date
from pathlib import Path
import subprocess
import sys
import unittest

from examples.settlement.walkthrough import standard_path
from tracker import read_records

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "examples" / "settlement"


def may(day):
    return date(2024, 5, day)


class SettlementExampleTests(unittest.TestCase):
    def test_first_pair_uses_two_business_days_and_skips_holiday(self):
        self.assertEqual(standard_path(may(23)), (may(24), may(28)))
        self.assertEqual(standard_path(may(24)), (may(28), may(29)))

    def test_first_day_of_shorter_cycle_and_next_trade(self):
        self.assertEqual(standard_path(may(28)), (may(29),))
        self.assertEqual(standard_path(may(29)), (may(30),))

    def test_rejects_holiday_weekend_and_unmodeled_dates(self):
        for day in (may(22), may(25), may(26), may(27), may(30), date(2026, 5, 28)):
            with self.subTest(day=day), self.assertRaises(ValueError):
                standard_path(day)

    def test_example_csv_distinguishes_adoption_and_internal_review(self):
        row, = read_records(EXAMPLE / "settlement.csv")
        self.assertEqual(str(row["event_date"]), "2023-02-15")
        self.assertEqual(row["next_review_date"], "")
        self.assertIn("May 28, 2024", row["summary"])

    def test_walkthrough_exposes_constant_output(self):
        result = subprocess.run(
            [sys.executable, str(EXAMPLE / "walkthrough.py")],
            check=True, capture_output=True, text=True,
        )
        self.assertIn("2/2 middle rows and only 2/4 overall", result.stdout)


if __name__ == "__main__":
    unittest.main()
