from pathlib import Path
import unittest
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"outputs/reports"

class ExactPolygonGovernorateSensitivityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.labels=pd.read_csv(OUT/"chirps_imerg_native_cell_governorate_exact_vs_nearest.csv")
        cls.comp=pd.read_csv(OUT/"chirps_imerg_north_governorate_exact_polygon_vs_nearest.csv")
        cls.intervals=pd.read_csv(OUT/"chirps_imerg_north_governorate_exact_polygon_intervals.csv")
        cls.pairs=pd.read_csv(OUT/"chirps_imerg_north_governorate_exact_polygon_pairwise_contrasts.csv")

    def test_every_native_cell_centre_assigned_once(self):
        self.assertEqual(len(self.labels),1788)
        self.assertTrue(self.labels.exact_governorate.notna().all())
        self.assertEqual(int(self.labels.label_changed.sum()),59)

    def test_exact_polygon_coefficients_remain_close_to_nearest_method(self):
        d=self.comp[self.comp.metric=="absolute_difference_mm"]
        self.assertEqual(len(d),8)
        self.assertLess(d.delta_exact_minus_nearest.abs().max(),0.014)

    def test_aleppo_deir_2018_contrast_remains_positive_at_all_block_widths(self):
        d=self.pairs[(self.pairs.episode=="2018-19")&(self.pairs.metric=="absolute_difference_mm")&(self.pairs.governorate_a=="Aleppo")&(self.pairs.governorate_b=="Deir-ez-Zor")]
        self.assertEqual(len(d),3)
        self.assertTrue((d.interval_95_low>0).all())

    def test_spatial_bootstrap_has_400_replicates(self):
        self.assertEqual(len(self.intervals),48)
        self.assertTrue((self.intervals.n_bootstrap==400).all())

    def test_publication_assets_and_report(self):
        self.assertTrue((ROOT/"docs/CHIRPS_IMERG_NORTH_GOVERNORATE_EXACT_POLYGON_SENSITIVITY.md").is_file())
        self.assertTrue((ROOT/"web/chirps-imerg-north-governorate-exact-polygon-sensitivity.png").is_file())
        page=(ROOT/"web/spatial-clusters.html").read_text(encoding="utf-8")
        self.assertIn("Governorate boundary-assignment sensitivity",page)
