from pathlib import Path
import unittest
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'outputs/reports/chirps_v3_rnl_daily_events'
class SpatialNDVIClusterTests(unittest.TestCase):
 def test_global_moran_results_are_complete_and_bounded(self):
  d=pd.read_csv(OUT/'spatial_ndvi_rook_moran.csv')
  self.assertEqual(len(d),4)
  self.assertEqual(set(d.metric),{'wetday','dryspell'})
  self.assertTrue(d.moran_i.between(-1,1).all())
  self.assertTrue(d.permutation_p_two_sided.between(0,1).all())
  self.assertTrue((d.rook_edges==14454).all())
 def test_component_audit_covers_four_classes_per_metric(self):
  d=pd.read_csv(OUT/'spatial_ndvi_rook_components.csv')
  self.assertEqual(len(d),8)
  self.assertTrue((d.cells>0).all())
  self.assertTrue(d.largest_component_permutation_p.between(0,1).all())
  self.assertTrue((d.components>0).all())
 def test_published_assets_and_page_references(self):
  self.assertTrue((ROOT/'web/chirps-v3-rnl-spatial-ndvi-clusters.png').is_file())
  self.assertTrue((ROOT/'web/CHIRPS_V3_RNL_SPATIAL_NDVI_CLUSTERS.md').is_file())
  page=(ROOT/'web/rainfall-event-vegetation.html').read_text(encoding='utf-8')
  self.assertIn('chirps-v3-rnl-spatial-ndvi-clusters.png',page)
  self.assertIn('CHIRPS_V3_RNL_SPATIAL_NDVI_CLUSTERS.md',page)
if __name__=='__main__':unittest.main()
