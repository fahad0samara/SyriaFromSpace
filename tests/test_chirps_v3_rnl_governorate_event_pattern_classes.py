import unittest
import pandas as pd
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class PatternClasses(unittest.TestCase):
 def test_panel_and_rule(self):
  d=pd.read_csv(ROOT/'outputs/reports/chirps_v3_rnl_daily_events/governorate_event_pattern_classes.csv')
  self.assertEqual(len(d),14);self.assertEqual(d.governorate.nunique(),14);self.assertTrue(d.pattern_class.notna().all());self.assertTrue(d.class_rule.str.contains('3 of 4').all())
  for _,r in d.iterrows():
   if r.count_negative_definitions>=3 and r.share_positive_definitions>=3 and r.dry_positive_definitions>=3: expected='Consistent concentration + dry-spell lengthening'
   elif r.count_negative_definitions>=3 and r.share_positive_definitions>=3: expected='Consistent concentration (dry-spell mixed)'
   elif r.count_negative_definitions>=3: expected='Event-count decline only'
   elif r.count_positive_definitions>=3: expected='Opposing event-count pattern'
   else: expected='Mixed / definition-sensitive'
   self.assertEqual(r.pattern_class,expected)
 def test_figure_and_report(self):
  self.assertTrue((ROOT/'web/chirps-v3-rnl-governorate-event-pattern-classes.png').exists());self.assertTrue((ROOT/'docs/CHIRPS_V3_RNL_GOVERNORATE_EVENT_PATTERN_CLASSES.md').exists())
if __name__=='__main__': unittest.main()
