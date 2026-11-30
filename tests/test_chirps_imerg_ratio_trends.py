from pathlib import Path
import pandas as pd, unittest
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/"outputs/reports"
class RatioTrendTests(unittest.TestCase):
 def test_governorate_trend_panel_complete(self):
  d=pd.read_csv(OUT/"chirps_imerg_governorate_ratio_trends.csv")
  self.assertEqual(len(d),14); self.assertTrue((d.n_seasons==24).all())
 def test_macroregion_slope_panel_complete(self):
  d=pd.read_csv(OUT/"chirps_imerg_macroregion_ratio_trends.csv")
  self.assertEqual(len(d),3); self.assertTrue(d.sen_slope_per_decade.notna().all())
  self.assertNotIn("kendall_tau",d.columns)
 def test_public_report_and_visuals(self):
  self.assertTrue((ROOT/"docs/CHIRPS_IMERG_RATIO_TRENDS.md").is_file())
  self.assertTrue((ROOT/"web/chirps-imerg-governorate-ratio-trends.png").is_file())
  self.assertTrue((ROOT/"web/chirps-imerg-macroregion-ratio-timeseries.png").is_file())
