import unittest
from pathlib import Path
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'outputs/reports/chirps_v3_rnl_daily_events'
class TestMODISLSTMultivariatePatterns(unittest.TestCase):
 def test_cluster_selection_and_cell_coverage(self):
  s=pd.read_csv(OUT/'modis_lst_pattern_cluster_selection.csv')
  self.assertEqual(set(s.k),{2,3,4,5,6})
  self.assertEqual(int(s.sort_values('silhouette_mean',ascending=False).iloc[0].k),2)
  d=pd.read_csv(OUT/'modis_lst_multivariate_pattern_clusters.csv')
  self.assertEqual(len(d),6967); self.assertEqual(d.pattern_cluster.nunique(),2)
  self.assertEqual(set(d.pattern_cluster),{1,2})
 def test_profiles_and_spatial_components(self):
  p=pd.read_csv(OUT/'modis_lst_pattern_cluster_profiles.csv')
  self.assertEqual(p.cells.sum(),6967)
  c=pd.read_csv(OUT/'modis_lst_pattern_cluster_spatial_components.csv').set_index('pattern_cluster')
  self.assertEqual(int(c.loc[1,'largest_component_cells']),4659)
  self.assertGreater(int(c.loc[2,'rook_components']),int(c.loc[1,'rook_components']))
 def test_report_and_visuals_exist(self):
  for f in ['MODIS_LST_MULTIVARIATE_PATTERN_CLUSTERS.md','modis-lst-multivariate-pattern-clusters.png','modis-lst-multivariate-pattern-cluster-profiles.png']:
   self.assertTrue((ROOT/'web'/f).exists(),f)
if __name__=='__main__': unittest.main()
