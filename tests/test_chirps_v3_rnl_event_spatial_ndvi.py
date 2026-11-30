import sys
import unittest
from pathlib import Path
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.analyze_chirps_v3_rnl_event_spatial_ndvi import aggregate_ndvi,two_way_residual,make_cell_id_grid
from src.analyze_chirps_v3_rnl_event_spatial_ndvi_maps import cell_association
class SpatialEventNdviTests(unittest.TestCase):
 def test_cell_footprint_rasterization(self):
  from affine import Affine
  g=pd.DataFrame({'cell_id':[0],'longitude':[.025],'latitude':[.975]})
  a=make_cell_id_grid(g,(2,2),Affine(.05,0,0,0,-.05,1),'EPSG:4326')
  self.assertEqual(int((a==1).sum()),1)
  self.assertEqual(a[0,0],1)
 def test_class_and_all_pixel_aggregation(self):
  ndvi=np.array([[.2,.4],[.6,-9999]],dtype='float32')
  cells=np.array([[1,1],[2,2]],dtype='int32')
  classes=np.array([[10,20],[10,20]],dtype='uint8')
  d=aggregate_ndvi(ndvi,cells,classes,2,min_pixels=1).set_index(['cell_id','class_code'])
  self.assertAlmostEqual(d.loc[(0,0),'mean_ndvi'],.3,places=6)
  self.assertAlmostEqual(d.loc[(0,10),'mean_ndvi'],.2,places=6)
  self.assertAlmostEqual(d.loc[(0,20),'mean_ndvi'],.4,places=6)
  self.assertAlmostEqual(d.loc[(1,0),'mean_ndvi'],.6,places=6)
 def test_two_way_residual_removes_cell_and_season_effects(self):
  cell=np.repeat([0,1,2],4);season=np.tile([0,1,2,3],3)
  x=np.array([10*c+3*s+((c+s)%2) for c,s in zip(cell,season)],dtype=float)
  r=two_way_residual(x,cell,season)
  for g in np.unique(cell):self.assertAlmostEqual(float(r[cell==g].mean()),0,places=7)
  for g in np.unique(season):self.assertAlmostEqual(float(r[season==g].mean()),0,places=7)
 def test_cellwise_partial_rank_is_finite(self):
  d=pd.DataFrame({'x':[1,2,3,4,5,6],'y':[6,5,4,3,2,1],'season_precip_mm':[1,3,2,6,4,5]})
  raw,partial,n=cell_association(d,'x','y',minimum=6)
  self.assertAlmostEqual(raw,-1,places=8);self.assertEqual(n,6);self.assertTrue(np.isfinite(partial))
 def test_published_panel_coverage_and_dimensions(self):
  out=ROOT/'outputs/reports/chirps_v3_rnl_daily_events'
  cov=pd.read_csv(out/'spatial_modis_cell_coverage.csv')
  self.assertEqual(len(cov),24);self.assertTrue((cov.valid_share_pct>97).all())
  a=pd.read_csv(out/'spatial_rainfall_ndvi_associations.csv')
  self.assertEqual(len(a),160);self.assertEqual(a.configuration.nunique(),4)
  c=pd.read_csv(out/'spatial_cellwise_temporal_ndvi_correlations.csv')
  self.assertGreaterEqual((c.seasons>=18).sum(),7300)
  self.assertTrue(c.wetday_spearman.dropna().between(-1,1).all())
 def test_reports_and_figures_exist(self):
  for p in ['docs/CHIRPS_V3_RNL_SPATIAL_EVENT_NDVI.md','web/chirps-v3-rnl-spatial-ndvi-cell-correlations.png','web/chirps-v3-rnl-spatial-ndvi-landcover-fixed-effects.png']:
   self.assertTrue((ROOT/p).is_file(),p)
if __name__=='__main__':unittest.main()
