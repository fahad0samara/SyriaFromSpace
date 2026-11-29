import unittest
import pandas as pd
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class TestRegionalLeaveOneMonthOut(unittest.TestCase):
 def test_all_two_season_episodes_have_seven_omissions(self):
  d=pd.read_csv(ROOT/'outputs/reports/terrain_macroregion_event_period_leave_one_month_out.csv')
  self.assertEqual(len(d),126)
  self.assertTrue((d.n_months_retained==6).all())
  self.assertEqual(d.groupby(['event_period','macro_region','pair']).size().nunique(),1)
  self.assertEqual(d.groupby(['event_period','macro_region','pair']).size().iloc[0],7)
 def test_stability_summary_complete(self):
  d=pd.read_csv(ROOT/'outputs/reports/terrain_macroregion_event_period_leave_one_month_out_summary.csv')
  self.assertEqual(len(d),18)
  self.assertTrue((d.leave_one_month_out_min<=d.leave_one_month_out_max).all())
  self.assertTrue((d.n_omissions==7).all())
 def test_southern_2018_chirps_imerg_reversal_is_robust(self):
  d=pd.read_csv(ROOT/'outputs/reports/terrain_macroregion_event_period_leave_one_month_out_summary.csv')
  r=d[(d.event_period=='2018-19 wet-season episode')&(d.macro_region=='Southern highlands and Damascus basin')&(d.pair=='CHIRPS/IMERG')].iloc[0]
  self.assertGreater(r.leave_one_month_out_min,1)
  self.assertTrue(r.direction_stable_all_omissions)
 def test_2018_northern_chirps_merra2_direction_is_month_sensitive(self):
  d=pd.read_csv(ROOT/'outputs/reports/terrain_macroregion_event_period_leave_one_month_out_summary.csv')
  r=d[(d.event_period=='2018-19 wet-season episode')&(d.macro_region=='Northern and northeastern interior')&(d.pair=='CHIRPS/MERRA-2')].iloc[0]
  self.assertLess(r.leave_one_month_out_min,1); self.assertGreater(r.leave_one_month_out_max,1)
if __name__=='__main__': unittest.main()
