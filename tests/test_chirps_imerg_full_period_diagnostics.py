from pathlib import Path
import unittest
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"outputs/reports"

class FullPeriodIMERGDiagnosticsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.point=pd.read_csv(OUT/"chirps_imerg_full_period_random_error_partial_rank.csv")
        cls.intervals=pd.read_csv(OUT/"chirps_imerg_full_period_random_error_spatial_bootstrap.csv")
        cls.phase=pd.read_csv(OUT/"chirps_imerg_full_period_random_error_phase_sensitivity.csv")
        cls.loo=pd.read_csv(OUT/"chirps_imerg_full_period_random_error_leave_one_season_out.csv")
        cls.loo_summary=pd.read_csv(OUT/"chirps_imerg_full_period_random_error_leave_one_season_out_summary.csv")

    def test_full_period_support_and_point_estimate_grid(self):
        self.assertEqual(len(self.point),9)
        self.assertTrue((self.point.n_months==168).all())
        self.assertTrue((self.point.n_cells_per_month==1788).all())
        self.assertTrue((self.point.n_cell_months==300384).all())
        self.assertTrue(self.point.partial_month_adjusted_rank_rho.between(-1,1).all())

    def test_intensity_definition_changes_absolute_disagreement_association(self):
        p=self.point[self.point.disagreement_metric=="absolute difference"].set_index("intensity_control")
        self.assertLess(abs(p.loc["IMERG intensity","partial_month_adjusted_rank_rho"]),0.03)
        self.assertGreater(p.loc["CHIRPS intensity","partial_month_adjusted_rank_rho"],0.15)
        self.assertLess(abs(p.loc["symmetric mean intensity","partial_month_adjusted_rank_rho"]),0.05)

    def test_spatial_block_bootstrap_has_complete_grid(self):
        self.assertEqual(len(self.intervals),12)
        self.assertTrue((self.intervals.n_bootstrap==200).all())
        imerg=self.intervals[(self.intervals.intensity_control=="IMERG intensity")&(self.intervals.disagreement_metric=="absolute difference")]
        self.assertTrue((imerg.resampling_95_low<0).all() and (imerg.resampling_95_high>0).all())
        chirps=self.intervals[(self.intervals.intensity_control=="CHIRPS intensity")&(self.intervals.disagreement_metric=="absolute difference")]
        self.assertTrue((chirps.resampling_95_low>0).all())

    def test_phase_and_leave_one_season_out_panels_are_complete(self):
        self.assertEqual(len(self.phase),18)
        self.assertEqual(set(self.phase.n_months),{48,72})
        self.assertEqual(len(self.loo),216)
        self.assertEqual(len(self.loo_summary),9)

    def test_report_and_figure_exist(self):
        self.assertTrue((ROOT/"docs/CHIRPS_IMERG_FULL_PERIOD_RANDOM_ERROR_DIAGNOSTICS.md").is_file())
        self.assertTrue((ROOT/"web/chirps-imerg-full-period-random-error.png").is_file())
