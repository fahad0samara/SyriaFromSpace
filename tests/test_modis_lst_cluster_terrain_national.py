from pathlib import Path
import importlib.util
import unittest
import numpy as np
import pandas as pd
from affine import Affine

ROOT = Path(__file__).resolve().parents[1]
ASSET = ROOT / 'web' / 'assets' / 'modis_lst_multivariate_patterns'
SPEC = importlib.util.spec_from_file_location(
    'terrain_national', ROOT / 'src' / 'analyze_modis_lst_cluster_terrain_national.py',
)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class TestModisLSTClusterTerrainNational(unittest.TestCase):
    def test_flat_dem_has_zero_slope(self):
        z = np.full((7, 9), 450.0, dtype='float32')
        transform = Affine(0.0025, 0, 35.5, 0, -0.0025, 37.3)
        slope = MODULE.slope_degrees(z, transform)
        self.assertEqual(slope.shape, z.shape)
        self.assertTrue(np.isfinite(slope).all())
        self.assertTrue(np.allclose(slope, 0.0))

    def test_partial_spearman_is_bounded_and_finite(self):
        frame = pd.DataFrame({
            'macroregion': ['north'] * 20 + ['south'] * 20,
            'landcover_control': ['crop', 'bare'] * 20,
            'raw_cluster': [1, 2, 1, 2] * 10,
            'elevation_m': np.linspace(100, 900, 40),
        })
        value = MODULE.partial_spearman(frame, 'raw_cluster', 'elevation_m')
        self.assertTrue(np.isfinite(value))
        self.assertGreaterEqual(value, -1.0)
        self.assertLessEqual(value, 1.0)

    def test_national_cell_sample_is_complete_and_unique(self):
        d = pd.read_csv(ASSET / 'terrain_national_cell_assignments.csv')
        self.assertEqual(len(d), 6967)
        self.assertEqual(d.cell_id.nunique(), 6967)
        self.assertTrue(d.terrain_valid.all())
        self.assertTrue(d[['elevation_m', 'slope_deg']].notna().all().all())
        self.assertTrue(d.terrain_grid_resolution_arcsec.between(8.99, 9.01).all())
        self.assertEqual(set(d.raw_cluster.unique()), {1, 2})
        self.assertEqual(set(d.stability_cluster.unique()), {1, 2})

    def test_profiles_and_spatial_bootstrap_are_complete(self):
        profiles = pd.read_csv(ASSET / 'terrain_national_cluster_profiles.csv')
        self.assertEqual(len(profiles), 4)
        self.assertEqual(
            profiles.groupby('model').cells.sum().to_dict(),
            {'raw_cluster': 6967, 'stability_cluster': 6967},
        )
        boot = pd.read_csv(ASSET / 'terrain_national_spatial_block_bootstrap.csv')
        self.assertEqual(len(boot), 12)
        self.assertTrue(boot.replicates.eq(500).all())
        stability = boot[boot.model == 'stability_cluster']
        self.assertTrue((stability.q025 < 0).all())
        self.assertTrue((stability.q975 > 0).all())
        raw_small = boot[(boot.model == 'raw_cluster') & (boot.block_width_deg.isin([0.25, 0.5]))]
        self.assertTrue((raw_small.q975 < 0).all())

    def test_native_resolution_overlap_validation_and_publication_assets(self):
        validation = pd.read_csv(ASSET / 'terrain_national_native_overlap_validation.csv')
        self.assertEqual(set(validation.variable), {'elevation_m', 'slope_deg'})
        self.assertTrue(validation.overlap_cells.eq(674).all())
        self.assertGreater(validation.loc[validation.variable == 'elevation_m', 'spearman_rho'].iloc[0], 0.99)
        self.assertTrue((ROOT / 'web' / 'MODIS_LST_CLUSTER_TERRAIN_NATIONAL.md').exists())
        self.assertTrue((ROOT / 'web' / 'modis-lst-cluster-terrain-national-map.png').exists())
        self.assertTrue((ROOT / 'web' / 'modis-lst-cluster-terrain-national-profiles.png').exists())
        page = (ROOT / 'web' / 'rainfall-event-vegetation.html').read_text(encoding='utf-8')
        self.assertIn('Terrain context across the full Syria grid', page)
        self.assertIn('terrain_national_spatial_block_bootstrap.csv', page)
        manifest = pd.read_json(ASSET / 'terrain_national_manifest.json', typ='series')
        self.assertEqual(int(manifest['stac_tile_count']), 48)
        self.assertEqual(int(manifest['valid_cells']), 6967)
        self.assertEqual(manifest['approx_ground_resolution_m']['north_south'], 276.4)
        self.assertEqual(manifest['approx_ground_resolution_m']['east_west_at_bbox_midlatitude'], 228.7)
        self.assertIn('276.4 m north-south', manifest['limitations'][0])
        report = (ROOT / 'web' / 'MODIS_LST_CLUSTER_TERRAIN_NATIONAL.md').read_text(encoding='utf-8')
        self.assertIn('276.4 m north-south and 228.7 m east-west', report)
        self.assertNotIn('278 m north', report)
        self.assertIn('upper bound -0.008', report)


if __name__ == '__main__':
    unittest.main()
