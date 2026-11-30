from pathlib import Path
import unittest,pandas as pd,json
from datetime import datetime,timedelta
ROOT=Path(__file__).resolve().parents[1]
class NativeIMERGGridTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  o=ROOT/'outputs/reports'
  cls.panel=pd.read_csv(o/'chirps_imerg_native_0p1deg_matched_panel.csv')
  cls.monthly=pd.read_csv(o/'chirps_imerg_native_0p1deg_monthly_metrics.csv')
  cls.meta=pd.read_csv(o/'chirps_imerg_native_0p1deg_source_metadata.csv')
  cls.check=pd.read_csv(o/'chirps_imerg_native_0p1deg_scale_consistency.csv')
  cls.summary=json.loads((o/'chirps_imerg_native_0p1deg_summary.json').read_text())
  cls.consistency=json.loads((o/'chirps_imerg_native_0p1deg_scale_consistency.json').read_text())
 def test_complete_selected_month_panel(self):
  self.assertEqual(len(self.panel),26820)
  self.assertEqual(self.panel.month.nunique(),15)
  self.assertEqual(self.panel.groupby('month').size().unique().tolist(),[1788])
  self.assertEqual(self.panel[['lon','lat']].drop_duplicates().shape[0],1788)
 def test_chirps_support_and_valid_values(self):
  self.assertTrue((self.panel.chirps_coverage_fraction>=.999).all())
  self.assertTrue((self.panel.chirps_native_0p1_mm>=0).all())
  self.assertTrue((self.panel.imerg_native_0p1_mm>=0).all())
 def test_monthly_statistics_bounded(self):
  self.assertEqual(len(self.monthly),15)
  self.assertTrue(self.monthly.pearson_r.between(-1,1).all())
  self.assertTrue(self.monthly.spearman_rho.between(-1,1).all())
 def test_time_bounds_align_with_calendar_months(self):
  base=datetime(1980,1,6)
  for r in self.meta.itertuples():
   start=base+timedelta(seconds=int(r.time_start_seconds)); end=base+timedelta(seconds=int(r.time_end_seconds))
   y,m=map(int,r.month.split('-'))
   self.assertEqual(start,datetime(y,m,1))
   self.assertEqual(end,datetime(y+1,1,1) if m==12 else datetime(y,m+1,1))
 def test_four_cell_scale_alignment(self):
  self.assertEqual(len(self.check),26820)
  self.assertTrue((self.check.subcells==4).all())
  self.assertLess(self.consistency['chirps_aggregation_max_absdiff_mm'],.03)
  self.assertLess(self.consistency['imerg_native_max_absdiff_mm'],.0001)
 def test_report_visual_and_site(self):
  self.assertTrue((ROOT/'docs/CHIRPS_IMERG_NATIVE_GRID.md').exists())
  self.assertTrue((ROOT/'web/chirps-imerg-native-grid.png').exists())
  self.assertIn('CHIRPS-IMERG comparison on the native IMERG grid',(ROOT/'web/spatial-clusters.html').read_text())
if __name__=='__main__': unittest.main()
