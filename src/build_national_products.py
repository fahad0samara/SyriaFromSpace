"""Merge seasonal MODIS tiles, derive pixel anomalies, and join CHIRPS rainfall."""
import json,pathlib
import numpy as np,pandas as pd,rasterio
from rasterio.merge import merge
from rasterio.mask import mask
from rasterio.features import geometry_mask
from rasterio.warp import transform_geom
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT=pathlib.Path(__file__).resolve().parents[1]
indir=ROOT/'data/processed/modis_winter'; outdir=ROOT/'data/processed/modis_national'; outdir.mkdir(parents=True,exist_ok=True)
geom=json.loads((ROOT/'data/external/syria_boundary.geojson').read_text(encoding='utf-8'))['features'][0]['geometry']
seasons=[f'{y}-{y+1}' for y in range(2001,2025)]
records=[]; ndvi_paths=[]
for season in seasons:
 files=[indir/f'NDVI_{season}_h20v5.tif',indir/f'NDVI_{season}_h21v5.tif']
 cfiles=[indir/f'VALID_COUNT_{season}_h20v5.tif',indir/f'VALID_COUNT_{season}_h21v5.tif']
 missing=[str(p.name) for p in files+cfiles if not p.exists()]
 if missing: raise SystemExit(f'INCOMPLETE_TILE_SET {season}: {missing}')
 srcs=[rasterio.open(p) for p in files]
 mosaic,tr=merge(srcs,nodata=-9999); crs=srcs[0].crs; full=srcs[0].profile.copy()
 for ds in srcs: ds.close()
 full.update(driver='GTiff',height=mosaic.shape[1],width=mosaic.shape[2],transform=tr,count=1,nodata=-9999)
 geom_proj=transform_geom('EPSG:4326',crs,geom,precision=2)
 with rasterio.io.MemoryFile() as mem:
  with mem.open(**full) as ds:
   ds.write(mosaic[0],1); clipped,ct=mask(ds,[geom_proj],crop=True,nodata=-9999,filled=True)
 profile=full.copy(); profile.update(height=clipped.shape[1],width=clipped.shape[2],transform=ct)
 nd_path=outdir/f'NDVI_{season}.tif'
 with rasterio.open(nd_path,'w',**profile) as dst:
  dst.write(clipped[0],1); dst.update_tags(season=season,source='MOD13Q1.061 Terra',composite='Oct-Apr median',scale='0.0001',quality='DetailedQA screened')
 if cfiles:
  csrc=[rasterio.open(p) for p in cfiles]
  cm,ctr=merge(csrc,nodata=0); cfull=csrc[0].profile.copy()
  for ds in csrc: ds.close()
  cfull.update(driver='GTiff',height=cm.shape[1],width=cm.shape[2],transform=ctr,count=1,dtype='uint16',nodata=0)
  with rasterio.io.MemoryFile() as mem:
   with mem.open(**cfull) as ds:
    ds.write(cm[0].astype('uint16'),1); cc,cct=mask(ds,[geom_proj],crop=True,nodata=0,filled=True)
  cp=cfull.copy(); cp.update(height=cc.shape[1],width=cc.shape[2],transform=cct)
  with rasterio.open(outdir/f'VALID_COUNT_{season}.tif','w',**cp) as dst: dst.write(cc[0].astype('uint16'),1)
 ndvi_paths.append(nd_path)
 a=clipped[0]; aoi=geometry_mask([geom_proj],out_shape=a.shape,transform=ct,invert=True); valid=(a!=-9999)&aoi
 valid_pct=100*float(valid.sum())/max(1,int(aoi.sum()))
 rec={'season':season,'valid_pixel_pct':round(valid_pct,2),'ndvi_mean':float(np.mean(a[valid])) if valid.any() else None,'ndvi_median':float(np.median(a[valid])) if valid.any() else None,'ndvi_p10':float(np.percentile(a[valid],10)) if valid.any() else None,'ndvi_p90':float(np.percentile(a[valid],90)) if valid.any() else None,'valid_pixels':int(valid.sum())}
 records.append(rec); print('NATIONAL_MOSAIC',rec,flush=True)
