import unittest
import pandas as pd
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class TestTerrainMacroregionEventPeriodStability(unittest.TestCase):
 def test_matched_event_period_panel(self):
  d=pd.read_csv(ROOT/'outputs/reports/terrain_macroregion_three_product_event_period_site.csv')
  self.assertEqual(len(d),228)
  self.assertEqual(set(d.event_period),{'2002-03 wet-season episode','December 2012 event','2018-19 wet-season episode'})
  expected={'Western coastal and upland belt':25,'Northern and northeastern interior':35,'Southern highlands and Damascus basin':16}
  for period in d.event_period.unique():
   self.assertEqual(d[d.event_period==period].groupby('macro_region').size().to_dict(),expected)
  self.assertTrue(d.n_months.isin([1,7]).all())
 def test_summary_and_block_grid(self):
  s=pd.read_csv(ROOT/'outputs/reports/terrain_macroregion_three_product_event_period_summary.csv')
  b=pd.read_csv(ROOT/'outputs/reports/terrain_macroregion_event_period_spatial_block_sensitivity.csv')
  self.assertEqual(len(s),27); self.assertEqual(len(b),27)
  self.assertTrue((b.n_spatial_blocks>0).all()); self.assertTrue((b.replicates==10000).all())
  self.assertTrue((b.bootstrap_2_5pct<=b.bootstrap_97_5pct).all())
 def test_december_is_single_month(self):
  s=pd.read_csv(ROOT/'outputs/reports/terrain_macroregion_three_product_event_period_summary.csv')
  self.assertTrue((s[s.event_period=='December 2012 event'].n_months_in_period==1).all())
  self.assertTrue((s[s.event_period!='December 2012 event'].n_months_in_period==7).all())
if __name__=='__main__': unittest.main()
