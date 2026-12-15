from pathlib import Path
import sys, json, time
import numpy as np, pandas as pd, rasterio
from rasterio.merge import merge
from types import SimpleNamespace
ROOT=Path.cwd(); OUT=ROOT/'outputs/work/chirps_v3_rnl_rebuild_20261215'; MOD=ROOT/'data/processed/modis_codab_winter'; LC=ROOT/'data/processed/worldcover2021_modis_grid/ESA_WorldCover_2021_v200_modal_on_MODIS_grid.tif'
sys.path.insert(0,str(ROOT/'src'))
import analyze_chirps_v3_rnl_event_spatial_ndvi as spatial
season='2001-2002'; paths=[MOD/f'NDVI_{season}_h20v5.tif',MOD/f'NDVI_{season}_h21v5.tif']
for p in paths:
 if not p.exists(): raise FileNotFoundError(p)
with rasterio.open(paths[0]) as a, rasterio.open(paths[1]) as b:
 if a.crs!=b.crs or a.transform.e!=b.transform.e or a.transform.f!=b.transform.f or a.height!=b.height: raise RuntimeError('MODIS tile row grids differ')
 if abs(a.bounds.right-b.bounds.left)>0.01: raise RuntimeError('MODIS tiles not exactly adjacent')
 mosaic, transform=merge(paths,nodata=-9999)
 profile=a.profile.copy(); profile.update(height=mosaic.shape[1],width=mosaic.shape[2],transform=transform)
 ref=SimpleNamespace(shape=(mosaic.shape[1],mosaic.shape[2]),height=mosaic.shape[1],width=mosaic.shape[2],transform=transform,crs=a.crs)
 print('MOSAIC',mosaic.shape,'transform',transform,'bounds',transform*(0,0),transform*(mosaic.shape[2],mosaic.shape[1]),flush=True)
grid=pd.read_csv(ROOT/'data/external/chirps_v3_daily_rnl_syria/grid_cells.csv').sort_values('cell_id').reset_index(drop=True)
if not np.array_equal(grid.cell_id.to_numpy(),np.arange(len(grid))): raise RuntimeError('cell IDs not contiguous')
cell_grid=spatial.make_cell_id_grid(grid,ref.shape,ref.transform,ref.crs)
classes=spatial.align_landcover(LC,ref)
counts=np.bincount(cell_grid.ravel(),minlength=len(grid)+1)[1:]
if np.any(counts==0): raise RuntimeError('Empty CHIRPS footprints in mosaic')
ndvi=mosaic[0]
agg=spatial.aggregate_ndvi(ndvi,cell_grid,classes,len(grid),min_pixels=10)
agg['season']=season; agg['landcover_class']=agg.class_code.map({0:'All valid MODIS pixels',**spatial.CLASSES})
print('AGG',len(agg),'cells',agg.cell_id.nunique(),'classes',agg.class_code.value_counts().to_dict(),'coverage',float(((np.isfinite(ndvi)&(ndvi!=-9999)&(ndvi>=-.2)&(ndvi<=1)&(cell_grid>0)).sum()/(cell_grid>0).sum())*100),flush=True)
events=pd.read_csv(OUT/'cell_season_event_metrics.csv'); events=events[events.season==season]
joined=events.merge(grid[['cell_id','longitude','latitude']],on='cell_id',how='left',validate='many_to_one').merge(agg,on=['season','cell_id'],how='inner',validate='many_to_many')
if joined.empty: raise RuntimeError('Rainfall-NDVI join empty')
if joined.cell_id.nunique()!=agg.cell_id.nunique(): print('NOTE: some NDVI cells not in joined rain panel')
qa={'season':season,'mosaic_shape':list(mosaic.shape),'cell_footprints':len(grid),'cells_with_pixels':int((counts>0).sum()),'aggregated_rows':len(agg),'joined_rows':len(joined),'joined_cells':int(joined.cell_id.nunique()),'joined_configurations':joined.configuration.value_counts().to_dict(),'class_rows':agg.class_code.value_counts().to_dict(),'ndvi_valid_coverage_pct':float(((np.isfinite(ndvi)&(ndvi!=-9999)&(ndvi>=-.2)&(ndvi<=1)&(cell_grid>0)).sum()/(cell_grid>0).sum())*100)}
(OUT/'modis_rainfall_join_smoketest.json').write_text(json.dumps(qa,indent=2),encoding='utf-8')
agg.to_csv(OUT/'modis_ndvi_cell_season_smoketest.csv',index=False,float_format='%.8f')
print('SMOKETEST_SUCCESS',json.dumps(qa),flush=True)
