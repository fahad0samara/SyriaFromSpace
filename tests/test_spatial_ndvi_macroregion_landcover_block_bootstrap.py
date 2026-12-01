from pathlib import Path
import unittest
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'web/assets/chirps_v3_rnl_daily_events/spatial_ndvi_macroregion_landcover_block_bootstrap.csv'
class MacroregionLandcoverBlockBootstrapTests(unittest.TestCase):
 def test_complete_bootstrap_design(self):
  d=pd.read_csv(DATA)
  self.assertEqual(len(d),252)
  self.assertEqual(set(d.block_width_degrees),{0.25,0.5,1.0})
  self.assertEqual(d.macroregion.nunique(),3)
  self.assertEqual(d.class_code.nunique(),7)
  self.assertEqual(d.metric.nunique(),2)
  self.assertEqual(d.association.nunique(),2)
  self.assertTrue(d.bootstrap_replicates.isin([0,1000]).all())
  self.assertTrue(d.cells.gt(0).all())
  self.assertTrue(d.spatial_blocks.gt(0).all())
 def test_estimates_and_intervals_are_valid(self):
  d=pd.read_csv(DATA)
  for c in ['median_cellwise_rho','median_block_rho']:
   self.assertTrue(d[c].between(-1,1).all())
  q=d.dropna(subset=['bootstrap_ci_2_5','bootstrap_ci_97_5'])
  self.assertTrue((q.bootstrap_ci_2_5<=q.bootstrap_ci_97_5).all())
  self.assertTrue(q.bootstrap_ci_2_5.between(-1,1).all())
  self.assertTrue(q.bootstrap_ci_97_5.between(-1,1).all())
 def test_southern_all_pixel_intervals_include_zero_at_all_widths(self):
  d=pd.read_csv(DATA);q=d[(d.class_code==0)&(d.macroregion=='South/Damascus')]
  self.assertEqual(len(q),12)
  self.assertTrue(((q.bootstrap_ci_2_5<0)&(q.bootstrap_ci_97_5>0)).all())
 def test_report_figure_and_page_are_referenced(self):
  self.assertTrue((ROOT/'web/chirps-v3-rnl-spatial-ndvi-macroregion-landcover-block-bootstrap.png').is_file())
  self.assertTrue((ROOT/'web/CHIRPS_V3_RNL_SPATIAL_NDVI_MACROREGION_LANDCOVER_BLOCK_BOOTSTRAP.md').is_file())
  page=(ROOT/'web/rainfall-event-vegetation.html').read_text(encoding='utf-8')
  self.assertIn('chirps-v3-rnl-spatial-ndvi-macroregion-landcover-block-bootstrap.png',page)
  self.assertIn('CHIRPS_V3_RNL_SPATIAL_NDVI_MACROREGION_LANDCOVER_BLOCK_BOOTSTRAP.md',page)
if __name__=='__main__': unittest.main()
