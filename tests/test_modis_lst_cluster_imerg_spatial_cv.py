from pathlib import Path
import json
import unittest
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
ASSET = ROOT / "web" / "assets" / "modis_lst_multivariate_patterns"

class IMERGClusterSpatialCVTests(unittest.TestCase):
    def test_native_cell_panel_and_23_season_predictors(self):
        d = pd.read_csv(ASSET / "imerg_native_cell_predictors_and_labels.csv")
        self.assertEqual(len(d), 1758)
        self.assertEqual(d[["native_i", "native_j"]].drop_duplicates().shape[0], 1758)
        self.assertTrue(d.imerg_n_seasons.eq(23).all())
        self.assertLessEqual(d.nearest_native_distance_deg_max.max(), 0.0355)
        self.assertTrue(d.imerg_mean_wet_season_mm.notna().all())
        self.assertTrue(d.imerg_wet_season_cv_pct.notna().all())

    def test_summary_covers_both_partitions_scales_and_models(self):
        d = pd.read_csv(ASSET / "imerg_cluster_spatial_cv_summary.csv")
        self.assertEqual(len(d), 12)
        self.assertEqual(set(d.partition), {"raw_cluster", "stability_cluster"})
        self.assertEqual(set(d.block_width_deg), {0.5, 1.0})
        self.assertEqual(set(d.comparison), {"plus_imerg_mean", "plus_imerg_cv", "plus_imerg_mean_and_cv"})
        n = d.groupby("partition").n_native_cells.unique().to_dict()
        self.assertEqual(n, {"raw_cluster": [1491], "stability_cluster": [1405]})
        self.assertTrue(d.bootstrap_replicates.eq(500).all())
        purity = pd.read_csv(ASSET / "imerg_cluster_spatial_cv_purity_sensitivity.csv")
        self.assertEqual(len(purity), 12)
        self.assertEqual(purity.groupby("partition").n_native_cells.first().to_dict(), {"raw_cluster": 1179, "stability_cluster": 992})
        stability_cv = purity[(purity.partition == "stability_cluster") & (purity.comparison == "plus_imerg_cv")]
        self.assertTrue((stability_cv.bootstrap_delta_auc_q025 < 0).all() and (stability_cv.bootstrap_delta_auc_q975 > 0).all())

    def test_oof_predictions_keep_spatial_blocks_intact(self):
        p = pd.read_csv(ASSET / "imerg_cluster_spatial_cv_oof_predictions.csv")
        f = pd.read_csv(ASSET / "imerg_cluster_spatial_cv_fold_metrics.csv")
        b = pd.read_csv(ASSET / "imerg_cluster_spatial_cv_block_bootstrap.csv")
        self.assertEqual(len(p), (1491 + 1405) * 2)
        self.assertEqual(len(f), 2 * 2 * 5 * 4)
        self.assertEqual(len(b), 2 * 2 * 3 * 500)
        counts = p.groupby(["partition", "block_width_deg"]).row_index.nunique()
        self.assertEqual(counts.to_dict(), {("raw_cluster", 0.5): 1491, ("raw_cluster", 1.0): 1491, ("stability_cluster", 0.5): 1405, ("stability_cluster", 1.0): 1405})
        self.assertTrue(p.groupby(["partition", "block_width_deg", "spatial_block"]).fold.nunique().eq(1).all())

    def test_manifest_report_figure_page_and_workflow(self):
        m = json.loads((ASSET / "imerg_cluster_spatial_cv_manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(m["season_count"], 23)
        self.assertFalse(m["bootstrap"]["models_refit"])
        self.assertTrue(any("monthly gauge analysis" in x for x in m["limitations"]))
        self.assertTrue((ROOT / "web" / "MODIS_LST_CLUSTER_IMERG_SPATIAL_CV.md").exists())
        self.assertTrue((ROOT / "web" / "imerg-cluster-spatial-cv.png").exists())
        self.assertTrue((ROOT / "web" / "imerg-cluster-purity-sensitivity.png").exists())
        report = (ROOT / "web" / "MODIS_LST_CLUSTER_IMERG_SPATIAL_CV.md").read_text(encoding="utf-8")
        self.assertIn("does not persist under unanimous label aggregation", report)
        page = (ROOT / "web" / "rainfall-event-vegetation.html").read_text(encoding="utf-8")
        self.assertIn("MODIS_LST_CLUSTER_IMERG_SPATIAL_CV.md", page)
        workflow = (ROOT / ".github" / "workflows" / "pages.yml").read_text(encoding="utf-8")
        self.assertIn("imerg-cluster-spatial-cv.png", workflow)
        self.assertIn("imerg_cluster_spatial_cv_manifest.json", workflow)
        self.assertIn("imerg_cluster_spatial_cv_purity_sensitivity.csv", workflow)

if __name__ == "__main__":
    unittest.main()
