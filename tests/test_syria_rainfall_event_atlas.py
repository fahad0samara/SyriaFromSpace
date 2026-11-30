import unittest
from pathlib import Path
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
class RainfallEventAtlasTests(unittest.TestCase):
 def test_atlas_artifacts_exist(self):
  for p in ['web/rainfall-event-atlas.html','web/Syria_Rainfall_Event_Regime_Atlas_2001-2025.pdf','web/syria-rainfall-event-atlas-map.png','src/build_syria_rainfall_event_atlas.py']:
   self.assertTrue((ROOT/p).is_file(),p)
 def test_class_summary_is_complete(self):
  d=pd.read_csv(ROOT/'outputs/reports/chirps_v3_rnl_daily_events/governorate_event_pattern_classes.csv')
  self.assertEqual(len(d),14);self.assertEqual(d.governorate.nunique(),14)
  self.assertEqual(int((d.pattern_class=='Consistent concentration + dry-spell lengthening').sum()),6)
  self.assertEqual(int((d.pattern_class=='Consistent concentration (dry-spell mixed)').sum()),4)
 def test_pdf_is_nonempty(self):
  p=ROOT/'web/Syria_Rainfall_Event_Regime_Atlas_2001-2025.pdf'
  self.assertGreater(p.stat().st_size,50000)
if __name__=='__main__':unittest.main()
