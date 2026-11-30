"""Sample Copernicus GLO-30 terrain at every CHIRPS Syria grid-cell centre.

Uses Microsoft Planetary Computer STAC COG assets and byte-range reads. The
analysis grid remains CHIRPS 0.05-degree; DEM elevation/slope are point samples
at the cell centres, not area-averaged terrain summaries.
"""
from __future__ import annotations
import math, re, sys, time
from pathlib import Path
import numpy as np
import pandas as pd
import requests
import rasterio
import planetary_computer as pc
from rasterio.windows import Window
from scipy.stats import spearmanr

ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'outputs'/'reports'
PANEL=R/'chirps_imerg_spatial_comparison_15months_full_syria.csv'
OUT=R/'chirps_syria_grid_copernicus_terrain.csv'
points=pd.read_csv(PANEL,usecols=['lon','lat'])[['lon','lat']].drop_duplicates().sort_values(['lat','lon']).reset_index(drop=True)
if len(points)!=7428: raise RuntimeError(f'Expected 7,428 unique CHIRPS grid cells; got {len(points)}')
BASE='https://planetarycomputer.microsoft.com/api/stac/v1'
bbox=[float(points.lon.min())-.01,float(points.lat.min())-.01,float(points.lon.max())+.01,float(points.lat.max())+.01]
resp=requests.post(BASE+'/search',json={'collections':['cop-dem-glo-30'],'bbox':bbox,'limit':500},timeout=120)
resp.raise_for_status()
pattern=re.compile(r'_N(\d{2})_00_E(\d{3})_00_DEM$',re.I)
tiles={}
for item in resp.json()['features']:
 m=pattern.search(item['id'])
 if m: tiles[(int(m.group(1)),int(m.group(2)))]=item
if not tiles: raise RuntimeError('STAC returned no Copernicus GLO-30 tiles')
print(f'STAC tiles intersecting query: {len(tiles)}',flush=True)
env=dict(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.tif',GDAL_HTTP_MULTIRANGE='YES',GDAL_HTTP_TIMEOUT='60',GDAL_HTTP_MAX_RETRY='4',GDAL_HTTP_RETRY_DELAY='2',GDAL_CACHEMAX=256)
from concurrent.futures import ThreadPoolExecutor, as_completed
from threading import Lock
progress_lock=Lock(); completed=0
# Each worker owns a single COG dataset handle. Grouping by source tile keeps
# nearby CHIRPS points together and lets GDAL's block cache reuse range reads.
failures=[]
groups={key: group.copy() for key,group in points.groupby(points.apply(lambda p:(math.ceil(float(p.lat))-1,math.floor(float(p.lon))),axis=1))}
# Build a stable tile->signed-asset mapping once, then sample tiles concurrently.
work=[]
for key,group in groups.items():
 if key not in tiles:
  for p in group.itertuples(index=False): failures.append({'lon':p.lon,'lat':p.lat,'tile_key':str(key),'error':'Missing STAC tile'})
 else: work.append((key,group,tiles[key]))

def process_tile(task):
 key,group,item=task; local=[]; errors=[]
 try:
  with rasterio.Env(**env):
   ds=rasterio.open('/vsicurl/'+pc.sign_url(item['assets']['data']['href']))
   try:
    if ds.crs.to_epsg()!=4326 or ds.width!=3600 or ds.height!=3600:
     raise RuntimeError(f'Unexpected CopDEM grid {key}: {ds.crs} {ds.width}x{ds.height}')
    px=abs(ds.transform.a); py=abs(ds.transform.e)
    for p in group.itertuples(index=False):
     lon,lat=float(p.lon),float(p.lat)
     try:
      row,col=ds.index(lon,lat)
      if row<1 or col<1 or row+1>=ds.height or col+1>=ds.width: raise RuntimeError('Cell centre lacks 3x3 neighbourhood within source tile')
      z0=ds.read(1,window=Window(col-1,row-1,3,3),masked=True).astype('float64')
      if np.ma.getmaskarray(z0).any(): raise RuntimeError('NoData in 3x3 neighbourhood')
      z=np.asarray(z0.filled(np.nan))
      if not np.isfinite(z).all(): raise RuntimeError('Non-finite elevation in 3x3')
      dx=px*111120*math.cos(math.radians(lat)); dy=py*111120
      dzdx=((z[0,2]+2*z[1,2]+z[2,2])-(z[0,0]+2*z[1,0]+z[2,0]))/(8*dx)
      dzdy=((z[2,0]+2*z[2,1]+z[2,2])-(z[0,0]+2*z[0,1]+z[0,2]))/(8*dy)
      center=float(z[1,1]); neigh=np.delete(z.flatten(),4)
      local.append({'lon':lon,'lat':lat,'elevation_m':center,
       'slope_horn_3x3_deg':math.degrees(math.atan(math.hypot(dzdx,dzdy))),
       'tri_riley_3x3_m':float(np.sqrt(np.sum((neigh-center)**2))),
       'local_roughness_sd_3x3_m':float(np.std(z)),
       'tpi_3x3_m':float(center-neigh.mean()),'tile_id':item['id'],
       'native_pixel_size_arcsec':1,
       'method':'Copernicus GLO-30 DSM; nearest native pixel at CHIRPS cell centre; Horn 3x3 slope; Riley 8-neighbour TRI; 3x3 population SD; centre minus 8-neighbour mean TPI',
       'surface_type':'DSM; EGM2008'})
     except Exception as e: errors.append({'lon':lon,'lat':lat,'tile_key':str(key),'error':str(e)})
   finally: ds.close()
 except Exception as e:
  for p in group.itertuples(index=False): errors.append({'lon':float(p.lon),'lat':float(p.lat),'tile_key':str(key),'error':f'tile open failed: {e}'})
 return local,errors,key,len(group)

rows=[]; failures=[]; tile_count=0
with ThreadPoolExecutor(max_workers=6) as pool:
 futures=[pool.submit(process_tile,x) for x in work]
 for future in as_completed(futures):
  local,errors,key,n=future.result(); rows.extend(local); failures.extend(errors); tile_count+=1
  with progress_lock:
   print(f'tiles {tile_count}/{len(work)}; sampled {len(rows)}/{len(points)} cells; failures={len(failures)}; latest={key}',flush=True)
frame=pd.DataFrame(rows).sort_values(['lat','lon']).reset_index(drop=True)
frame.to_csv(OUT,index=False)
if failures: pd.DataFrame(failures).to_csv(R/'chirps_syria_grid_copernicus_terrain_failures.csv',index=False)
print(f'COMPLETE: {len(frame)}/{len(points)} terrain samples; failures={len(failures)}; tiles_opened={tile_count}',flush=True)
if len(frame)!=len(points): raise RuntimeError(f'Terrain coverage incomplete: {len(frame)}/{len(points)}')
if frame[['elevation_m','slope_horn_3x3_deg']].isna().any().any(): raise RuntimeError('Missing terrain metrics')
# Cross-check the prior 712 western cells, allowing for the documented difference
# between merged-tile gradient sampling and native 3x3 Horn derivatives.
old=pd.read_csv(R/'chirps_terrain_all_grid_cells.csv')
check=old.merge(frame,on=['lon','lat'],suffixes=('_old','_new'),validate='one_to_one')
print('Prior western subset cross-check n=',len(check),
 'median abs elevation delta=',float((check.elevation_m_old-check.elevation_m_new).abs().median()),
 'median abs slope delta=',float((check.slope_deg-check.slope_horn_3x3_deg).abs().median()),flush=True)


