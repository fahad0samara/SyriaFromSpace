import unittest
from pathlib import Path
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'outputs/reports/chirps_v3_rnl_daily_events'
class LandcoverEventNdviTests(unittest.TestCase):
 def test_panel_support_and_fixed_classes(self):
  d=pd.read_csv(OUT/'landcover_stratified_event_ndvi_panel.csv')
  self.assertEqual(len(d),1848);self.assertEqual(d.landcover_class.nunique(),6);self.assertEqual(d.season.nunique(),24)
  self.assertTrue((d.valid_pixel_count>=100).all());self.assertEqual(d.adm1_name.nunique(),14)
 def test_expected_association_directions(self):
  d=pd.read_csv(OUT/'landcover_stratified_event_ndvi_associations.csv');d=d[d.analysis.eq('within_governorate')]
  for cls in ['Tree cover','Shrubland','Grassland','Cropland','Built-up','Bare / sparse vegetation']:
   q=d[d.landcover_class.eq(cls)].set_index('metric')
   self.assertGreater(q.loc['wet_day_frequency_pct_area_weighted_mean','spearman_rho'],0)
   self.assertLess(q.loc['longest_dry_spell_days_area_weighted_mean','spearman_rho'],0)
 def test_bootstrap_outputs(self):
  d=pd.read_csv(OUT/'landcover_stratified_event_ndvi_bootstrap.csv')
  self.assertGreaterEqual(len(d),25);self.assertTrue((d.bootstrap_reps==500).all());self.assertTrue((d.rho_ci_lower<=d.rho_ci_upper).all())
 def test_report_and_visual(self):
  for f in ['docs/CHIRPS_V3_RNL_LANDCOVER_EVENT_NDVI.md','web/chirps-v3-rnl-landcover-event-ndvi-heatmap.png','web/rainfall-event-vegetation.html']:
   self.assertTrue((ROOT/f).is_file(),f)
if __name__=='__main__':unittest.main()
