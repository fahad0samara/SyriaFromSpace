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

    def test_local_terrain_metrics_cover_all_76_sites(self):
        cop = pd.read_csv(REPORTS / "three_product_sample_copernicus_terrain_metrics.csv")
        nas = pd.read_csv(REPORTS / "three_product_sample_nasadem_terrain_metrics.csv")
        self.assertEqual(len(cop), 76)
        self.assertEqual(len(nas), 76)
        for frame in (cop, nas):
            self.assertTrue(np.isfinite(frame[["slope_horn_3x3_deg", "tri_riley_3x3_m", "local_roughness_sd_3x3_m", "tpi_3x3_m"]].to_numpy()).all())
            self.assertTrue(((frame["slope_horn_3x3_deg"] >= 0) & (frame["slope_horn_3x3_deg"] <= 90)).all())
            self.assertTrue((frame["tri_riley_3x3_m"] >= 0).all())

    def test_terrain_precipitation_panel_is_complete(self):
        panel = pd.read_csv(REPORTS / "chirps_merra2_point_season_terrain_panel.csv")
        self.assertEqual(len(panel), 76 * 24)
        self.assertEqual(panel[["lon", "lat"]].drop_duplicates().shape[0], 76)
        self.assertTrue((panel["n_months"] == 7).all())
        self.assertEqual(panel["season_year"].nunique(), 24)

    def test_spatial_block_terrain_bootstrap_is_complete_and_crosses_zero(self):
        boot = pd.read_csv(REPORTS / "chirps_merra2_terrain_spatial_block_bootstrap.csv")
        self.assertEqual(len(boot), 12)
        self.assertTrue((boot["n_bootstrap"] == 5000).all())
        self.assertTrue((boot["bootstrap_2_5pct"] < 0).all())
        self.assertTrue((boot["bootstrap_97_5pct"] > 0).all())

    def test_terrain_panel_matches_existing_wetseason_totals(self):
        panel = pd.read_csv(REPORTS / "chirps_merra2_point_season_terrain_panel.csv")
        source = pd.read_csv(REPORTS / "chirps_merra2_wet_season_point_totals.csv")
        joined = panel.merge(source, on=["lon", "lat", "season_year"], suffixes=("_new", "_source"), validate="one_to_one")
        self.assertEqual(len(joined), 76 * 24)
        np.testing.assert_allclose(joined["chirps_season_mm"], joined["chirps_total_mm"], rtol=0, atol=0)
        np.testing.assert_allclose(joined["merra2_season_mm"], joined["merra2_total_mm"], rtol=0, atol=0)
        np.testing.assert_allclose(joined["ratio_new"], joined["ratio_source"], rtol=0, atol=0)
        np.testing.assert_allclose(joined["difference_mm_new"], joined["difference_mm_source"], rtol=0, atol=0)

    def test_250m_footprint_terrain_summaries_cover_all_76_cells(self):
        cop = pd.read_csv(REPORTS / "terrain_0p5deg_cell_syria_copernicus.csv")
        nas = pd.read_csv(REPORTS / "terrain_0p5deg_cell_syria_nasadem.csv")
        self.assertEqual(len(cop), 76)
        self.assertEqual(len(nas), 76)
        for frame in (cop, nas):
            self.assertEqual(frame[["lon", "lat"]].drop_duplicates().shape[0], 76)
            self.assertTrue(np.isfinite(frame[["slope_median_deg", "slope_p90_deg", "tri_median_m", "tri_p90_m"]].to_numpy()).all())
            self.assertTrue((frame["target_resolution_m"] == 250).all())
            self.assertTrue((frame["coverage_fraction"] >= 0.995).all())

    def test_footprint_terrain_cross_dem_agreement_is_high(self):
        agreement = pd.read_csv(REPORTS / "terrain_0p5deg_cell_cross_dem_agreement_summary.csv")
        slope = agreement.loc[agreement.terrain_metric == "slope_median_deg"].iloc[0]
        tri = agreement.loc[agreement.terrain_metric == "tri_median_m"].iloc[0]
        self.assertGreater(float(slope.spearman_copdem_nasadem), 0.99)
        self.assertGreater(float(tri.spearman_copdem_nasadem), 0.99)

    def test_footprint_association_and_block_bootstrap_are_complete(self):
        assoc = pd.read_csv(REPORTS / "terrain_0p5deg_cell_precipitation_association_summary.csv")
        boot = pd.read_csv(REPORTS / "terrain_0p5deg_cell_spatial_block_bootstrap.csv")
        relative = pd.read_csv(REPORTS / "terrain_0p5deg_cell_relative_bias_partial_associations.csv")
        relative_boot = pd.read_csv(REPORTS / "terrain_0p5deg_cell_relative_bias_spatial_block_bootstrap.csv")
        self.assertEqual(len(assoc), 2 * 11 * 2)
        self.assertEqual(len(boot), 2 * 2 * 6)
        self.assertEqual(len(relative), 2 * 5 * 5)
        self.assertEqual(len(relative_boot), 2 * 2 * 4 * 2)
        self.assertTrue((boot.n_bootstrap == 5000).all())
        self.assertTrue((relative_boot.n_bootstrap == 5000).all())
        self.assertTrue((relative_boot.lower_95 < 0).all())
        self.assertTrue((relative_boot.upper_95 > 0).all())

    def test_footprint_relative_bias_diagnostic_controls_precipitation_magnitude(self):
        relative = pd.read_csv(REPORTS / "terrain_0p5deg_cell_relative_bias_partial_associations.csv")
        rows = relative[(relative.terrain_metric == "slope_median_deg") & (relative.response == "median_difference_mm")]
        self.assertEqual(len(rows), 2)
        self.assertLess(abs(float(rows.iloc[0].partial_spearman_control_mean_precip)), 0.05)
        self.assertLess(abs(float(rows.iloc[1].partial_spearman_control_mean_precip)), 0.05)


if __name__ == "__main__":
    unittest.main()
