from pathlib import Path
import unittest
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
ASSETS=ROOT/'web/assets/modis_lst_chirps_event_ndvi'
class ModisLstChirpsNdviTests(unittest.TestCase):
 def test_joined_panel_has_expected_balanced_complete_sample(self):
  a=pd.read_csv(ASSETS/'associations.csv')
  self.assertTrue(a.n_governorate_seasons.eq(322).all())
  self.assertTrue(a.governorates.eq(14).all())
  self.assertTrue(a.seasons.eq(23).all())
  s=pd.read_csv(ASSETS/'qa_missing_season_sensitivity.csv')
  self.assertTrue(s[s.sensitivity_case.str.contains('all 24 winters')].seasons.eq(24).all())
 def test_associations_and_bootstrap_have_valid_ranges(self):
  a=pd.read_csv(ASSETS/'associations.csv');b=pd.read_csv(ASSETS/'governorate_bootstrap.csv')
  self.assertEqual(len(a),25)
  self.assertEqual(len(b),7)
  for c in ['within_governorate_and_season_rank_correlation','within_governorate_and_season_precipitation_adjusted_rank_correlation']:
   self.assertTrue(a[c].between(-1,1).all())
  self.assertTrue(b.point_rank_correlation.between(-1,1).all())
  self.assertTrue((b.cluster_bootstrap_ci_low<=b.cluster_bootstrap_ci_high).all())
  self.assertTrue((b.precip_adjusted_cluster_ci_low<=b.precip_adjusted_cluster_ci_high).all())
  self.assertTrue(b.bootstrap_replicates.eq(1000).all())
 def test_key_ndvi_temperature_directions_are_reproduced(self):
  a=pd.read_csv(ASSETS/'associations.csv');q=a[a.outcome.eq('ndvi_winter_mean')].set_index('predictor')
  self.assertLess(q.loc['day_lst_strict_mean_c','within_governorate_and_season_rank_correlation'],0)
  self.assertGreater(q.loc['night_lst_strict_mean_c','within_governorate_and_season_rank_correlation'],0)
  self.assertLess(q.loc['day_night_strict_difference_c','within_governorate_and_season_precipitation_adjusted_rank_correlation'],0)
 def test_qa_and_missing_season_sensitivity_is_present(self):
  d=pd.read_csv(ASSETS/'qa_missing_season_sensitivity.csv')
  self.assertEqual(d.sensitivity_case.nunique(),3)
  self.assertEqual(set(d.seasons),{23,24})
  self.assertTrue(d.ndvi_within_governorate_season_rho.between(-1,1).all())
 def test_publication_assets_and_page_are_referenced(self):
  for f in ['modis-lst-chirps-events-ndvi-associations.png','modis-lst-ndvi-qa-sensitivity.png','MODIS_LST_CHIRPS_EVENT_NDVI_ASSOCIATIONS.md']:
   self.assertTrue((ROOT/'web'/f).is_file())
  page=(ROOT/'web/rainfall-event-vegetation.html').read_text(encoding='utf-8')
  self.assertIn('modis-lst-chirps-events-ndvi-associations.png',page)
  self.assertIn('MODIS_LST_CHIRPS_EVENT_NDVI_ASSOCIATIONS.md',page)
if __name__=='__main__':unittest.main()
