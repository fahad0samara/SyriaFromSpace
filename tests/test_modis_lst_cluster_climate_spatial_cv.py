from pathlib import Path
import json
import unittest
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
ASSET = ROOT / "web" / "assets" / "modis_lst_multivariate_patterns"

class ClimateSpatialCVTests(unittest.TestCase):
    def test_climate_predictors_cover_all_cells_and_23_seasons(self):
        d = pd.read_csv(ASSET / "cluster_climate_predictors.csv")
        self.assertEqual(len(d), 6967)
        self.assertEqual(d.cell_id.nunique(), 6967)
        self.assertTrue(d.precip_seasons.eq(23).all())
        self.assertTrue(d.lst_seasons.eq(23).all())
        fields = ["mean_wetseason_precip_mm", "precip_interannual_cv_pct", "mean_day_lst_c", "mean_night_lst_c", "mean_day_night_difference_c"]
        self.assertTrue(d[fields].notna().all().all())

    def test_summary_has_all_partition_width_model_combinations(self):
        d = pd.read_csv(ASSET / "cluster_climate_spatial_cv_summary.csv")
        self.assertEqual(len(d), 12)
        self.assertEqual(set(d.partition), {"raw_cluster", "stability_cluster"})
        self.assertEqual(set(d.block_width_deg), {0.5, 1.0})
        self.assertEqual(set(d.comparison), {"plus_precipitation", "plus_thermal", "plus_precipitation_and_thermal"})
        self.assertTrue(d.n_cells.eq(6967).all())
        self.assertTrue(d.bootstrap_replicates.eq(500).all())

    def test_oof_and_bootstrap_outputs_are_complete(self):
        p = pd.read_csv(ASSET / "cluster_climate_spatial_cv_oof_predictions.csv")
        f = pd.read_csv(ASSET / "cluster_climate_spatial_cv_fold_metrics.csv")
        b = pd.read_csv(ASSET / "cluster_climate_spatial_cv_block_bootstrap.csv")
        self.assertEqual(len(p), 6967 * 2 * 2)
        self.assertEqual(len(f), 2 * 2 * 5 * 4)
        self.assertEqual(len(b), 2 * 2 * 3 * 500)
        self.assertTrue(p.groupby(["partition", "block_width_deg"]).row_index.nunique().eq(6967).all())
        self.assertTrue(p.groupby(["partition", "block_width_deg", "spatial_block"]).fold.nunique().eq(1).all())

    def test_manifest_report_figure_and_page_links_exist(self):
        m = json.loads((ASSET / "cluster_climate_spatial_cv_manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(len(m["complete_lst_seasons"]), 23)
        self.assertFalse(m["bootstrap"]["models_refit"])
        self.assertTrue(any("potentially circular" in x for x in m["limitations"]))
        self.assertTrue((ROOT / "web" / "MODIS_LST_CLUSTER_CLIMATE_SPATIAL_CV.md").exists())
        self.assertTrue((ROOT / "web" / "modis-lst-cluster-climate-spatial-cv.png").exists())
        page = (ROOT / "web" / "rainfall-event-vegetation.html").read_text(encoding="utf-8")
        self.assertIn("MODIS_LST_CLUSTER_CLIMATE_SPATIAL_CV.md", page)
        workflow = (ROOT / ".github" / "workflows" / "pages.yml").read_text(encoding="utf-8")
        self.assertIn("modis-lst-cluster-climate-spatial-cv.png", workflow)

if __name__ == "__main__":
    unittest.main()
