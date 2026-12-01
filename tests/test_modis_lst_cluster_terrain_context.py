from pathlib import Path
import unittest
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
ASSET=ROOT/'web/assets/modis_lst_multivariate_patterns'
class TestModisLSTClusterTerrainContext(unittest.TestCase):
 def test_overlap_is_explicitly_limited_and_unique(self):
  d=pd.read_csv(ASSET/'terrain_cluster_matched_cells.csv')
  self.assertEqual(len(d),674)
  self.assertEqual(d.cell_id.nunique(),674)
  self.assertEqual(set(d.raw_cluster.unique()),{1,2})
  self.assertEqual(set(d.stability_cluster.unique()),{1,2})
  self.assertTrue(d.elevation_m.notna().all())
  self.assertTrue(d.slope_deg.notna().all())
 def test_profiles_cover_both_partitions(self):
  d=pd.read_csv(ASSET/'terrain_cluster_profiles.csv')
  self.assertEqual(len(d),4)
  self.assertEqual(d.groupby('model').cells.sum().to_dict(),{'raw_cluster':674,'stability_cluster':674})
  self.assertTrue(d[['elevation_median_m','slope_median_deg']].ge(0).all().all())
 def test_descriptive_associations_and_publication_assets(self):
  d=pd.read_csv(ASSET/'terrain_cluster_associations.csv')
  self.assertEqual(len(d),8)
  self.assertTrue(d.n_cells.eq(674).all())
  self.assertTrue(d.spearman_rho_with_cluster_number.between(-1,1).all())
  self.assertTrue((ROOT/'web/MODIS_LST_CLUSTER_TERRAIN_CONTEXT.md').exists())
  self.assertTrue((ROOT/'web/modis-lst-cluster-terrain-context.png').exists())
if __name__=='__main__': unittest.main()
