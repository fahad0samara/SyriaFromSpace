import unittest
from pathlib import Path
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]; R=ROOT/'outputs'/'reports'
class RegionalSpatialBlockTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls): cls.d=pd.read_csv(R/'terrain_precipitation_region_spatial_block_bootstrap.csv')
 def test_complete_region_width_metric_grid(self):
  self.assertEqual(len(self.d),36)
  self.assertEqual(set(self.d.block_width_deg.unique()),{.5,1.,1.5,2.})
  self.assertEqual(set(self.d.metric.unique()),{'median_ratio','ratio_of_medians','median_difference_mm'})
 def test_block_counts_decrease_with_block_width(self):
  for region,g in self.d.groupby('macro_region'):
   x=g[['block_width_deg','n_spatial_blocks']].drop_duplicates().sort_values('block_width_deg')
   self.assertTrue(x.n_spatial_blocks.is_monotonic_decreasing)
 def test_west_and_south_median_ratio_blocks_above_one(self):
  d=self.d[(self.d.metric=='median_ratio')&self.d.block_width_deg.isin([1.,2.])]
  for region in ['Western coastal and upland belt','Southern highlands and Damascus basin']:
   g=d[d.macro_region==region]
   self.assertTrue((g.bootstrap_2_5pct>1).all())
 def test_northeast_block_interval_includes_both_sides_of_one(self):
  d=self.d[(self.d.metric=='median_ratio')&(self.d.macro_region=='Northern and northeastern interior')&self.d.block_width_deg.isin([1.,2.])]
  self.assertTrue((d.bootstrap_2_5pct<1).all())
  self.assertTrue((d.bootstrap_97_5pct>1).all())
if __name__=='__main__': unittest.main()
