from __future__ import annotations
import math,re
from pathlib import Path
import numpy as np
import pandas as pd
import requests
import rasterio
import planetary_computer as pc
ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'outputs'/'reports'
points=(pd.read_csv(R/'chirps_nasa_power_merra2_point_month_comparison.csv')[['lon','lat']]
        .drop_duplicates().sort_values(['lat','lon']).reset_index(drop=True))
if len(points)!=76: raise ValueError(f'Expected 76 points, got {len(points)}')
points['tile_key']=points.apply(lambda r:(math.floor(r.lat),math.floor(r.lon)),axis=1)
needed=set(points.tile_key)
bbox=[float(points.lon.min())-.001,float(points.lat.min())-.001,float(points.lon.max())+.001,float(points.lat.max())+.001]
base='https://planetarycomputer.microsoft.com/api/stac/v1'
r=requests.post(base+'/search',json={'collections':['nasadem'],'bbox':bbox,'limit':500},timeout=90); r.raise_for_status()
by_key={}
for item in r.json()['features']:
 m=re.search(r'_n(\d{2})e(\d{3})$',item['id'].lower())
 if m:
  key=(int(m.group(1)),int(m.group(2)))
  if key in needed: by_key[key]=item
missing=sorted(needed-set(by_key))
if missing: raise RuntimeError(f'NASADEM STAC tiles missing: {missing}')
rows=[]
with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.tif',GDAL_HTTP_MULTIRANGE='YES',GDAL_HTTP_TIMEOUT='30',GDAL_HTTP_MAX_RETRY='3'):
 for key in sorted(needed):
  item=by_key[key]; href=item['assets']['elevation']['href']; signed=pc.sign_url(href)
  group=points[points.tile_key==key]
  with rasterio.open('/vsicurl/'+signed) as ds:
   if ds.crs.to_epsg()!=4326 or ds.width!=3601 or ds.height!=3601: raise RuntimeError(f'Unexpected NASADEM grid {item["id"]}: {ds.width}x{ds.height}')
   samples=list(ds.sample(list(zip(group.lon.astype(float),group.lat.astype(float))),masked=True))
   for (_,p),sample in zip(group.iterrows(),samples):
    if np.ma.is_masked(sample[0]) or int(sample[0])==int(ds.nodata): raise RuntimeError(f'NASADEM nodata at {p.lon},{p.lat}')
    v=float(sample[0])
    if not np.isfinite(v) or v < -500 or v>9000: raise RuntimeError(f'Invalid NASADEM value {v}')
    row,col=ds.index(float(p.lon),float(p.lat))
    rows.append({'lon':float(p.lon),'lat':float(p.lat),'nasadem_elevation_m':v,'tile_id':item['id'],'tile_key':f'n{key[0]:02d}e{key[1]:03d}','pixel_row':int(row),'pixel_col':int(col),'native_resolution_m':30,'sampling':'containing 1-arcsecond grid cell; no interpolation','collection':'nasadem','asset':'elevation'})
  print('OK',item['id'],len(group),flush=True)
out=pd.DataFrame(rows).sort_values(['lat','lon']).reset_index(drop=True)
if len(out)!=76 or out[['lon','lat']].drop_duplicates().shape[0]!=76: raise RuntimeError('NASADEM sample panel incomplete')
out.to_csv(R/'three_product_sample_nasadem_elevation.csv',index=False)
summary=pd.DataFrame([{'sample_locations':len(out),'covered_locations':int(out.nasadem_elevation_m.notna().sum()),'coverage_pct':100.0,'unique_tiles':out.tile_id.nunique(),'elevation_min_m':out.nasadem_elevation_m.min(),'elevation_median_m':out.nasadem_elevation_m.median(),'elevation_max_m':out.nasadem_elevation_m.max(),'source':'NASADEM HGT v001 via Microsoft Planetary Computer STAC','collection':'nasadem','stac_api':base,'access_date':'2026-11-29','sampling':'one native 1-arcsecond pixel containing each point; no interpolation','vertical_datum_note':'NASADEM merged heights are referenced to EGM96; Copernicus DEM GLO-30 is referenced to EGM2008. No vertical datum transformation applied.'}])
summary.to_csv(R/'three_product_sample_nasadem_coverage_summary.csv',index=False)
print('SUMMARY',summary.to_dict(orient='records')[0],flush=True)
