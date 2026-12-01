from pathlib import Path
import unittest
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'web/assets/chirps_v3_rnl_daily_events/spatial_ndvi_macroregion_landcover_fixed_effects.csv'
class MacroregionLandcoverTests(unittest.TestCase):
 def test_primary_panel_covers_all_regions_and_metrics(self):
  d=pd.read_csv(DATA)
  self.assertEqual(len(d),95)
  self.assertEqual(set(d.macroregion),{'North/northeast','West/coastal/upland','South/Damascus'})
  self.assertEqual(d.metric.nunique(),5)
  self.assertEqual(set(d.seasons),{24})
  self.assertTrue(d.unique_cells.ge(50).all())
  self.assertTrue(d.cell_season_pairs.ge(1000).all())
 def test_rank_associations_are_bounded_and_exposure_is_explicit(self):
  d=pd.read_csv(DATA)
  for c in ['two_way_FE_rank_rho','two_way_FE_rank_rho_controlling_season_precip']:
   self.assertTrue(d[c].between(-1,1).all())
  self.assertTrue(d.rainfall_exposure.str.contains('cell-wide').all())
 def test_map_report_and_page_references(self):
  self.assertTrue((ROOT/'web/chirps-v3-rnl-spatial-ndvi-macroregion-landcover.png').is_file())
  self.assertTrue((ROOT/'web/CHIRPS_V3_RNL_SPATIAL_NDVI_MACROREGION_LANDCOVER.md').is_file())
  page=(ROOT/'web/rainfall-event-vegetation.html').read_text(encoding='utf-8')
  self.assertIn('chirps-v3-rnl-spatial-ndvi-macroregion-landcover.png',page)
  self.assertIn('CHIRPS_V3_RNL_SPATIAL_NDVI_MACROREGION_LANDCOVER.md',page)
if __name__=='__main__': unittest.main()
