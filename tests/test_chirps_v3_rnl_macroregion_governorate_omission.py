import unittest
import pandas as pd
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class TestMacroregionGovernorateOmission(unittest.TestCase):
 def test_counts_and_robust_signs(self):
  p=ROOT/'outputs/reports/chirps_v3_rnl_daily_events/macroregion_governorate_omission_sensitivity.csv';d=pd.read_csv(p)
  self.assertEqual(len(d),60);self.assertEqual(d.omission_count.sum(),280)
  primary=d[d.configuration=='t1_consecutive']
  north=primary[(primary.macroregion=='North/northeast')&(primary.metric_label=='Top-event share')].iloc[0]
  west=primary[(primary.macroregion=='West/coastal/upland')&(primary.metric_label=='Top-event share')].iloc[0]
  self.assertFalse(north.sign_reversal);self.assertGreater(north.leave_one_out_min,0)
  self.assertFalse(west.sign_reversal);self.assertGreater(west.leave_one_out_min,0)
  evn=primary[(primary.macroregion=='North/northeast')&(primary.metric_label=='Event count')].iloc[0]
  evw=primary[(primary.macroregion=='West/coastal/upland')&(primary.metric_label=='Event count')].iloc[0]
  self.assertLess(evn.leave_one_out_max,0);self.assertLess(evw.leave_one_out_max,0)
 def test_influence_panel(self):
  p=ROOT/'outputs/reports/chirps_v3_rnl_daily_events/macroregion_governorate_omission_influence.csv';d=pd.read_csv(p)
  self.assertEqual(len(d),280);self.assertTrue(d.change_from_full.notna().all())
if __name__=='__main__':unittest.main()
