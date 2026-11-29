import unittest
import pandas as pd
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
class TestTerrainMacroregionThreeProduct(unittest.TestCase):
 def test_panel_complete_and_regions_match(self):
  p=pd.read_csv(ROOT/'outputs/reports/terrain_macroregion_three_product_15month_panel.csv')
  a=pd.read_csv(ROOT/'outputs/reports/terrain_precipitation_region_site_assignments.csv')
  self.assertEqual(len(p),1140); self.assertEqual(p[['lon','lat']].drop_duplicates().shape[0],76)
  self.assertEqual(p.month.nunique(),15); self.assertTrue(p.groupby(['lon','lat']).size().eq(15).all())
  self.assertTrue(p.macro_region.notna().all()); self.assertEqual(p.groupby(['lon','lat']).macro_region.nunique().max(),1)
  self.assertEqual(set(map(tuple,p[['lon','lat']].drop_duplicates().to_numpy())),set(map(tuple,a[['lon','lat']].to_numpy())))
 def test_pair_summary_and_sampling_sensitivity(self):
  s=pd.read_csv(ROOT/'outputs/reports/terrain_macroregion_three_product_summary.csv')
  self.assertEqual(len(s),9); self.assertEqual(set(s.pair),{'CHIRPS/IMERG','CHIRPS/MERRA-2','IMERG/MERRA-2'})
  self.assertTrue(s.n_sites.isin([16,25,35]).all())
  i=pd.read_csv(ROOT/'outputs/reports/terrain_macroregion_imerg_interpolation_sensitivity.csv')
  self.assertEqual(len(i),9); self.assertEqual(set(i.imerg_sampling),{'nearest_lattice','bilinear_lattice','nearest_chirps_cell'})
 def test_spatial_block_sensitivity_complete(self):
  b=pd.read_csv(ROOT/'outputs/reports/terrain_macroregion_three_product_spatial_block_sensitivity.csv')
  self.assertEqual(len(b),9); self.assertTrue((b.bootstrap_2_5pct<=b.bootstrap_97_5pct).all())
  self.assertTrue((b.n_spatial_blocks>0).all()); self.assertTrue((b.replicates==10000).all())
if __name__=='__main__': unittest.main()
