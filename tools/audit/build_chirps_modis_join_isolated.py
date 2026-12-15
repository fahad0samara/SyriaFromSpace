from pathlib import Path
import sys,json,time
import numpy as np,pandas as pd,rasterio
from rasterio.merge import merge
sys.path.insert(0,str(Path.cwd()/'src'))
import analyze_chirps_v3_rnl_event_spatial_ndvi as spatial
ROOT=Path.cwd(); OUT=ROOT/'outputs/work/chirps_v3_rnl_rebuild_20261215'; MOD=ROOT/'data/processed/modis_codab_winter'; LC=ROOT/'data/processed/worldcover2021_modis_grid/ESA_WorldCover_2021_v200_modal_on_MODIS_grid.tif'
if not (OUT/'cell_season_event_metrics.csv').exists(): raise RuntimeError('Isolated rainfall metrics missing')
grid=pd.read_csv(ROOT/'data/external/chirps_v3_daily_rnl_syria/grid_cells.csv').sort_values('cell_id').reset_index(drop=True)
if not np.array_equal(grid.cell_id.to_numpy(),np.arange(len(grid))): raise RuntimeError('Non-contiguous cell ids')
events=pd.read_csv(OUT/'cell_season_event_metrics.csv')
if len(events)!=24*len(grid)*4: raise RuntimeError('Unexpected rainfall metrics row count')
seasons=[f'{y}-{y+1}' for y in range(2001,2025)]
ndvi_out=OUT/'spatial_cell_season_landcover_ndvi.csv'; panel_out=OUT/'spatial_rainfall_ndvi_cell_panel.csv'; cov_rows=[]; panel_rows=0; t0=time.time()
for si,season in enumerate(seasons,1):
 paths=[MOD/f'NDVI_{season}_h20v5.tif',MOD/f'NDVI_{season}_h21v5.tif']
 with rasterio.open(paths[0]) as a,rasterio.open(paths[1]) as b:
  if a.crs!=b.crs or a.height!=b.height or a.transform.e!=b.transform.e or a.transform.f!=b.transform.f or abs(a.bounds.right-b.bounds.left)>0.01: raise RuntimeError(f'MODIS tile geometry mismatch {season}')
  mosaic,transform=merge(paths,nodata=-9999)
  ref=type('RasterRef',(),{'shape':(mosaic.shape[1],mosaic.shape[2]),'height':mosaic.shape[1],'width':mosaic.shape[2],'transform':transform,'crs':a.crs})()
  ndvi=mosaic[0]
 cell_grid=spatial.make_cell_id_grid(grid,ref.shape,ref.transform,ref.crs)
 classes=spatial.align_landcover(LC,ref)
 pixel_counts=np.bincount(cell_grid.ravel(),minlength=len(grid)+1)[1:]
 if np.any(pixel_counts==0): raise RuntimeError(f'CHIRPS cells without MODIS pixel centres in {season}')
 agg=spatial.aggregate_ndvi(ndvi,cell_grid,classes,len(grid),min_pixels=10)
 agg['season']=season; agg['landcover_class']=agg.class_code.map({0:'All valid MODIS pixels',**spatial.CLASSES})
 agg.to_csv(ndvi_out,mode='a',header=not ndvi_out.exists(),index=False,float_format='%.8f')
 ev=events[events.season==season]
 merged=ev.merge(grid[['cell_id','longitude','latitude']],on='cell_id',how='left',validate='many_to_one').merge(agg,on=['season','cell_id'],how='inner',validate='many_to_many')
 merged.to_csv(panel_out,mode='a',header=not panel_out.exists(),index=False,float_format='%.8f')
 valid=np.isfinite(ndvi)&(ndvi!=-9999)&(ndvi>=-.2)&(ndvi<=1)&(cell_grid>0)
 cov_rows.append({'season':season,'valid_modis_pixels_in_chirps_cells':int(valid.sum()),'rasterized_modis_pixels':int((cell_grid>0).sum()),'valid_share_pct':float(valid.sum()/(cell_grid>0).sum()*100),'cells_with_valid_ndvi':int(np.unique(cell_grid[valid]).size),'ndvi_cell_class_rows':len(agg),'rainfall_ndvi_join_rows':len(merged),'cells_in_join':int(merged.cell_id.nunique())})
 panel_rows+=len(merged)
 print(f'NDVI+RAIN JOIN {si}/24 {season}: ndvi_rows={len(agg)} join_rows={len(merged)} coverage={cov_rows[-1]["valid_share_pct"]:.2f}% elapsed={time.time()-t0:.1f}s',flush=True)
 del mosaic,ndvi,cell_grid,classes,agg,ev,merged
cov=pd.DataFrame(cov_rows); cov.to_csv(OUT/'spatial_modis_cell_coverage.csv',index=False,float_format='%.6f')
meta={'rainfall':'Isolated CHIRPS v3 RNL cell-season metrics reconstructed from source daily array using original event_runs and longest_run methods','vegetation':'MOD13Q1.061 winter Oct-Apr median NDVI, two existing MODIS tiles mosaicked per season; original NDVI and VALID_COUNT files unchanged','landcover':'ESA WorldCover 2021 v200 modal raster aligned to each MODIS mosaic','seasons':24,'rainfall_rows':len(events),'ndvi_panel_rows':int(sum(x['ndvi_cell_class_rows'] for x in cov_rows)),'rainfall_ndvi_panel_rows':panel_rows,'coverage':cov_rows,'minimum_modis_pixels_per_cell_class':10,'event_catalogue_built':False,'association_models_run':False,'limitations':['CHIRPS daily timing is ERA5-driven disaggregation of pentadal totals, not independent daily gauge observations.','MODIS pixels aggregated to CHIRPS 0.05-degree cell footprints; no artificial fine-scale rainfall detail.','Rainfall metrics are cell-wide and repeated across land-cover strata, not class-specific rainfall.','WorldCover 2021 is fixed across all historical seasons.','Remote-sensing/reanalysis products lack independent local gauge/field validation.']}
(OUT/'spatial_rainfall_ndvi_metadata.json').write_text(json.dumps(meta,indent=2),encoding='utf-8')
print('FULL_SPATIAL_JOIN_SUCCESS',json.dumps({'seasons':24,'ndvi_rows':meta['ndvi_panel_rows'],'join_rows':panel_rows,'coverage_min_pct':float(cov.valid_share_pct.min()),'coverage_max_pct':float(cov.valid_share_pct.max()),'output_dir':str(OUT)}),flush=True)
