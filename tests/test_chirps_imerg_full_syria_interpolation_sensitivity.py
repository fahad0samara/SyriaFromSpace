import unittest
import pandas as pd
from pathlib import Path
R=Path(__file__).resolve().parents[1]/"outputs/reports"
class TestInterpolationSensitivity(unittest.TestCase):
 def test_complete_panel_and_exact_legacy_nearest(self):
  d=pd.read_csv(R/"chirps_imerg_full_syria_interpolation_sensitivity_panel.csv")
  self.assertEqual(len(d),111420)
  self.assertEqual(d.month.nunique(),15)
  self.assertTrue(d[["imerg_mm","imerg_nearest_native_mm","imerg_bilinear_mm"]].notna().all().all())
  self.assertTrue((d.imerg_mm==d.imerg_nearest_native_mm).all())
 def test_bilinear_median_cell_ratio_stability(self):
  d=pd.read_csv(R/"chirps_imerg_full_syria_interpolation_sensitivity_summary.csv")
  n=d[d.method=="imerg_mm"].set_index(["macro_region","event_period"])
  b=d[d.method=="imerg_bilinear_mm"].set_index(["macro_region","event_period"])
  self.assertEqual(len(n),9)
  self.assertEqual(len(b),9)
  self.assertLessEqual((n.median_cell_month_ratio-b.median_cell_month_ratio).abs().max(),.005)
  self.assertLessEqual((n.ratio_of_area_weighted_mean-b.ratio_of_area_weighted_mean).abs().max(),.001)
 def test_west_december_mean_median_reversal_persists(self):
  d=pd.read_csv(R/"chirps_imerg_full_syria_interpolation_sensitivity_summary.csv")
  for method in ["imerg_mm","imerg_bilinear_mm"]:
   z=d[(d.method==method)&(d.macro_region=="Western coastal and upland belt")&(d.event_period=="December 2012 event")].iloc[0]
   self.assertLess(z.median_cell_month_ratio,.5)
   self.assertGreater(z.ratio_of_area_weighted_mean,1.)
if __name__=="__main__": unittest.main()
