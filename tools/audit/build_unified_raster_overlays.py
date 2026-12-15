from pathlib import Path
import numpy as np, pandas as pd, json, hashlib
from PIL import Image
from matplotlib import colormaps
from rasterio.merge import merge
from rasterio.warp import calculate_default_transform, reproject, Resampling, transform_bounds
from rasterio.enums import Resampling as R
import rasterio
root=Path('.')
out=Path('web/assets/unified/rasters'); (out/'ndvi').mkdir(parents=True,exist_ok=True); (out/'chirps').mkdir(parents=True,exist_ok=True)
manifest={'version':1,'sources':{},'ndvi':{},'chirps_monthly':{},'notes':[]}
def rgba(values,valid,cmap_name,vmin,vmax):
 cm=colormaps[cmap_name]; z=np.clip((values-vmin)/(vmax-vmin),0,1); pix=(cm(z)*255).astype('uint8'); pix[...,3]=np.where(valid,205,0).astype('uint8'); return Image.fromarray(pix,'RGBA')
# MODIS seasonal rasters: mosaic native tiles, reproject only for web display, QA mask from VALID_COUNT.
for f in sorted((root/'data/processed/modis_codab_winter').glob('NDVI_*_h20v5.tif')):
 season=f.name.split('_')[1]; files=[root/'data/processed/modis_codab_winter'/f'NDVI_{season}_h20v5.tif',root/'data/processed/modis_codab_winter'/f'NDVI_{season}_h21v5.tif']
 counts=[root/'data/processed/modis_codab_winter'/f'VALID_COUNT_{season}_h20v5.tif',root/'data/processed/modis_codab_winter'/f'VALID_COUNT_{season}_h21v5.tif']
 with rasterio.open(files[0]) as a, rasterio.open(files[1]) as b:
  src,trans=merge([a,b],nodata=-9999); crs=a.crs
 with rasterio.open(counts[0]) as a, rasterio.open(counts[1]) as b:
  cnt,ct=merge([a,b],nodata=0)
 valid=(src[0]!=-9999)&(cnt[0]>=1)&np.isfinite(src[0]);
 # Convert sinusoidal MODIS grid to geographic image bounds.
 left,bottom,right,top=transform_bounds(crs,'EPSG:4326',trans.c,trans.f+trans.e*src.shape[1],trans.c+trans.a*src.shape[2],trans.f,densify_pts=21)
 width=1000; height=max(1,int(width*(top-bottom)/(right-left))); height=min(height,1000)
 dst=np.full((height,width),-9999,dtype='float32'); dtrans=rasterio.transform.from_bounds(left,bottom,right,top,width,height)
 reproject(src[0],dst,src_transform=trans,src_crs=crs,dst_transform=dtrans,dst_crs='EPSG:4326',src_nodata=-9999,dst_nodata=-9999,resampling=Resampling.bilinear)
 # QA transparency separately resampled nearest.
 q=np.zeros((height,width),dtype='uint16'); reproject(cnt[0],q,src_transform=trans,src_crs=crs,dst_transform=dtrans,dst_crs='EPSG:4326',src_nodata=0,dst_nodata=0,resampling=Resampling.nearest)
 ok=(dst!=-9999)&(q>=1)&np.isfinite(dst); img=rgba(dst,ok,'YlGn',0,1); name=f'ndvi_{season}.png'; img.save(out/'ndvi'/name,optimize=True)
 manifest['ndvi'][season]={'url':f'assets/unified/rasters/ndvi/{name}','bounds':[[bottom,left],[top,right]],'qa':'VALID_COUNT >= 1; transparent otherwise','display':'MODIS winter median NDVI; bilinear display reprojection'}
