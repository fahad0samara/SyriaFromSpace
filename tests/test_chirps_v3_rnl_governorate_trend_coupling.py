import sys,unittest
from pathlib import Path
import pandas as pd
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from analyze_chirps_v3_rnl_governorate_trend_coupling import analyze
class Tests(unittest.TestCase):
 def test_panel_and_pairs(self):
  p=Path(__file__).resolve().parents[1]/"outputs/reports/chirps_v3_rnl_daily_events/governorate_temporal_event_trends.csv";d,c=analyze(pd.read_csv(p));self.assertEqual(len(d),14);self.assertEqual(len(c),10);self.assertFalse(d.isna().any().any())
 def test_reject_incomplete(self):
  p=Path(__file__).resolve().parents[1]/"outputs/reports/chirps_v3_rnl_daily_events/governorate_temporal_event_trends.csv";x=pd.read_csv(p);x=x[x.geography!="Aleppo"];
  with self.assertRaises(ValueError):analyze(x)
if __name__=="__main__":unittest.main()
