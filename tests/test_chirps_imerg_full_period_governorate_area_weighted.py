from pathlib import Path
import unittest
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"outputs/reports"

class FullPeriodGovernorateAreaWeightedTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.monthly=pd.read_csv(OUT/"chirps_imerg_full_period_governorate_monthly_area_weighted.csv")
        cls.seasonal=pd.read_csv(OUT/"chirps_imerg_full_period_governorate_seasonal_area_weighted.csv")
        cls.summary=pd.read_csv(OUT/"chirps_imerg_full_period_governorate_summary.csv")
        cls.sensitivity=pd.read_csv(OUT/"chirps_imerg_full_period_governorate_support_sensitivity.csv")
        cls.macro=pd.read_csv(OUT/"chirps_imerg_full_period_macroregion_seasonal_area_weighted.csv")
        cls.subcells=pd.read_csv(OUT/"chirps_imerg_full_period_native_cell_subcell_counts.csv")

    def test_complete_governorate_month_and_season_panels(self):
        self.assertEqual(self.monthly.governorate.nunique(),14)
        self.assertEqual(len(self.monthly),14*168)
        self.assertEqual(len(self.seasonal),14*24)
        self.assertTrue((self.seasonal.n_months==7).all())

    def test_polygon_overlap_coverage_is_audited(self):
        self.assertEqual(len(self.summary),14)
        self.assertGreaterEqual(self.summary.mean_area_coverage_fraction.min(),0.95)
        self.assertLessEqual(self.summary.mean_area_coverage_fraction.max(),1.0001)
        self.assertTrue(self.summary.minimum_area_coverage_fraction.between(0.95,1.0001).all())

    def test_native_cell_subpixel_allocation_is_documented(self):
        counts=self.subcells.chirps_subcells.value_counts().to_dict()
        self.assertEqual(counts,{4:1788,2:63,1:42,3:36})
        self.assertEqual(len(self.subcells),1929)

    def test_support_sensitivity_improves_coverage_and_preserves_most_ratios(self):
        self.assertEqual(len(self.sensitivity),14)
        self.assertGreaterEqual(self.sensitivity.pixel_overlap_coverage_fraction.min(),0.95)
        self.assertLessEqual(self.sensitivity.strict_cell_support_coverage_fraction.min(),0.76)
        self.assertEqual(int((self.sensitivity.median_ratio_change_pixel_minus_strict.abs()<0.02).sum()),12)
        self.assertLessEqual(self.sensitivity.median_ratio_change_pixel_minus_strict.abs().max(),0.062)

    def test_macroregion_panel_has_three_complete_regions(self):
        self.assertEqual(self.macro.macroregion.nunique(),3)
        self.assertEqual(len(self.macro),3*24)

    def test_report_and_figure_exist(self):
        self.assertTrue((ROOT/"docs/CHIRPS_IMERG_FULL_PERIOD_GOVERNORATE_AREA_WEIGHTED.md").is_file())
        self.assertTrue((ROOT/"web/chirps-imerg-full-period-governorates.png").is_file())
        report=(ROOT/"docs/CHIRPS_IMERG_FULL_PERIOD_GOVERNORATE_AREA_WEIGHTED.md").read_text(encoding="utf-8")
        self.assertIn("Support-coverage and cell-allocation sensitivity",report)
