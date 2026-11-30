from pathlib import Path
import pandas as pd
import unittest
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"outputs/reports"
class PeriodStabilityTests(unittest.TestCase):
 def test_panel_has_three_eight_season_periods(self):
  d=pd.read_csv(OUT/"chirps_imerg_governorate_period_stability.csv")
  self.assertEqual(len(d),14*3)
  self.assertTrue((d.n_seasons==8).all())
 def test_macroregion_period_panel(self):
  d=pd.read_csv(OUT/"chirps_imerg_macroregion_period_stability.csv")
  self.assertEqual(len(d),9)
  self.assertTrue((d.n_seasons==8).all())
 def test_rank_correlations_and_bootstrap_outputs(self):
  r=pd.read_csv(OUT/"chirps_imerg_governorate_period_rank_correlations.csv")
  b=pd.read_csv(OUT/"chirps_imerg_national_period_temporal_bootstrap.csv")
  self.assertEqual(len(r),3); self.assertEqual(len(b),3)
  self.assertTrue(r.spearman_rank_rho.between(-1,1).all())
 def test_report_and_figures(self):
  self.assertTrue((ROOT/"docs/CHIRPS_IMERG_PERIOD_STABILITY.md").is_file())
  self.assertTrue((ROOT/"web/chirps-imerg-period-stability.png").is_file())
  self.assertTrue((ROOT/"web/chirps-imerg-macroregion-period-stability.png").is_file())
