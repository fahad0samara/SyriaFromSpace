import sys
import unittest
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import acquire_chirps_v3_rnl_daily_syria as acquisition


class ChirpsV3RnlDailyAcquisitionTests(unittest.TestCase):
    def test_24_wet_seasons_have_expected_daily_count(self):
        dates = acquisition.expected_wet_season_dates(2001, 2024)
        self.assertEqual(len(dates), 5094)
        self.assertEqual(dates[0], date(2001, 10, 1))
        self.assertEqual(dates[-1], date(2025, 4, 30))

    def test_leap_year_season_has_213_days_when_february_is_leap(self):
        dates = acquisition.expected_wet_season_dates(2003, 2003)
        self.assertEqual(len(dates), 213)
        self.assertIn(date(2004, 2, 29), dates)

    def test_calendar_audit_detects_missing_and_duplicate_dates(self):
        expected = [date(2001, 10, 1), date(2001, 10, 2), date(2001, 10, 3)]
        available = [date(2001, 10, 1), date(2001, 10, 3), date(2001, 10, 3)]
        audit = acquisition.audit_date_coverage(expected, available)
        self.assertEqual(audit["missing_dates"], [date(2001, 10, 2)])
        self.assertEqual(audit["duplicate_dates"], [date(2001, 10, 3)])

    def test_calendar_audit_accepts_complete_unique_dates(self):
        expected = [date(2001, 10, 1), date(2001, 10, 2)]
        audit = acquisition.audit_date_coverage(expected, expected.copy())
        self.assertEqual(audit["missing_dates"], [])
        self.assertEqual(audit["duplicate_dates"], [])
        self.assertEqual(audit["available_expected_count"], 2)


if __name__ == "__main__":
    unittest.main()