# CHIRPS daily array -> calendar-month mean rainfall totals on the original 0.05-degree grid.
base=root/'data/external/chirps_v3_daily_rnl_syria'; meta=json.loads((base/'metadata.json').read_text(encoding='utf-8-sig'))
cells=pd.read_csv(base/'grid_cells.csv'); dates=pd.read_csv(base/'daily_dates.csv'); arr=np.load(base/'daily_precipitation_mm.npy',mmap_mode='r')
rows=cells.raster_row.to_numpy(int); cols=cells.raster_col.to_numpy(int); r0,r1=rows.min(),rows.max(); c0,c1=cols.min(),cols.max(); h=r1-r0+1; w=c1-c0+1
lon=cells.longitude.to_numpy(float); lat=cells.latitude.to_numpy(float); left=lon.min()-.025; right=lon.max()+.025; bottom=lat.min()-.025; top=lat.max()+.025
manifest['chirps_monthly']['bounds']=[[bottom,left],[top,right]]
# dates csv schema varies only in column names; inspect canonical date field.
datecol=next(c for c in dates.columns if 'date' in c.lower()); dt=pd.to_datetime(dates[datecol]);
for ym in sorted(dt.dt.to_period('M').astype(str).unique()):
 ix=np.where(dt.dt.to_period('M').astype(str).to_numpy()==ym)[0]
 if not len(ix): continue
 vals=np.asarray(arr[ix,:],dtype='float32').sum(axis=0)
 grid=np.full((h,w),np.nan,dtype='float32'); grid[rows-r0,cols-c0]=vals
 valid=np.isfinite(grid); img=rgba(np.nan_to_num(grid,nan=0),valid,'Blues',0,60); name=f'chirps_month_{ym}.png'; img.save(out/'chirps'/name,optimize=True)
 manifest['chirps_monthly'][ym]=f'assets/unified/rasters/chirps/{name}'
# Seasonal CHIRPS totals use each October-April wet season (not calendar years).
season_labels=sorted({f'{d.year if d.month>=10 else d.year-1}-{(d.year if d.month>=10 else d.year-1)+1}' for d in dt})
for season in season_labels:
 sy=int(season[:4]); keep=np.array([(d.year==sy and d.month>=10) or (d.year==sy+1 and d.month<=4) for d in dt]); ix=np.where(keep)[0]
 if not len(ix): continue
 vals=np.asarray(arr[ix,:],dtype='float32').sum(axis=0); grid=np.full((h,w),np.nan,dtype='float32'); grid[rows-r0,cols-c0]=vals
 img=rgba(np.nan_to_num(grid,nan=0),np.isfinite(grid),'Blues',0,300); name=f'chirps_season_{season}.png'; img.save(out/'chirps'/name,optimize=True)
 manifest.setdefault('chirps_seasonal',{})[season]={'url':f'assets/unified/rasters/chirps/{name}','bounds':manifest['chirps_monthly']['bounds'],'display':'CHIRPS daily RNL wet-season total; 0-300 mm display stretch'}
manifest['sources']={'modis_ndvi':'data/processed/modis_codab_winter/ (48 seasonal tiles + 48 VALID_COUNT rasters)','chirps':'data/external/chirps_v3_daily_rnl_syria/daily_precipitation_mm.npy + daily_dates.csv + grid_cells.csv'}
manifest['notes']=['CHIRPS monthly values are sums of daily RNL estimates for each calendar month; daily timing is ERA5-based disaggregation, not independent daily gauge observations.','CHIRPS image uses 0.05-degree grid cells only; transparent outside Syria grid-cell mask.','MODIS NDVI is native winter-season median; display reprojection is bilinear and transparency uses VALID_COUNT >= 1.','Governorate selection filters analytical summaries and highlights boundaries; raster itself remains one national coverage layer.']
path=out/'manifest.json'; path.write_text(json.dumps(manifest,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
print('NDVI layers',len(manifest['ndvi']),'CHIRPS months',len(manifest['chirps_monthly']))
print('Output MB',round(sum(x.stat().st_size for x in out.rglob('*') if x.is_file())/1e6,2),'manifest',path.stat().st_size)

# SHA-256 inventory for derived overlays and direct input files.
import hashlib, csv
checks=[]
for f in sorted(out.rglob('*.png')):
 checks.append(('web_overlay',str(f).replace('\\','/'),hashlib.sha256(f.read_bytes()).hexdigest(),f.stat().st_size))
for f in [base/'daily_precipitation_mm.npy',base/'daily_dates.csv',base/'grid_cells.csv']+sorted((root/'data/processed/modis_codab_winter').glob('*.tif')):
 checks.append(('source',str(f).replace('\\','/'),hashlib.sha256(f.read_bytes()).hexdigest(),f.stat().st_size))
with (out/'checksums.csv').open('w',newline='',encoding='utf-8') as fp:
 writer=csv.writer(fp); writer.writerow(['role','path','sha256','bytes']); writer.writerows(checks)
