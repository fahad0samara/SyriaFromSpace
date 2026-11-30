from pathlib import Path
import unittest
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

class NativeDiagnosticOutputTests(unittest.TestCase):
    def test_outputs_are_complete(self):
        report = ROOT / "docs/CHIRPS_IMERG_NATIVE_DIAGNOSTICS.md"
        figure = ROOT / "web/chirps-imerg-native-diagnostics.png"
        assoc = pd.read_csv(ROOT / "outputs/reports/chirps_imerg_native_diagnostic_associations.csv")
        monthly = pd.read_csv(ROOT / "outputs/reports/chirps_imerg_native_diagnostic_monthly_correlations.csv")
        bootstrap = pd.read_csv(ROOT / "outputs/reports/chirps_imerg_native_diagnostic_spatial_block_bootstrap.csv")
        self.assertTrue(report.exists() and figure.exists() and figure.stat().st_size > 10_000)
        self.assertEqual(len(assoc), 9)
        self.assertEqual(len(monthly), 15 * 3 * 3)
        self.assertEqual(set(bootstrap.block_width_deg), {0.5, 1.0})
        self.assertEqual(int(bootstrap.n_bootstrap.min()), 250)
        random_error = assoc[(assoc.diagnostic == "imerg_random_error_mm_hr") & (assoc.metric == "absolute_difference_mm")].iloc[0]
        self.assertGreater(random_error.within_month_demeaned_spearman, 0.3)

if __name__ == "__main__":
    unittest.main()
