from pathlib import Path
import json
import unittest
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"outputs/reports"

def expected_wet_season_months():
    months=[]
    for year in range(2001,2025):
        months.extend([f"{year:04d}-{m:02d}" for m in (10,11,12)])
        months.extend([f"{year+1:04d}-{m:02d}" for m in (1,2,3,4)])
    return months

class FullPeriodIMERGTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest=json.loads((OUT/"imerg_v07b_download_manifest_full_period.json").read_text(encoding="utf-8"))
        cls.summary=json.loads((OUT/"chirps_imerg_full_period_native_0p1deg_summary.json").read_text(encoding="utf-8"))
        cls.monthly=pd.read_csv(OUT/"chirps_imerg_full_period_native_0p1deg_monthly_metrics.csv")
        cls.seasons=pd.read_csv(OUT/"chirps_imerg_full_period_native_0p1deg_wet_season_metrics.csv")

    def test_manifest_covers_exact_chirps_wet_months(self):
        expected=expected_wet_season_months()
        self.assertEqual(len(expected),168)
        self.assertTrue(self.manifest["complete"])
        self.assertEqual(self.manifest["requested_period"]["expected_months"],168)
        self.assertEqual(self.manifest["requested_period"]["months"],expected)
        self.assertEqual(len(self.manifest["files"]),168)
        self.assertEqual(self.manifest["failures"],[])
        self.assertTrue(all(len(x["sha256"])==64 for x in self.manifest["files"]))

    def test_monthly_metrics_cover_all_168_months(self):
        expected=expected_wet_season_months()
        self.assertEqual(self.monthly.month.tolist(),expected)
        self.assertTrue((self.monthly.n_cells>0).all())
        self.assertTrue(self.monthly.pearson_r.between(-1,1).all())
        self.assertTrue(self.monthly.spearman_rho.between(-1,1).all())

    def test_wet_season_metrics_cover_24_complete_seasons(self):
        expected=[f"{year}-{str(year+1)[-2:]}" for year in range(2001,2025)]
        self.assertEqual(self.seasons.season.tolist(),expected)
        self.assertTrue((self.seasons.n_cells>0).all())

    def test_summary_is_consistent_with_monthly_and_seasonal_outputs(self):
        self.assertEqual(self.summary["expected_months"],168)
        self.assertEqual(self.summary["months_with_data"],168)
        self.assertEqual(self.summary["complete_wet_seasons"],24)
        self.assertTrue(self.summary["season_months_only"])
        self.assertEqual(self.summary["matched_cell_months"],int(self.monthly.n_cells.sum()))

    def test_report_and_figure_exist(self):
        self.assertTrue((ROOT/"docs/CHIRPS_IMERG_FULL_PERIOD_NATIVE_GRID.md").is_file())
        self.assertTrue((ROOT/"web/chirps-imerg-full-period-native-grid.png").is_file())
        report=(ROOT/"docs/CHIRPS_IMERG_FULL_PERIOD_NATIVE_GRID.md").read_text(encoding="utf-8")
        self.assertIn("168 months available across 24 October-April wet seasons",report)
        self.assertIn("not ground truth",report)

    def test_selection_bias_audit_preserves_original_selected_subset(self):
        summary=pd.read_csv(OUT/"chirps_imerg_full_period_selection_bias_summary.csv")
        monthly=summary[summary.comparison_scale=="monthly"].set_index("selection_group")
        seasons=summary[summary.comparison_scale=="wet_season"].set_index("selection_group")
        self.assertEqual(int(monthly.loc["previously_selected_15_months","n_periods"]),15)
        self.assertEqual(int(monthly.loc["remaining_153_months","n_periods"]),153)
        self.assertEqual(int(seasons.loc["previously_selected_2_seasons","n_periods"]),2)
        self.assertEqual(int(seasons.loc["remaining_22_seasons","n_periods"]),22)
        self.assertTrue((ROOT/"docs/CHIRPS_IMERG_FULL_PERIOD_SELECTION_BIAS.md").is_file())
        self.assertTrue((ROOT/"web/chirps-imerg-full-period-selection-bias.png").is_file())
        parent=(ROOT/"docs/CHIRPS_IMERG_FULL_PERIOD_NATIVE_GRID.md").read_text(encoding="utf-8")
        self.assertIn("Selection sensitivity: previously selected months",parent)
