import unittest
from pathlib import Path
import pandas as pd
ROOT=Path(__file__).resolve().parents[1];R=ROOT/'outputs/reports/chirps_v3_rnl_daily_events'
class EventNdviTests(unittest.TestCase):
 def test_panel_is_balanced_and_complete(self):
  d=pd.read_csv(R/'governorate_rainfall_event_ndvi_panel.csv');self.assertEqual(len(d),336);self.assertEqual(d.governorate.nunique(),14);self.assertEqual(d.season.nunique(),24);self.assertEqual(d.ndvi_winter_mean.notna().sum(),336);self.assertEqual((d.season_data_status=='COMPLETE').sum(),322)
 def test_association_robustness_signs(self):
  d=pd.read_csv(R/'rainfall_event_ndvi_associations.csv');q=d[d.comparison.eq('within_governorate')].set_index('metric')
  self.assertGreater(q.loc['wet_day_frequency_pct_area_weighted_mean','spearman_rho'],0);self.assertLess(q.loc['longest_dry_spell_days_area_weighted_mean','spearman_rho'],0)
  c=d[d.comparison.eq('within_governorate_complete_MODIS_only')].set_index('metric');self.assertGreater(c.loc['wet_day_frequency_pct_area_weighted_mean','spearman_rho'],0);self.assertLess(c.loc['longest_dry_spell_days_area_weighted_mean','spearman_rho'],0)
 def test_bootstrap_and_governorates(self):
  b=pd.read_csv(R/'rainfall_event_ndvi_governorate_bootstrap.csv');self.assertEqual(len(b),5);self.assertTrue((b.bootstrap_reps==1000).all());g=pd.read_csv(R/'governorate_specific_event_ndvi_correlations.csv');self.assertEqual(g.governorate.nunique(),14);self.assertEqual(len(g),70)
 def test_visual_and_report_assets(self):
  for p in ['web/rainfall-event-vegetation.html','web/chirps-v3-rnl-event-ndvi-association.png','web/syria-governorate-wetday-ndvi-correlation-map.png','docs/CHIRPS_V3_RNL_EVENT_NDVI_ASSOCIATION.md'] :self.assertTrue((ROOT/p).is_file(),p)
if __name__=='__main__':unittest.main()
