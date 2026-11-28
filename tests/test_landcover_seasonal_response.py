"""QA for seasonal NDVI by WorldCover class and CHIRPS association."""
from pathlib import Path
import unittest
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
class SeasonalLandCoverTests(unittest.TestCase):
    def test_complete_seasonal_governorate_class_panel(self):
        x=pd.read_csv(ROOT/'outputs/reports/landcover_seasonal_ndvi_by_governorate.csv')
        self.assertEqual(len(x),24*14*11)
        self.assertEqual(x.season.nunique(),24)
        self.assertEqual(x.adm1_pcode.nunique(),14)
        self.assertEqual(x.class_code.nunique(),11)
        self.assertFalse(x.chirps_area_weighted_mean_mm.isna().any())
        self.assertTrue(x.valid_pixel_count.ge(0).all())
        self.assertTrue(x.mean_ndvi.dropna().between(-0.2,1.0).all())
    def test_class_association_values_are_bounded_and_documented(self):
        x=pd.read_csv(ROOT/'outputs/reports/landcover_seasonal_ndvi_chirps_association.csv')
        self.assertEqual(len(x),14*11)
        for col in ['pearson_r_ndvi_vs_chirps','spearman_rho_ndvi_vs_chirps']:
            v=x[col].dropna()
            self.assertTrue(v.between(-1,1).all())
        self.assertTrue(x.interpretation.str.contains('Descriptive|Excluded').all())
        self.assertTrue((x.loc[x.class_code==80,'pearson_r_ndvi_vs_chirps'].isna()).all())
    def test_country_class_season_panel(self):
        x=pd.read_csv(ROOT/'outputs/reports/landcover_seasonal_ndvi_country.csv')
        self.assertEqual(x.season.nunique(),24)
        self.assertEqual(x.class_code.nunique(),7)
        self.assertEqual(len(x),24*7)
        self.assertTrue(x.mean_ndvi.dropna().between(-0.2,1.0).all())
        self.assertTrue((x.valid_pixel_count>0).all())
if __name__=='__main__': unittest.main()
