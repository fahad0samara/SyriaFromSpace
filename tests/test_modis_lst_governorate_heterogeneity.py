from pathlib import Path
import unittest
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
ASSET=ROOT/'web/assets/modis_lst_governorate_heterogeneity'
class ModisLstGovernorateHeterogeneityTests(unittest.TestCase):
 def test_complete_governorate_winter_panel(self):
  d=pd.read_csv(ROOT/'outputs/reports/modis_lst_chirps_event_ndvi_joined.csv')
  q=d[(d.season_data_status_lst=='COMPLETE')&(d.season_data_status=='COMPLETE')&(d.configuration=='t1_consecutive')&(d.threshold_mm_day==1.0)]
  self.assertEqual(len(q),322);self.assertEqual(q.adm1_name.nunique(),14);self.assertEqual(q.winter_season.nunique(),23)
 def test_all_governorates_have_six_primary_relationships(self):
  d=pd.read_csv(ASSET/'governorate_associations.csv')
  q=d[~d.relationship.str.contains('NDVI') | ~d.relationship.str.contains('months')]
  self.assertEqual(q.governorate.nunique(),14)
  for _,g in q.groupby('relationship'):
   self.assertEqual(len(g),14);self.assertTrue(g.n_seasons.eq(23).all())
  self.assertEqual(q.relationship.nunique(),6)
 def test_temperature_vegetation_direction_is_geographically_consistent(self):
  d=pd.read_csv(ASSET/'governorate_associations.csv')
  q=d[d.relationship.eq('Day?night LST difference ? NDVI')]
  self.assertEqual(len(q),14);self.assertTrue((q.partial_rank_precip_and_year<0).all())
  n=d[d.relationship.eq('Nighttime LST ? NDVI')]
  self.assertGreaterEqual((n.partial_rank_precip_and_year>0).sum(),13)
 def test_loso_sensitivity_and_macroregions(self):
  d=pd.read_csv(ASSET/'governorate_associations.csv');q=d[~d.relationship.str.contains('months')]
  self.assertTrue(q.raw_loso_same_sign_pct.between(0,100).all())
  self.assertTrue(q.adjusted_loso_same_sign_pct.between(0,100).all())
  m=pd.read_csv(ASSET/'macroregion_summary.csv')
  self.assertEqual(m.macroregion.nunique(),3)
  self.assertTrue(m.governorates.isin([4,5]).all())
 def test_maps_report_and_page_are_published(self):
  for f in ['modis-lst-governorate-ndvi-heterogeneity.png','modis-lst-governorate-association-dotplot.png','MODIS_LST_GOVERNORATE_HETEROGENEITY.md']:
   self.assertTrue((ROOT/'web'/f).is_file())
  page=(ROOT/'web/rainfall-event-vegetation.html').read_text(encoding='utf-8')
  self.assertIn('MODIS_LST_GOVERNORATE_HETEROGENEITY.md',page)
  workflow=(ROOT/'.github/workflows/pages.yml').read_text(encoding='utf-8')
  self.assertIn('modis-lst-governorate-ndvi-heterogeneity.png site/',workflow)
if __name__=='__main__':unittest.main()
