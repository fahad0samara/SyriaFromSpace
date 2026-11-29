import unittest
from pathlib import Path
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]; R=ROOT/'outputs'/'reports'
class TerrainPrecipitationMacroregionTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.assign=pd.read_csv(R/'terrain_precipitation_region_site_assignments.csv')
  cls.sites=pd.read_csv(R/'terrain_precipitation_region_site_summary.csv')
  cls.summary=pd.read_csv(R/'terrain_precipitation_region_summary.csv')
  cls.seasonal=pd.read_csv(R/'terrain_precipitation_region_seasonal.csv')
  cls.assoc=pd.read_csv(R/'terrain_precipitation_region_associations.csv')
  cls.counts=pd.read_csv(R/'terrain_precipitation_region_admin1_counts.csv')
 def test_all_76_sites_assigned_exactly_once(self):
  self.assertEqual(len(self.assign),76)
  self.assertEqual(self.assign[['lon','lat']].drop_duplicates().shape[0],76)
  self.assertTrue(self.assign.adm1_name.notna().all())
  self.assertTrue(self.assign.macro_region.notna().all())
 def test_macroregion_sizes_match_the_analysis_definition(self):
  got=self.assign.groupby('macro_region').size().to_dict()
  self.assertEqual(got,{'Northern and northeastern interior':35,'Southern highlands and Damascus basin':16,'Western coastal and upland belt':25})
 def test_every_site_has_24_wet_seasons(self):
  self.assertEqual(len(self.sites),76)
  self.assertTrue((self.sites.n_seasons==24).all())
  self.assertEqual(len(self.seasonal),72)
  self.assertTrue((self.seasonal.n_locations==self.seasonal.macro_region.map({'Northern and northeastern interior':35,'Southern highlands and Damascus basin':16,'Western coastal and upland belt':25})).all())
 def test_regional_ratio_order_is_reproduced(self):
  d=self.summary[self.summary.metric=='median_ratio'].set_index('macro_region')
  self.assertAlmostEqual(d.loc['Western coastal and upland belt','median_across_locations'],1.307196,places=5)
  self.assertAlmostEqual(d.loc['Northern and northeastern interior','median_across_locations'],1.089781,places=5)
  self.assertAlmostEqual(d.loc['Southern highlands and Damascus basin','median_across_locations'],1.490134,places=5)
 def test_seasonal_ratio_reverses_in_west_and_north_in_2024_25(self):
  d=self.seasonal[self.seasonal.season_year==2024].set_index('macro_region')
  self.assertLess(d.loc['Western coastal and upland belt','median_ratio'],1)
  self.assertLess(d.loc['Northern and northeastern interior','median_ratio'],1)
  self.assertGreater(d.loc['Southern highlands and Damascus basin','median_ratio'],1)
 def test_within_region_associations_use_site_level_samples(self):
  d=self.assoc[(self.assoc.terrain_metric=='median_slope_deg')&(self.assoc.response=='median_ratio')]
  self.assertEqual(sorted(d.n_locations.tolist()),[16,25,35])
 def test_every_admin1_polygon_group_is_represented(self):
  self.assertEqual(self.counts.adm1_name.nunique(),12)
  self.assertEqual(self.counts.n_sample_locations.sum(),76)
if __name__=='__main__': unittest.main()
