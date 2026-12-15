from pathlib import Path
import numpy as np, pandas as pd, geopandas as gpd, rasterio, json, math, time
from rasterio.features import geometry_mask, geometry_window
from rasterio.windows import transform as window_transform
from shapely.geometry import mapping

ROOT=Path('.')
clusters=gpd.read_file('outputs/reports/syria_2024_25_cropland_hotspots_HOT_OCHA_crosscheck.gpkg',layer='hotspot_polygons')
if 'cluster_id' not in clusters.columns: raise RuntimeError(f'No cluster_id: {clusters.columns.tolist()}')
cells=pd.read_csv('outputs/reports/syria_2024_25_cropland_cluster_cells.csv')
dates=pd.read_csv('data/external/chirps_v3_daily_rnl_syria/daily_dates.csv',parse_dates=['date'])
grid=pd.read_csv('data/external/chirps_v3_daily_rnl_syria/grid_cells.csv')
arr=np.load('data/external/chirps_v3_daily_rnl_syria/daily_precipitation_mm.npy',mmap_mode='r')
print('INPUTS',len(clusters),len(cells),len(dates),arr.shape,'crs',clusters.crs)
# Validate one-to-one daily axis
if arr.shape != (len(dates),len(grid)): raise RuntimeError(f'array mismatch {arr.shape}')
# seasons: Oct 1-Apr 30, hydrological label starting year-ending year
season_rows=[]
for label, d in dates.groupby(dates.date.map(lambda x: f'{x.year}-{x.year+1}' if x.month>=10 else f'{x.year-1}-{x.year}')):
 if len(d) < 200: continue
 idx=d.array_row.to_numpy(dtype=int)
 season_rows.append((label,idx))
season_rows.sort(key=lambda x:int(x[0][:4]))
print('SEASONS',len(season_rows),season_rows[0][0],season_rows[-1][0])
# rainfall: each cluster's cell-wise seasonal totals, then median across member cells
rain_records=[]
cell_index={int(cid):i for i,cid in enumerate(grid.cell_id)}
for _, c in clusters.iterrows():
 cid=str(c.cluster_id); cc=cells[cells.cluster_id.astype(str)==cid]
 ix=np.array([cell_index[int(v)] for v in cc.cell_id if int(v) in cell_index],dtype=int)
 if len(ix)==0: continue
 for season, didx in season_rows:
  vals=np.asarray(arr[np.ix_(didx,ix)],dtype='float32')
  # daily RNL is temporally disaggregated; use seasonal total only
  totals=np.nansum(np.where(vals>=0,vals,np.nan),axis=0)
  rain_records.append({'cluster_id':cid,'governorate':c.governorate,'season':season,'rain_mm_median_cells':float(np.nanmedian(totals)),'rain_mm_mean_cells':float(np.nanmean(totals)),'rain_cells_valid':int(np.isfinite(totals).sum()),'cluster_cells':len(ix)})
rain=pd.DataFrame(rain_records)
print('RAIN',len(rain),'records')
# MODIS NDVI: zonal median per cluster, season; transform each polygon to raster CRS, read only its window
ndvi_records=[]
for season,_ in season_rows:
 tile_files=sorted((ROOT/'data/processed/modis_codab_winter').glob(f'NDVI_{season}_*.tif'))
 if not tile_files: continue
 tile_datasets=[]
 for fp in tile_files:
  ds=rasterio.open(fp); tile_datasets.append((fp,ds))
 try:
  for _,c in clusters.iterrows():
   geom_ll=c.geometry
   vals_all=[]
   for fp,ds in tile_datasets:
    geom=gpd.GeoSeries([geom_ll],crs=clusters.crs).to_crs(ds.crs).iloc[0]
    try: win=geometry_window(ds,[mapping(geom)],boundless=False)
    except Exception: continue
    if win.width<=0 or win.height<=0: continue
    data=ds.read(1,window=win,masked=False)
    mask=geometry_mask([mapping(geom)],out_shape=data.shape,transform=window_transform(win,ds.transform),invert=True)
    good=mask & np.isfinite(data) & (data != ds.nodata) & (data>=-0.1) & (data<=1.0)
    if np.any(good): vals_all.append(data[good].astype('float32'))
   if vals_all:
    v=np.concatenate(vals_all)
    ndvi_records.append({'cluster_id':str(c.cluster_id),'governorate':c.governorate,'season':season,'ndvi_median':float(np.median(v)),'ndvi_mean':float(np.mean(v)),'ndvi_valid_pixels':int(v.size)})
 finally:
  for _,ds in tile_datasets: ds.close()
 print('NDVI_DONE',season,'records',len(ndvi_records))
