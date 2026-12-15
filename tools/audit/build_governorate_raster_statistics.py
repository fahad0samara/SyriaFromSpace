from __future__ import annotations
import json, hashlib
from pathlib import Path
import numpy as np
import pandas as pd
import geopandas as gpd
import rasterio
from rasterio.merge import merge
from rasterio.features import geometry_mask
from rasterio.warp import transform_geom
from rasterio.io import MemoryFile
from shapely.geometry import mapping
from shapely import contains_xy

ROOT=Path(__file__).resolve().parents[2]
CH=ROOT/'data/external/chirps_v3_daily_rnl_syria'
MOD=ROOT/'data/processed/modis_codab_winter'
BOUND=ROOT/'data/external/hdx_cod_ab_syr/syr_admin1.geojson'
OLD=ROOT/'outputs/reports/governorate_winter_metrics.csv'
OUT=ROOT/'outputs/reports/governorate_raster_statistics'
OUT.mkdir(parents=True,exist_ok=True)

def sha(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
 return h.hexdigest()

def main():
 adm=gpd.read_file(BOUND).to_crs('EPSG:4326')
 if len(adm)!=14 or adm.adm1_pcode.nunique()!=14: raise RuntimeError('Expected 14 unique COD-AB governorates')
 meta=json.loads((CH/'metadata.json').read_text(encoding='utf-8-sig'))
 grid=pd.read_csv(CH/'grid_cells.csv'); dates=pd.read_csv(CH/'daily_dates.csv',parse_dates=['date'])
 arr=np.load(CH/'daily_precipitation_mm.npy',mmap_mode='r')
 if arr.shape!=(len(dates),len(grid)) or arr.shape!=tuple(meta['array_shape']): raise RuntimeError('CHIRPS array/schema mismatch')
 # Grid membership is based on cell centres, matching the established centre-in-polygon convention.
 masks={}
 for _,g in adm.iterrows(): masks[g.adm1_pcode]=contains_xy(g.geometry,grid.longitude.to_numpy(),grid.latitude.to_numpy())
 weights=np.cos(np.deg2rad(grid.latitude.to_numpy()))

 season_rows=[]; month_rows=[]
 for _,g in adm.iterrows():
  code=g.adm1_pcode; mask=masks[code]
  if not mask.any(): raise RuntimeError(f'No CHIRPS cell centres for {code}')
  vals=np.asarray(arr[:,mask],dtype='float32')
  w=weights[mask]
  # daily RNL values are sums of ERA5-disaggregated pentadal estimates; aggregate in mm.
  month_labels=dates.date.dt.strftime('%Y-%m').to_numpy()
  for ym in sorted(set(month_labels)):
   ix=np.flatnonzero(month_labels==ym)
   cell=np.nansum(vals[ix,:],axis=0)
   valid=np.isfinite(vals[ix,:]).all(axis=0)
   good=valid & np.isfinite(cell)
   month_rows.append({'month':ym,'adm1_pcode':code,'adm1_name':g.adm1_name,'chirps_rnl_area_weighted_total_mm':float(np.average(cell[good],weights=w[good])) if good.any() else None,'cell_median_mm':float(np.median(cell[good])) if good.any() else None,'cell_min_mm':float(np.min(cell[good])) if good.any() else None,'cell_max_mm':float(np.max(cell[good])) if good.any() else None,'valid_cell_count':int(good.sum()),'inside_cell_count':int(mask.sum()),'cosine_weight_sum':float(w[good].sum()),'weighted_cell_total_sum_mm':float(np.sum(cell[good]*w[good])),'valid_cell_share_pct':float(100*good.sum()/mask.sum())})
  for sy in range(2001,2025):
   season=f'{sy}-{sy+1}'; ix=np.flatnonzero(((dates.date.dt.year==sy)&(dates.date.dt.month>=10))|((dates.date.dt.year==sy+1)&(dates.date.dt.month<=4)))
   cell=np.nansum(vals[ix,:],axis=0); good=np.isfinite(vals[ix,:]).all(axis=0)&np.isfinite(cell)
   season_rows.append({'season':season,'adm1_pcode':code,'adm1_name':g.adm1_name,'chirps_rnl_area_weighted_total_mm':float(np.average(cell[good],weights=w[good])) if good.any() else None,'cell_median_mm':float(np.median(cell[good])) if good.any() else None,'cell_min_mm':float(np.min(cell[good])) if good.any() else None,'cell_max_mm':float(np.max(cell[good])) if good.any() else None,'valid_cell_count':int(good.sum()),'inside_cell_count':int(mask.sum()),'cosine_weight_sum':float(w[good].sum()),'weighted_cell_total_sum_mm':float(np.sum(cell[good]*w[good])),'valid_cell_share_pct':float(100*good.sum()/mask.sum())})
 # MODIS seasonal rasters: same COD-AB centre mask, explicit original QA and count companion.
 ndvi_rows=[]
 for sy in range(2001,2025):
  season=f'{sy}-{sy+1}'; paths=[MOD/f'NDVI_{season}_{t}.tif' for t in ('h20v5','h21v5')]; qpaths=[MOD/f'VALID_COUNT_{season}_{t}.tif' for t in ('h20v5','h21v5')]
  if not all(p.exists() for p in paths+qpaths): raise FileNotFoundError(f'Missing MODIS NDVI/VALID_COUNT for {season}')
  with rasterio.open(paths[0]) as a, rasterio.open(paths[1]) as b:
   mosaic,tr=merge([a,b],nodata=-9999); crs=a.crs; nodata=a.nodata if a.nodata is not None else -9999
   profile=a.profile.copy(); profile.update(driver='GTiff',height=mosaic.shape[1],width=mosaic.shape[2],transform=tr,count=1,nodata=nodata)
  with rasterio.open(qpaths[0]) as a, rasterio.open(qpaths[1]) as b:
   qm,qtr=merge([a,b],nodata=0)
  if qtr!=tr or qm.shape!=mosaic.shape: raise RuntimeError(f'MODIS QA grid mismatch {season}')
  for _,g in adm.iterrows():
   geom=transform_geom('EPSG:4326',crs,mapping(g.geometry),precision=6)
   inside=geometry_mask([geom],out_shape=mosaic[0].shape,transform=tr,invert=True,all_touched=False)
   data=mosaic[0]
   valid=inside & (qm[0]>=1) & np.isfinite(data) & (data!=nodata) & (data>=-0.2) & (data<=1.0)
   v=data[valid]
   ndvi_rows.append({'season':season,'adm1_pcode':g.adm1_pcode,'adm1_name':g.adm1_name,'ndvi_mean':float(v.mean()) if v.size else None,'ndvi_median':float(np.median(v)) if v.size else None,'ndvi_p10':float(np.percentile(v,10)) if v.size else None,'ndvi_p90':float(np.percentile(v,90)) if v.size else None,'ndvi_min':float(v.min()) if v.size else None,'ndvi_max':float(v.max()) if v.size else None,'valid_pixel_count':int(valid.sum()),'inside_pixel_count':int(inside.sum()),'valid_pixel_share_pct':float(100*valid.sum()/inside.sum()) if inside.any() else None})
 # Cross-check against the established monthly-CHIRPS/seasonal-MODIS product; do not overwrite it.
 old=pd.read_csv(OLD); s=pd.DataFrame(season_rows).merge(pd.DataFrame(ndvi_rows),on=['season','adm1_pcode','adm1_name'],validate='one_to_one').merge(old,on=['season','adm1_pcode'],suffixes=('_raw','_existing'),validate='one_to_one')
 s['chirps_rnl_minus_existing_mm']=s.chirps_rnl_area_weighted_total_mm-s.chirps_area_weighted_mean_mm
 s['ndvi_mean_minus_existing']=s.ndvi_mean_raw-s.ndvi_mean_existing
 s.to_csv(OUT/'governorate_seasonal_raster_statistics.csv',index=False,float_format='%.8f',encoding='utf-8-sig')
 pd.DataFrame(month_rows).to_csv(OUT/'governorate_monthly_chirps_rnl_statistics.csv',index=False,float_format='%.8f',encoding='utf-8-sig')
 report={'schema_version':1,'created_utc':pd.Timestamp.utcnow().isoformat(),'boundary_source':'HDX/OCHA COD-AB Syria ADM1 v02','records':{'seasonal':len(s),'monthly_chirps_rnl':len(month_rows),'governorates':14,'seasons':24,'months':len(set(x['month'] for x in month_rows))},'sources':{},'methodology':{'chirps':'Daily CHIRPS v3 RNL array summed by calendar month and Oct-Apr wet season; cell-centre inclusion; cosine(latitude) weighted spatial mean. Daily timing is ERA5-based disaggregation, not independent daily gauge observations.','modis':'MOD13Q1 winter NDVI mosaic; existing raster QA tags indicate DetailedQA VI quality=0, land/coast, no snow/shadow; companion VALID_COUNT >= 1; pixel-centre polygon mask; valid NDVI range [-0.2,1.0].','comparison':'CHIRPS daily RNL versus existing CHIRPS v3 monthly COG seasonal summary are different distribution pathways and are compared, not assumed identical. MODIS comparison checks the existing governorate summary.'},'comparison_summary':{'chirps_abs_diff_median_mm':float(s.chirps_rnl_minus_existing_mm.abs().median()),'chirps_abs_diff_p95_mm':float(s.chirps_rnl_minus_existing_mm.abs().quantile(.95)),'ndvi_abs_diff_max':float(s.ndvi_mean_minus_existing.abs().max()),'ndvi_abs_diff_median':float(s.ndvi_mean_minus_existing.abs().median())},'sha256':{str(p.relative_to(ROOT)):sha(p) for p in [CH/'daily_precipitation_mm.npy',CH/'daily_dates.csv',CH/'grid_cells.csv',BOUND,OLD]}}
 report['sha256']['MODIS_NDVI_and_VALID_COUNT_tiles']= {p.name:sha(p) for p in sorted(list(MOD.glob('NDVI_*.tif'))+list(MOD.glob('VALID_COUNT_*.tif')))}
 report['sources']={'chirps_daily_array':str((CH/'daily_precipitation_mm.npy').relative_to(ROOT)),'modis_tiles':'data/processed/modis_codab_winter/ (24 seasons x 2 tiles x NDVI + VALID_COUNT)','governorate_boundaries':str(BOUND.relative_to(ROOT))}
 (OUT/'metadata.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
 # One compact JSON payload for the unified map application; retain CSVs as audit tables.
 payload={'metadata':report,'seasonal':s.replace({np.nan:None}).to_dict('records'),'monthly_chirps_rnl':pd.DataFrame(month_rows).replace({np.nan:None}).to_dict('records')}
 (ROOT/'web/assets/unified/governorate_raster_statistics.json').write_text(json.dumps(payload,separators=(',',':'),allow_nan=False),encoding='utf-8')
 print(json.dumps(report,indent=2))

if __name__=='__main__': main()
