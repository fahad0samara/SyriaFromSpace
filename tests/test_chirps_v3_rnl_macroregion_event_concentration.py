import unittest
import pandas as pd
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class TestMacroregionEventConcentration(unittest.TestCase):
 def test_panel_dimensions(self):
  d=pd.read_csv(ROOT/'outputs/reports/chirps_v3_rnl_daily_events/macroregion_event_concentration_trajectories.csv');s=pd.read_csv(ROOT/'outputs/reports/chirps_v3_rnl_daily_events/macroregion_event_concentration_trajectories_summary.csv')
  self.assertEqual(len(d),144);self.assertEqual(len(s),6);self.assertEqual(d.year.nunique(),24)
 def test_north_west_concentration_trends(self):
  d=pd.read_csv(ROOT/'outputs/reports/chirps_v3_rnl_daily_events/macroregion_event_concentration_trajectories_summary.csv')
  for r in ['North/northeast','West/coastal/upland']:
   self.assertGreater(d[(d.macroregion==r)&(d.metric=='top_share')].sen_slope_per_decade.iloc[0],0)
   self.assertLess(d[(d.macroregion==r)&(d.metric=='events')].sen_slope_per_decade.iloc[0],0)
if __name__=='__main__':unittest.main()
