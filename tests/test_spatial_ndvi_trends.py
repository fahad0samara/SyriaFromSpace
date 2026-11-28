"""Unit tests for pixel-wise spatial NDVI trend calculations."""
import sys
import unittest
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from build_spatial_ndvi_trends import calculate_pixel_metrics, NODATA

class SpatialNDVITrendTests(unittest.TestCase):
    def test_linear_increase_and_decrease(self):
        x=np.arange(24,dtype=float)
        stack=np.column_stack((0.2+0.001*x, 0.5-0.002*x)).reshape(24,1,2)
        slope,change,count=calculate_pixel_metrics(stack)
        self.assertAlmostEqual(float(slope[0,0]),0.01,places=6)
        self.assertAlmostEqual(float(slope[0,1]),-0.02,places=6)
        self.assertGreater(float(change[0,0]),0)
        self.assertLess(float(change[0,1]),0)
        self.assertTrue(np.all(count==24))

    def test_missing_values_require_minimum_observations(self):
        stack=np.full((24,1,2),0.3,dtype=float)
        stack[:7,0,0]=np.nan
        stack[:8,0,1]=np.nan
        slope,change,count=calculate_pixel_metrics(stack)
        self.assertEqual(int(count[0,0]),17)
        self.assertEqual(float(slope[0,0]),NODATA)
        self.assertEqual(float(change[0,0]),NODATA)
        self.assertEqual(int(count[0,1]),16)
        self.assertEqual(float(slope[0,1]),NODATA)

    def test_early_and_late_windows_need_four_valid_seasons(self):
        stack=np.stack([np.full((1,1),0.2+0.005*i) for i in range(24)])
        stack[:1,0,0]=np.nan
        stack[-1:,0,0]=np.nan
        slope,change,count=calculate_pixel_metrics(stack)
        self.assertNotEqual(float(slope[0,0]),NODATA)
        self.assertNotEqual(float(change[0,0]),NODATA)

    def test_governorate_spatial_summary_has_14_complete_rows(self):
        table=pd.read_csv(ROOT / "outputs/reports/governorate_spatial_trend_summary.csv")
        self.assertEqual(len(table),14)
        self.assertEqual(table.adm1_pcode.nunique(),14)
        self.assertTrue(table.trend_valid_share_pct.between(90,100).all())
        self.assertTrue(table.positive_slope_pixel_pct.between(0,100).all())
        self.assertTrue(table.negative_slope_pixel_pct.between(0,100).all())
        self.assertTrue(np.isfinite(table.select_dtypes(include='number').to_numpy()).all())

    def test_requires_24_seasons(self):
        with self.assertRaises(ValueError):
            calculate_pixel_metrics(np.ones((23,2,2)))

if __name__ == '__main__': unittest.main()
