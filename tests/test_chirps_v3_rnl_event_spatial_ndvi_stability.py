import unittest
from pathlib import Path
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
class StabilityAuditTests(unittest.TestCase):
 def test_bootstrap_results_and_summary(self):
  out=ROOT/'outputs/reports/chirps_v3_rnl_daily_events'
  d=pd.read_csv(out/'spatial_ndvi_cellwise_block_bootstrap.csv')
  s=pd.read_csv(out/'spatial_ndvi_cellwise_block_bootstrap_summary.csv')
  self.assertEqual(d.metric.nunique(),4);self.assertEqual(d[d.audit.eq('spatial_block_bootstrap')].groupby(['metric','scale']).size().min(),500)
  self.assertEqual(len(s),4);self.assertTrue(s.filter(like='sign_share').ge(1).all().all())
 def test_report_and_script(self):
  self.assertTrue((ROOT/'docs/CHIRPS_V3_RNL_SPATIAL_NDVI_BLOCK_BOOTSTRAP.md').exists())
  self.assertTrue((ROOT/'src/analyze_chirps_v3_rnl_event_spatial_ndvi_stability.py').exists())
if __name__=='__main__':unittest.main()
