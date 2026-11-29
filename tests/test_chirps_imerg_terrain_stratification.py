import unittest
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "outputs" / "reports"

class ChirpsImergTerrainStratificationTests(unittest.TestCase):
    def test_dem_overlap_is_explicitly_subset_not_national(self):
        panel = pd.read_csv(REPORTS / "chirps_imerg_spatial_comparison_15months_full_syria.csv")
        terrain = pd.read_csv(REPORTS / "chirps_terrain_all_grid_cells.csv")
        cells = panel[["lon", "lat"]].drop_duplicates()
        matched = cells.merge(terrain[["lon", "lat"]].drop_duplicates(), on=["lon", "lat"])
        self.assertEqual(len(cells), 7428)
        self.assertEqual(len(matched), 712)
        self.assertLess(len(matched) / len(cells), 0.10)

    def test_matched_panel_has_15_months_and_complete_cell_metrics(self):
        panel = pd.read_csv(REPORTS / "chirps_imerg_terrain_cell_metrics.csv")
        self.assertEqual(len(panel), 712)
        self.assertTrue((panel.n_months == 15).all())
        self.assertTrue(panel[["elevation_m", "slope_deg", "chirps_max_mm", "imerg_max_mm"]].notna().all().all())

    def test_partial_rank_slope_association_is_weaker_than_bivariate(self):
        bivariate = pd.read_csv(REPORTS / "chirps_imerg_terrain_rank_associations.csv")
        partial = pd.read_csv(REPORTS / "chirps_imerg_terrain_partial_rank_associations.csv")
        b = bivariate.query("metric == 'max_difference_mm' and terrain_variable == 'slope_deg'").spearman_rho.iloc[0]
        p = partial.query("metric == 'max_difference_mm'").partial_spearman_rho.iloc[0]
        self.assertGreater(abs(b), 0.35)
        self.assertLess(abs(p), abs(b))
        self.assertLess(abs(p), 0.20)

    def test_publication_assets_and_report_exist(self):
        self.assertTrue((ROOT / "web" / "chirps-imerg-terrain-stratification.png").is_file())
        self.assertTrue((ROOT / "docs" / "CHIRPS_IMERG_TERRAIN_STRATIFIED_COMPARISON.md").is_file())
        page = (ROOT / "web" / "spatial-clusters.html").read_text(encoding="utf-8")
        self.assertIn("chirps-imerg-terrain-stratification.png", page)
        workflow = (ROOT / ".github" / "workflows" / "pages.yml").read_text(encoding="utf-8")
        self.assertIn("cp web/chirps-imerg-terrain-stratification.png site/", workflow)

if __name__ == "__main__":
    unittest.main()
