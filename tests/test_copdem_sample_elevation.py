import unittest
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "outputs" / "reports"


class CopernicusSampleElevationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.elevation = pd.read_csv(REPORTS / "three_product_sample_copdem_glo30_elevation.csv")
        cls.coverage = pd.read_csv(REPORTS / "three_product_sample_copdem_glo30_coverage_summary.csv")
        cls.overlap = pd.read_csv(REPORTS / "three_product_sample_copdem_local_overlap_check.csv")
        cls.quartiles = pd.read_csv(REPORTS / "chirps_merra2_elevation_quartile_summary.csv")
        cls.association = pd.read_csv(REPORTS / "chirps_merra2_elevation_association_summary.csv")
        cls.nasadem = pd.read_csv(REPORTS / "three_product_sample_nasadem_elevation.csv")
        cls.nasadem_summary = pd.read_csv(REPORTS / "copdem_nasadem_elevation_crosscheck_summary.csv")

    def test_all_76_sample_locations_have_one_elevation(self):
        self.assertEqual(len(self.elevation), 76)
        self.assertEqual(self.elevation[["lon", "lat"]].drop_duplicates().shape[0], 76)
        values = self.elevation["copdem_glo30_dsm_elevation_m"].to_numpy()
        self.assertTrue(np.isfinite(values).all())
        self.assertEqual(int(self.coverage.loc[0, "covered_locations"]), 76)
        self.assertAlmostEqual(float(self.coverage.loc[0, "coverage_pct"]), 100.0)

    def test_dem_tile_and_native_sampling_provenance(self):
        self.assertEqual(self.elevation["tile_id"].nunique(), 26)
        self.assertTrue((self.elevation["native_resolution_m"] == 30).all())
        self.assertTrue(self.elevation["sampling"].str.contains("no interpolation").all())

    def test_cloud_reads_match_all_local_overlap_points(self):
        self.assertEqual(len(self.overlap), 6)
        self.assertAlmostEqual(float(self.overlap["absolute_difference_m"].max()), 0.0, places=6)

    def test_four_equal_count_elevation_groups(self):
        self.assertEqual(len(self.quartiles), 4)
        self.assertTrue((self.quartiles["n_locations"] == 19).all())

    def test_nasadem_crosscheck_has_complete_and_consistent_sample(self):
        self.assertEqual(len(self.nasadem), 76)
        self.assertEqual(self.nasadem[["lon", "lat"]].drop_duplicates().shape[0], 76)
        self.assertEqual(self.nasadem["tile_id"].nunique(), 26)
        row = self.nasadem_summary.iloc[0]
        self.assertEqual(int(row["n_locations"]), 76)
        self.assertEqual(int(row["elevation_quartile_exact_agreement_count"]), 76)
        self.assertGreater(float(row["spearman_copdem_nasadem_elevation"]), 0.999)

    def test_association_summary_uses_location_level_panel(self):
        row = self.association.iloc[0]
        self.assertEqual(int(row["n_locations"]), 76)
        self.assertEqual(int(row["n_seasons"]), 24)
        self.assertEqual(int(row["n_point_seasons"]), 1824)
        self.assertLess(abs(float(row["spearman_elevation_vs_location_median_ratio"])), 0.1)


if __name__ == "__main__":
    unittest.main()
