import unittest
from pathlib import Path
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'outputs/reports/chirps_v3_rnl_daily_events'

class SpatialNDVILOSOResultsTests(unittest.TestCase):
    def test_summary_has_expected_metrics_and_cell_count(self):
        d=pd.read_csv(OUT/'spatial_ndvi_cellwise_leave_one_season_out_summary.csv')
        self.assertEqual(set(d.metric),{'wetday','dryspell'})
        self.assertTrue((d.cells==7375).all())
        self.assertTrue(d.loo_sign_stable_share.between(0,1).all())
        self.assertTrue(d.partial_crosszero_share.between(0,1).all())
    def test_cellwise_results_have_complete_24_season_omission_bounds(self):
        d=pd.read_csv(OUT/'spatial_ndvi_cellwise_leave_one_season_out.csv')
        self.assertEqual(len(d),14750)
        self.assertTrue((d.n==24).all())
        self.assertTrue(d.loo_min.le(d.loo_max).all())
        self.assertTrue(d.loo_partial_min.le(d.loo_partial_max).all())
        self.assertFalse(d[['full_spearman','full_partial','loo_min','loo_max']].isna().any().any())

if __name__=='__main__':unittest.main()
