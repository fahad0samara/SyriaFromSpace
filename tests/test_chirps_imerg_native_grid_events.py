from pathlib import Path
import unittest,pandas as pd
ROOT=Path(__file__).resolve().parents[1]
class NativeGridEventTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  o=ROOT/'outputs/reports'
  cls.monthly=pd.read_csv(o/'chirps_imerg_native_event_monthly_concordance.csv')
  cls.cells=pd.read_csv(o/'chirps_imerg_native_event_episode_cells.csv')
  cls.summary=pd.read_csv(o/'chirps_imerg_native_event_episode_summary.csv')
  cls.scale=pd.read_csv(o/'chirps_imerg_native_event_scale_comparison.csv')
  cls.boot=pd.read_csv(o/'chirps_imerg_native_event_spatial_block_bootstrap.csv')
 def test_monthly_panel_complete_and_bounded(self):
  self.assertEqual(len(self.monthly),60)
  self.assertEqual(self.monthly.groupby('threshold_mm').size().to_dict(),{50:15,100:15,150:15,200:15})
  self.assertTrue(self.monthly.jaccard.dropna().between(0,1).all())
 def test_episode_cell_panel_complete(self):
  self.assertEqual(len(self.cells),14304)
  self.assertEqual(self.cells.groupby(['threshold_mm','episode']).size().unique().tolist(),[1788])
 def test_episode_summaries_and_scale_comparison(self):
  self.assertEqual(len(self.summary),8); self.assertEqual(len(self.scale),8)
  self.assertTrue(self.summary.event_cell_jaccard.between(0,1).all())
  row=self.summary[(self.summary.threshold_mm==100)&(self.summary.episode=='2018-19')].iloc[0]
  self.assertAlmostEqual(row.event_cell_jaccard,.342,places=3)
  self.assertAlmostEqual(row.peak_month_match_among_shared,.391,places=3)
 def test_spatial_block_bootstrap(self):
  self.assertEqual(len(self.boot),32)
  self.assertTrue((self.boot.ci95_low<=self.boot.ci95_high).all())
  self.assertTrue(self.boot[['ci95_low','ci95_high']].apply(lambda c:c.between(0,1).all()).all())
 def test_report_visual_and_site(self):
  self.assertTrue((ROOT/'docs/CHIRPS_IMERG_NATIVE_EVENT_CONCORDANCE.md').exists())
  self.assertTrue((ROOT/'web/chirps-imerg-native-event-concordance.png').exists())
  self.assertIn('Native-grid CHIRPS-IMERG event concordance',(ROOT/'web/spatial-clusters.html').read_text())
if __name__=='__main__': unittest.main()
