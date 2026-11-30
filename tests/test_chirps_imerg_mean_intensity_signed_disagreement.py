from pathlib import Path
import pandas as pd, unittest
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/"outputs/reports"
class MeanIntensitySignedDisagreement(unittest.TestCase):
 def test_five_bins_cover_panel(self):
  d=pd.read_csv(OUT/"chirps_imerg_native_mean_intensity_signed_disagreement.csv")
  self.assertEqual(len(d),5); self.assertEqual(int(d.n.sum()),26820)
 def test_bootstrap_bin_scale_completeness(self):
  d=pd.read_csv(OUT/"chirps_imerg_native_mean_intensity_bootstrap_intervals.csv")
  self.assertEqual(len(d),10); self.assertTrue(d.signed_lo.notna().all())
 def test_report_and_figure(self):
  self.assertTrue((ROOT/"docs/CHIRPS_IMERG_MEAN_INTENSITY_SIGNED_DISAGREEMENT.md").is_file())
  self.assertTrue((ROOT/"web/chirps-imerg-intensity-signed-difference.png").is_file())
