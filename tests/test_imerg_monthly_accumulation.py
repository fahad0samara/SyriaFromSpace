"""Tests for IMERG monthly precipitation unit conversion."""
import math
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from imerg_utils import month_hours, monthly_accumulation


class ImergMonthlyAccumulationTests(unittest.TestCase):
    def test_month_hours_respects_calendar_length(self):
        self.assertEqual(month_hours(2012, 12), 744)
        self.assertEqual(month_hours(2004, 2), 696)
        self.assertEqual(month_hours(2003, 2), 672)

    def test_one_mm_per_hour_converts_to_exact_monthly_depth(self):
        self.assertEqual(monthly_accumulation(1.0, 2012, 12), 744.0)
        self.assertEqual(monthly_accumulation(0.5, 2012, 12), 372.0)

    def test_invalid_or_negative_rates_return_nan(self):
        self.assertTrue(math.isnan(monthly_accumulation(float("nan"), 2012, 12)))
        self.assertTrue(math.isnan(monthly_accumulation(-9999.9, 2012, 12)))


if __name__ == "__main__":
    unittest.main()
