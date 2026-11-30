from pathlib import Path
import unittest
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"outputs/reports"

class FractionalCellOverlapTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.frac=pd.read_csv(OUT/"chirps_imerg_native_cell_adm1_area_fractions.csv")
        cls.point=pd.read_csv(OUT/"chirps_imerg_north_governorate_fractional_area_point_estimates.csv")
        cls.comp=pd.read_csv(OUT/"chirps_imerg_north_governorate_fractional_vs_centre.csv")
        cls.intervals=pd.read_csv(OUT/"chirps_imerg_north_governorate_fractional_area_intervals.csv")
        cls.pairs=pd.read_csv(OUT/"chirps_imerg_north_governorate_fractional_area_pairwise.csv")

    def test_cell_fractions_are_bounded_and_partition_each_cell(self):
        totals=self.frac.groupby(["lon","lat"]).area_fraction.sum()
        self.assertEqual(len(totals),1788)
        self.assertTrue((totals>0).all())
        self.assertLessEqual(totals.max(),1.00001)
        self.assertEqual(int(np.isclose(totals,1,atol=1e-6).sum()),1715)
        self.assertEqual(int((totals<0.999999).sum()),73)

    def test_fractional_estimates_are_close_to_centre_assignment(self):
        self.assertEqual(len(self.comp),8)
        self.assertLess(self.comp.delta_fractional_minus_centre.abs().max(),0.007)

    def test_fractional_block_intervals_have_200_draws(self):
        self.assertEqual(len(self.intervals),24)
        self.assertTrue((self.intervals.n_bootstrap==200).all())

    def test_aleppo_deir_2018_pair_difference_remains_positive(self):
        d=self.pairs[(self.pairs.episode=="2018-19")&(self.pairs.governorate_a=="Aleppo")&(self.pairs.governorate_b=="Deir-ez-Zor")]
        self.assertEqual(len(d),3)
        self.assertTrue((d.interval_95_low>0).all())

    def test_report_and_visual_exist(self):
        self.assertTrue((ROOT/"docs/CHIRPS_IMERG_NORTH_GOVERNORATE_FRACTIONAL_AREA_SENSITIVITY.md").is_file())
        self.assertTrue((ROOT/"web/chirps-imerg-north-governorate-fractional-area-sensitivity.png").is_file())
        page=(ROOT/"web/spatial-clusters.html").read_text(encoding="utf-8")
        self.assertIn("Fractional full-cell overlap with governorate boundaries",page)