ndvi=pd.DataFrame(ndvi_records)
out=rain.merge(ndvi,on=['cluster_id','governorate','season'],how='left')
# 2024-25 metrics vs previous 23 seasons; recurrence of jointly below own historical medians
metrics=[]
for cid,g in out.groupby('cluster_id'):
 g=g.sort_values('season').copy(); base=g[g.season!='2024-2025']
 cur=g[g.season=='2024-2025']
 if cur.empty: continue
 rmed=base.rain_mm_median_cells.median(); nmed=base.ndvi_median.median()
 g['rain_below_baseline']=g.rain_mm_median_cells<rmed
 g['ndvi_below_baseline']=g.ndvi_median<nmed
 g['joint_below_baseline']=g.rain_below_baseline & g.ndvi_below_baseline
 b=g[g.season!='2024-2025']; cc=cur.iloc[0]
 metrics.append({'cluster_id':cid,'governorate':cc.governorate,'cluster_cells':int(cc.cluster_cells),'baseline_seasons_rain':int(b.rain_mm_median_cells.notna().sum()),'baseline_seasons_ndvi':int(b.ndvi_median.notna().sum()),'rain_baseline_median_mm':float(rmed),'ndvi_baseline_median':float(nmed),'rain_2024_25_mm':float(cc.rain_mm_median_cells),'ndvi_2024_25':float(cc.ndvi_median) if pd.notna(cc.ndvi_median) else np.nan,'rain_2024_25_pct_vs_median':float((cc.rain_mm_median_cells/rmed-1)*100) if rmed else np.nan,'ndvi_2024_25_delta_vs_median':float(cc.ndvi_median-nmed) if pd.notna(cc.ndvi_median) else np.nan,'joint_low_seasons':int(b.joint_below_baseline.sum()),'joint_low_share_pct':float(b.joint_below_baseline.mean()*100),'rain_low_seasons':int(b.rain_below_baseline.sum()),'ndvi_low_seasons':int(b.ndvi_below_baseline.sum())})
# Attach recurrence flags to series
for cid,g in out.groupby('cluster_id'):
 b=g[g.season!='2024-2025']; rmed=b.rain_mm_median_cells.median(); nmed=b.ndvi_median.median()
 ix=out.cluster_id.eq(cid)
 out.loc[ix,'rain_below_cluster_median']=out.loc[ix,'rain_mm_median_cells']<rmed
 out.loc[ix,'ndvi_below_cluster_median']=out.loc[ix,'ndvi_median']<nmed
 out.loc[ix,'joint_below_cluster_medians']=out.loc[ix,'rain_below_cluster_median'] & out.loc[ix,'ndvi_below_cluster_median']
Path('outputs/reports').mkdir(exist_ok=True)
out.to_csv('outputs/reports/syria_2024_25_hotspot_seasonal_timeseries.csv',index=False)
met=pd.DataFrame(metrics).sort_values(['joint_low_share_pct','cluster_cells'],ascending=[False,False])
met.to_csv('outputs/reports/syria_2024_25_hotspot_temporal_recurrence.csv',index=False)
# summary
print('SUMMARY clusters',len(met),'series rows',len(out),'missing_ndvi',int(out.ndvi_median.isna().sum()))
print('RECURRENCE_TOP')
for _,r in met.head(12).iterrows(): print(r.cluster_id,'cells',r.cluster_cells,'joint_low',r.joint_low_seasons,'/',r.baseline_seasons_rain,'share',round(r.joint_low_share_pct,1),'rain2425%',round(r.rain_2024_25_pct_vs_median,1),'ndvi_delta',round(r.ndvi_2024_25_delta_vs_median,4))
print('2024_25_COUNTS rain_below',int((met.rain_2024_25_pct_vs_median<0).sum()),'ndvi_below',int((met.ndvi_2024_25_delta_vs_median<0).sum()))
print('SAVED outputs/reports/syria_2024_25_hotspot_seasonal_timeseries.csv')
print('SAVED outputs/reports/syria_2024_25_hotspot_temporal_recurrence.csv')