if len(ndvi_paths)>=3:
 arrays=[]; profile=None
 for p in ndvi_paths:
  with rasterio.open(p) as ds:
   a=ds.read(1).astype('float32'); profile=ds.profile.copy(); arrays.append(np.where(a==-9999,np.nan,a))
 stack=np.stack(arrays)
 with np.errstate(all='ignore'): baseline=np.nanmedian(stack,axis=0)
 nvalid=np.isfinite(stack).sum(axis=0); baseline[nvalid<5]=np.nan
 with rasterio.open(outdir/'NDVI_baseline_median_2001_2025.tif','w',**profile) as dst:
  dst.write(np.where(np.isfinite(baseline),baseline,-9999).astype('float32'),1)
 for season,a in zip([p.stem.replace('NDVI_','') for p in ndvi_paths],stack):
  anom=a-baseline
  with rasterio.open(outdir/f'NDVI_anomaly_{season}.tif','w',**profile) as dst: dst.write(np.where(np.isfinite(anom),anom,-9999).astype('float32'),1)
  print('ANOMALY_WRITTEN',season,flush=True)
 # Ordinary least-squares per-pixel trend, expressed as NDVI change per decade.
 years=np.array([int(p.stem.split('_')[1].split('-')[0]) for p in ndvi_paths],dtype='float32')
 tt=years-years.mean(); valid=np.isfinite(stack); n=valid.sum(axis=0).astype('float32')
 sum_t=np.sum(valid*tt[:,None,None],axis=0); sum_y=np.nansum(stack,axis=0)
 sum_tt=np.sum(valid*(tt[:,None,None]**2),axis=0); sum_ty=np.nansum(stack*tt[:,None,None],axis=0)
 den=n*sum_tt-sum_t**2
 slope=np.divide(n*sum_ty-sum_t*sum_y,den,out=np.full_like(sum_y,np.nan),where=den>0)*10.0
 slope[n<12]=np.nan
 with rasterio.open(outdir/'NDVI_trend_per_decade.tif','w',**profile) as dst:
  dst.write(np.where(np.isfinite(slope),slope,-9999).astype('float32'),1)
  dst.update_tags(method='per-pixel ordinary least squares',units='NDVI per decade',minimum_valid_seasons=12)
 with rasterio.open(outdir/'NDVI_valid_season_count.tif','w',**{**profile,'dtype':'uint8','nodata':0}) as dst:
  dst.write(n.astype('uint8'),1)
 print('TREND_WRITTEN',float(np.nanmean(slope)),flush=True)
rainmap={}
for rainname in ['chirps_early_winter_summary.json','chirps_winter_summary.json']:
 rainpath=ROOT/'outputs/reports'/rainname
 if rainpath.exists():
  rain=json.loads(rainpath.read_text(encoding='utf-8')); rainmap.update({r['season']:r for r in rain})
for rec in records: rec['chirps_mean_oct_apr_mm']=rainmap.get(rec['season'],{}).get('mean_oct_apr_mm_where_7_months')
rainvals=np.array([r['chirps_mean_oct_apr_mm'] for r in records if r.get('chirps_mean_oct_apr_mm') is not None],dtype='float64')
if rainvals.size:
 rmean=float(rainvals.mean()); rstd=float(rainvals.std(ddof=0))
 for rec in records:
  v=rec.get('chirps_mean_oct_apr_mm')
  rec['chirps_anomaly_mm']=(float(v-rmean) if v is not None else None)
  rec['chirps_zscore']=(float((v-rmean)/rstd) if v is not None and rstd>0 else None)
df=pd.DataFrame(records); df.to_csv(ROOT/'outputs/reports/national_winter_metrics.csv',index=False)
(ROOT/'outputs/reports/national_winter_metrics.json').write_text(json.dumps(records,indent=2),encoding='utf-8')
print('NATIONAL_METRICS_SAVED',len(records),flush=True)
if 'chirps_mean_oct_apr_mm' in df:
 paired=df[['ndvi_mean','chirps_mean_oct_apr_mm']].dropna()
 if len(paired)>=3:
  association={'n_seasons':len(paired),'pearson_r':float(paired.corr(method='pearson').iloc[0,1]),'spearman_rho':float(paired.corr(method='spearman').iloc[0,1]),'interpretation':'Descriptive seasonal association only; not causal.'}
  (ROOT/'outputs/reports/vegetation_rainfall_association.json').write_text(json.dumps(association,indent=2),encoding='utf-8')
  print('ASSOCIATION',association,flush=True)
if len(df):
 fig,ax=plt.subplots(figsize=(12,5.5))
 ax.plot(df.season,df.ndvi_mean,marker='o',linewidth=2.2,label='Mean winter NDVI')
 ax.set_ylabel('Mean NDVI'); ax.set_xlabel('Winter season'); ax.tick_params(axis='x',rotation=35); ax.grid(alpha=.25)
 ax2=ax.twinx()
 if 'chirps_mean_oct_apr_mm' in df and df.chirps_mean_oct_apr_mm.notna().any():
  ax2.bar(df.season,df.chirps_mean_oct_apr_mm,alpha=.18); ax2.set_ylabel('CHIRPS rainfall (mm)')
 fig.suptitle('Syria winter vegetation signal and rainfall context',fontweight='bold')
 fig.tight_layout(); fig.savefig(ROOT/'outputs/figures/syria_winter_vegetation_rainfall.png',dpi=220,bbox_inches='tight'); plt.close(fig)
print('DONE')

