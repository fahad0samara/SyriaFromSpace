import unittest
from pathlib import Path
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]; R=ROOT/'outputs'/'reports'
SCENARIOS={'w025_r250','w050_r100','w050_r250','w050_r500','w075_r250'}
class TerrainScaleSensitivityTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.sites=pd.read_csv(R/'terrain_scale_sensitivity_all_sites.csv')
  cls.assoc=pd.read_csv(R/'terrain_scale_sensitivity_associations.csv')
  cls.seasonal=pd.read_csv(R/'terrain_scale_sensitivity_seasonal.csv')
  cls.blocks=pd.read_csv(R/'terrain_scale_sensitivity_spatial_block_bootstrap.csv')
  cls.stability=pd.read_csv(R/'terrain_scale_sensitivity_rank_stability.csv')
 def test_all_five_scenarios_cover_all_76_sites_for_both_dems(self):
  self.assertEqual(len(self.sites),760)
  self.assertEqual(set(self.sites.scenario.unique()),SCENARIOS)
  for (product,scenario),g in self.sites.groupby(['dem_product','scenario']):
   self.assertEqual(len(g),76,(product,scenario))
   self.assertEqual(g[['lon','lat']].drop_duplicates().shape[0],76)
   self.assertGreaterEqual(float(g.coverage_fraction.min()),.99)
   self.assertTrue(g.slope_median_deg.notna().all())
 def test_resolution_scenarios_preserve_high_slope_rank_agreement(self):
  d=self.stability[self.stability.terrain_metric=='slope_median_deg']
  for product in ['copernicus','nasadem']:
   g=d[d.dem_product==product].set_index('scenario')
   self.assertGreater(float(g.loc['w050_r100','spearman_vs_reference']),.98)
   self.assertGreater(float(g.loc['w050_r500','spearman_vs_reference']),.99)
 def test_window_width_changes_the_apparent_ratio_association(self):
  d=self.assoc[(self.assoc.terrain_metric=='slope_median_deg')&(self.assoc.response=='median_seasonal_ratio')]
  for product in ['copernicus','nasadem']:
   g=d[d.dem_product==product].set_index('scenario')
   self.assertLess(abs(float(g.loc['w025_r250','spearman_rho'])),.05)
   self.assertLess(float(g.loc['w075_r250','spearman_rho']),-.15)
 def test_all_slope_ratio_spatial_block_intervals_cross_zero(self):
  d=self.blocks[(self.blocks.terrain_metric=='slope_median_deg')&(self.blocks.response.isin(['median_seasonal_ratio','ratio_of_medians']))]
  self.assertEqual(len(d),20)
  self.assertTrue((d.bootstrap_2_5pct<0).all())
  self.assertTrue((d.bootstrap_97_5pct>0).all())
 def test_seasonal_association_panel_has_24_seasons_per_case(self):
  self.assertEqual(self.seasonal.season_year.nunique(),24)
  self.assertEqual(len(self.seasonal),2*5*24*4)
  self.assertTrue((self.seasonal.n_locations==76).all())
if __name__=='__main__': unittest.main()
