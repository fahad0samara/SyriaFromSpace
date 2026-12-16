"""Tests for ESA WorldCover-stratified MODIS NDVI summaries."""
import sys
import unittest
from pathlib import Path
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from analyze_worldcover_stratified_ndvi import CLASSES,NODATA,summarize_strata,worldcover_array_is_valid

class WorldCoverStratificationTests(unittest.TestCase):
    def test_existing_grid_requires_exact_shape_and_country_mask(self):
        inside=np.array([[True,True,False],[True,False,False]])
        valid=np.array([[40,60,0],[10,0,0]],dtype='uint8')
        self.assertTrue(worldcover_array_is_valid(valid,(2,3),inside))
        unmasked=np.array([[40,60,30],[10,0,0]],dtype='uint8')
        self.assertFalse(worldcover_array_is_valid(unmasked,(2,3),inside))
        self.assertFalse(worldcover_array_is_valid(valid,(3,3),inside))
        invalid_class=np.array([[40,11,0],[10,0,0]],dtype='uint8')
        self.assertFalse(worldcover_array_is_valid(invalid_class,(2,3),inside))

    def test_synthetic_class_strata_and_water_exclusion(self):
        lc=np.array([[40,40,60],[80,80,0]],dtype='uint8')
        slope=np.array([[0.1,-0.1,0.2],[0.03,0.04,NODATA]],dtype='float32')
        change=np.array([[0.02,-0.02,0.03],[0.01,0.02,NODATA]],dtype='float32')
        count=np.array([[24,24,24],[24,24,0]],dtype='uint8')
        rows=summarize_strata(lc,slope,change,count,np.ones((2,3),dtype=bool))
        table=pd.DataFrame(rows).set_index('class_code')
        self.assertEqual(len(rows),11)
        self.assertEqual(int(table.loc[40,'class_pixel_count']),2)
        self.assertAlmostEqual(table.loc[40,'positive_slope_pixel_pct'],50.0)
        self.assertEqual(int(table.loc[80,'class_pixel_count']),2)
        self.assertTrue(np.isnan(table.loc[80,'mean_ndvi_slope_per_decade']))
        self.assertEqual(int(table.loc[60,'trend_valid_pixel_count']),1)

    def test_published_governorate_class_panel(self):
        table=pd.read_csv(ROOT/'outputs/reports/landcover_stratified_ndvi_summary.csv')
        self.assertEqual(len(table),14*len(CLASSES))
        self.assertEqual(table.adm1_pcode.nunique(),14)
        self.assertEqual(table.class_code.nunique(),11)
        self.assertTrue((table.class_pixel_count>=0).all())
        self.assertTrue((table.trend_valid_pixel_count<=table.class_pixel_count).all())
        water=table[table.class_code==80]
        self.assertTrue(water.mean_ndvi_slope_per_decade.isna().all())
        land=table[(table.class_code!=80)&(table.trend_valid_pixel_count>0)]
        self.assertTrue(land.positive_slope_pixel_pct.between(0,100).all())
        self.assertTrue(np.isfinite(land.mean_ndvi_slope_per_decade).all())

    def test_country_class_summary_excludes_permanent_water(self):
        table=pd.read_csv(ROOT/'outputs/reports/syria_landcover_class_summary.csv')
        self.assertEqual(len(table),7)
        self.assertNotIn(80,table.class_code.tolist())
        self.assertTrue(np.isfinite(table.mean_slope).all())

if __name__=='__main__': unittest.main()
