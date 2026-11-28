"""Tests for supplementary governorate trend robustness diagnostics."""
import unittest
import sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from analyze_governorate_robustness import summarize_series, build_robustness_table

class GovernorateRobustnessTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.metrics = pd.read_csv(ROOT / "outputs/reports/governorate_winter_metrics.csv")

    def test_monotonic_series_estimators_agree(self):
        x = np.arange(24, dtype=float)
        y = 0.2 + 0.01 * x
        result = summarize_series(x, y)
        self.assertAlmostEqual(result["ols_slope_per_decade"], 0.1, places=8)
        self.assertAlmostEqual(result["theil_sen_slope_per_decade"], 0.1, places=8)
        self.assertAlmostEqual(result["kendall_tau_a"], 1.0, places=8)
        self.assertEqual(result["loo_same_direction_fraction"], 1.0)

    def test_constant_series_has_zero_slopes_and_tau(self):
        result = summarize_series(np.arange(24), np.ones(24))
        self.assertAlmostEqual(result["ols_slope_per_decade"], 0.0, places=10)
        self.assertAlmostEqual(result["theil_sen_slope_per_decade"], 0.0, places=10)
        self.assertAlmostEqual(result["kendall_tau_a"], 0.0, places=10)

    def test_complete_28_row_robustness_panel(self):
        table = build_robustness_table(self.metrics)
        self.assertEqual(len(table), 28)
        self.assertEqual(table.adm1_name.nunique(), 14)
        self.assertEqual(table.variable.nunique(), 2)
        numeric = table.select_dtypes(include="number").to_numpy(dtype=float)
        self.assertTrue(np.isfinite(numeric).all())
        self.assertTrue(table.kendall_tau_a.between(-1, 1).all())
        self.assertTrue(table.loo_same_direction_fraction.between(0, 1).all())

    def test_leave_one_out_agreement_is_fraction(self):
        result = summarize_series(np.arange(24), np.arange(24) ** 2)
        self.assertGreaterEqual(result["loo_same_direction_fraction"], 0.0)
        self.assertLessEqual(result["loo_same_direction_fraction"], 1.0)

if __name__ == "__main__":
    unittest.main()
