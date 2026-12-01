from pathlib import Path
import json
import pandas as pd
import unittest

ROOT = Path(__file__).resolve().parents[1]
ASSET = ROOT / 'web' / 'assets' / 'modis_lst_multivariate_patterns'


class TestTerrainSpatialCV(unittest.TestCase):
    def test_summary_covers_both_partitions_and_block_widths(self):
        summary = pd.read_csv(ASSET / 'terrain_national_spatial_cv_summary.csv')
        self.assertEqual(len(summary), 4)
        self.assertEqual(set(summary.partition), {'raw_cluster', 'stability_cluster'})
        self.assertEqual(set(summary.block_width_deg), {0.5, 1.0})
        self.assertTrue(summary.n_cells.eq(6967).all())
        self.assertTrue(summary.n_folds.eq(5).all())
        self.assertTrue(summary.bootstrap_replicates.eq(500).all())
        self.assertTrue(summary[['baseline_auc', 'terrain_auc', 'delta_auc_terrain_minus_base']].notna().all().all())

    def test_each_spatial_block_is_confined_to_one_fold(self):
        predictions = pd.read_csv(ASSET / 'terrain_national_spatial_cv_oof_predictions.csv')
        self.assertEqual(len(predictions), 6967 * 2 * 2)
        self.assertEqual(predictions.groupby(['partition', 'block_width_deg']).row_index.nunique().to_dict(), {('raw_cluster', 0.5): 6967, ('raw_cluster', 1.0): 6967, ('stability_cluster', 0.5): 6967, ('stability_cluster', 1.0): 6967})
        fold_counts = predictions.groupby(['partition', 'block_width_deg', 'spatial_block']).fold.nunique()
        self.assertTrue(fold_counts.eq(1).all())
        self.assertTrue(predictions[['prob_base', 'prob_terrain']].apply(lambda x: x.between(0, 1).all()).all())

    def test_bootstrap_and_fold_metrics_are_complete(self):
        bootstrap = pd.read_csv(ASSET / 'terrain_national_spatial_cv_block_bootstrap.csv')
        self.assertEqual(len(bootstrap), 2000)
        self.assertEqual(bootstrap.groupby(['partition', 'block_width_deg']).replicate.nunique().min(), 500)
        folds = pd.read_csv(ASSET / 'terrain_national_spatial_cv_fold_metrics.csv')
        self.assertEqual(len(folds), 40)
        self.assertEqual(folds.groupby(['partition', 'block_width_deg', 'feature_set']).fold.nunique().min(), 5)

    def test_manifest_and_publication_links(self):
        manifest = json.loads((ASSET / 'terrain_national_spatial_cv_manifest.json').read_text(encoding='utf-8'))
        self.assertEqual(manifest['cells'], 6967)
        self.assertEqual(manifest['spatial_cv']['folds'], 5)
        self.assertEqual(manifest['bootstrap']['replicates_per_partition_and_width'], 500)
        self.assertFalse(manifest['bootstrap']['refit_models'])
        report = ROOT / 'web' / 'MODIS_LST_CLUSTER_TERRAIN_SPATIAL_CV.md'
        figure = ROOT / 'web' / 'modis-lst-cluster-terrain-spatial-cv.png'
        self.assertTrue(report.exists())
        self.assertTrue(figure.exists())
        page = (ROOT / 'web' / 'rainfall-event-vegetation.html').read_text(encoding='utf-8')
        self.assertIn('Does terrain add predictive information beyond geography and land cover?', page)
        self.assertIn('terrain_national_spatial_cv_oof_predictions.csv', page)


if __name__ == '__main__':
    unittest.main()
