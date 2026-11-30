from pathlib import Path
import unittest
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
class EventConcordanceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        out=ROOT/'outputs/reports'
        cls.monthly=pd.read_csv(out/'chirps_imerg_event_month_spatial_concordance.csv')
        cls.cells=pd.read_csv(out/'chirps_imerg_event_episode_cell_metrics.csv')
        cls.summary=pd.read_csv(out/'chirps_imerg_event_episode_summary.csv')
        cls.boot=pd.read_csv(out/'chirps_imerg_event_concordance_spatial_block_bootstrap.csv')
    def test_complete_month_threshold_panel(self):
        self.assertEqual(len(self.monthly),60)
        self.assertEqual(self.monthly.groupby('threshold_mm').size().to_dict(),{50:15,100:15,150:15,200:15})
        self.assertTrue(self.monthly.jaccard.dropna().between(0,1).all())
    def test_episode_cell_panel_complete(self):
        self.assertEqual(len(self.cells),59424)
        self.assertEqual(self.cells.groupby(['threshold_mm','episode']).size().nunique(),1)
        self.assertTrue(self.cells.event_presence_match.notna().all())
    def test_episode_summary_counts_and_rates(self):
        self.assertEqual(len(self.summary),8)
        self.assertTrue((self.summary.shared_event_cells<=self.summary.chirps_event_cells).all())
        self.assertTrue((self.summary.shared_event_cells<=self.summary.imerg_event_cells).all())
        for col in ['event_cell_jaccard','event_presence_agreement','event_month_jaccard','peak_month_match_among_shared','onset_month_match_among_shared']:
            self.assertTrue(self.summary[col].dropna().between(0,1).all(),col)
    def test_block_bootstrap_is_complete_and_bounded(self):
        self.assertEqual(len(self.boot),32)
        self.assertTrue((self.boot.ci95_low<=self.boot.ci95_high).all())
        self.assertTrue(self.boot[['ci95_low','ci95_high']].apply(lambda x:x.between(0,1).all()).all())
        self.assertTrue((self.boot.replicates==1000).all())
    def test_report_and_visual_exist(self):
        self.assertTrue((ROOT/'docs/CHIRPS_IMERG_EVENT_CONCORDANCE.md').exists())
        self.assertTrue((ROOT/'web/chirps-imerg-event-concordance.png').exists())
        self.assertIn('event timing and spatial concordance',(ROOT/'web/spatial-clusters.html').read_text(encoding='utf-8'))
if __name__=='__main__': unittest.main()
