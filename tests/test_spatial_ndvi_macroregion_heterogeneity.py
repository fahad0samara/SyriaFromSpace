from pathlib import Path
import unittest
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'web/assets/chirps_v3_rnl_daily_events'
class MacroregionHeterogeneityTests(unittest.TestCase):
 def test_macroregion_table_has_all_three_regions_and_four_metrics(self):
  d=pd.read_csv(OUT/'spatial_ndvi_macroregion_heterogeneity.csv')
  self.assertEqual(len(d),12)
  self.assertEqual(set(d.macroregion),{'North/northeast','West/coastal/upland','South/Damascus'})
  self.assertTrue(d.equal_governorate_median.between(-1,1).all())
  self.assertTrue((d.governorates.between(3,5)).all())
 def test_small_governorate_sensitivity_excludes_under_30_cells(self):
  d=pd.read_csv(OUT/'spatial_ndvi_macroregion_heterogeneity_min30cells.csv')
  self.assertEqual(len(d),12)
  self.assertEqual(set(d.minimum_cells_per_governorate),{30})
  self.assertEqual(set(d.governorates),{3,4,5})
 def test_governorate_map_and_report_are_referenced(self):
  self.assertTrue((ROOT/'web/chirps-v3-rnl-spatial-ndvi-governorate-heterogeneity.png').is_file())
  self.assertTrue((ROOT/'web/CHIRPS_V3_RNL_SPATIAL_NDVI_MACROREGIONS.md').is_file())
  page=(ROOT/'web/rainfall-event-vegetation.html').read_text(encoding='utf-8')
  self.assertIn('chirps-v3-rnl-spatial-ndvi-governorate-heterogeneity.png',page)
  self.assertIn('CHIRPS_V3_RNL_SPATIAL_NDVI_MACROREGIONS.md',page)
if __name__=='__main__': unittest.main()
