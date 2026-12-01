from pathlib import Path
import unittest
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "web" / "assets" / "modis_lst_multivariate_patterns"

class TestMultivariateSensitivity(unittest.TestCase):
    def test_sensitivity_models_are_published_and_complete(self):
        p = ASSETS / "sensitivity.csv"
        self.assertTrue(p.exists())
        d = pd.read_csv(p)
        expected = {"all_24_features", "raw_correlations_only", "precip_year_adjusted_only", "raw_and_adjusted_correlations", "LOSO_stability_only", "exclude_bare_sparse_cells"}
        self.assertTrue(expected.issubset(set(d["scenario"])))
        self.assertTrue(d["silhouette"].between(-1, 1).all())
        self.assertTrue(d["ARI_vs_original"].dropna().between(-1, 1).all())
        self.assertEqual(int(d.loc[d.scenario == "all_24_features", "n_cells"].iloc[0]), 6967)

    def test_sensitivity_findings_and_landcover_table(self):
        d = pd.read_csv(ASSETS / "sensitivity.csv").set_index("scenario")
        self.assertGreater(d.loc["LOSO_stability_only", "ARI_vs_original"], 0.98)
        self.assertLess(d.loc["raw_correlations_only", "ARI_vs_original"], 0.05)
        self.assertEqual(int(d.loc["exclude_bare_sparse_cells", "n_cells"]), 3068)
        lc = pd.read_csv(ASSETS / "sensitivity_landcover.csv")
        self.assertIn("exclude_bare_sparse_cells", set(lc.scenario))
        report = ROOT / "web" / "MODIS_LST_MULTIVARIATE_PATTERN_SENSITIVITY.md"
        self.assertTrue(report.exists())
        self.assertIn("validated climatic/ecological zones", report.read_text(encoding="utf-8").lower())

if __name__ == "__main__":
    unittest.main()
