"""Regression tests for the committed governorate seasonal metrics."""
import pathlib
import unittest

import numpy as np
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
REPORTS = ROOT / "outputs" / "reports"


class GovernorateMetricsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.metrics = pd.read_csv(REPORTS / "governorate_winter_metrics.csv")
        cls.trends = pd.read_csv(REPORTS / "governorate_trends.csv")

    def test_expected_panel_shape(self):
        self.assertEqual(len(self.metrics), 24 * 14)
        self.assertEqual(self.metrics["season"].nunique(), 24)
        self.assertEqual(self.metrics["adm1_pcode"].nunique(), 14)

    def test_complete_governorate_season_panel(self):
        counts = self.metrics.groupby("season")["adm1_pcode"].nunique()
        self.assertTrue((counts == 14).all())

    def test_metrics_are_in_physical_ranges(self):
        self.assertTrue(self.metrics["ndvi_mean"].between(-0.2, 1.0).all())
        self.assertTrue(self.metrics["chirps_area_weighted_mean_mm"].ge(0).all())
        self.assertTrue(self.metrics["modis_valid_pixel_share_pct"].between(0, 100).all())
        self.assertTrue(self.metrics["chirps_valid_cell_share_pct"].between(0, 100).all())

    def test_no_governorate_has_boundary_induced_low_modis_share(self):
        minimum_by_governorate = self.metrics.groupby("adm1_name")["modis_valid_pixel_share_pct"].min()
        self.assertTrue((minimum_by_governorate > 90).all())

    def test_all_governorates_have_24_season_trend_rows(self):
        self.assertEqual(len(self.trends), 14)
        self.assertTrue((self.trends["seasons"] == 24).all())
        self.assertTrue(np.isfinite(self.trends["ndvi_trend_per_decade"]).all())
        self.assertTrue(np.isfinite(self.trends["pearson_r_ndvi_chirps"]).all())


if __name__ == "__main__":
    unittest.main()
