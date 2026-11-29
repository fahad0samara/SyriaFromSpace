from __future__ import annotations
import json, math, re
from pathlib import Path
import numpy as np
import pandas as pd
import requests
import rasterio
import planetary_computer as pc

ROOT=Path(__file__).resolve().parents[1]
REPORTS=ROOT/'outputs'/'reports'
POINTS_FILE=REPORTS/'chirps_nasa_power_merra2_point_month_comparison.csv'
OUT=REPORTS/'three_product_sample_copdem_glo30_elevation.csv'
SUMMARY=REPORTS/'three_product_sample_copdem_glo30_coverage_summary.csv'
STAC='https://planetarycomputer.microsoft.com/api/stac/v1'
COLLECTION='cop-dem-glo-30'

points=(pd.read_csv(POINTS_FILE)[['lon','lat']].drop_duplicates()
        .sort_values(['lat','lon']).reset_index(drop=True))
if len(points)!=76:
    raise ValueError(f'Expected 76 unique sample points, found {len(points)}')
points['tile_key']=points.apply(lambda r:(math.ceil(r.lat)-1,math.floor(r.lon)),axis=1)
needed=set(points.tile_key)
bbox=[float(points.lon.min())-0.001,float(points.lat.min())-0.001,
      float(points.lon.max())+0.001,float(points.lat.max())+0.001]
response=requests.post(f'{STAC}/search',json={'collections':[COLLECTION],'bbox':bbox,'limit':500},timeout=90)
response.raise_for_status()
items=response.json()['features']
item_by_key={}
for item in items:
    props=item.get('properties',{})
    transform=props.get('proj:transform')
    if not transform: continue
    # Parse official one-degree tile key from the STAC item identifier.
    import re
    match=re.search(r'_N(\d{2})_00_E(\d{3})_00_DEM$',item['id'])
    if not match: continue
    key=(int(match.group(1)),int(match.group(2)))
    if key in needed:
        item_by_key[key]=item
missing=sorted(needed-set(item_by_key))
if missing:
    raise RuntimeError(f'STAC does not cover required tiles: {missing}')

rows=[]
with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',
                  CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.tif',
                  GDAL_HTTP_MULTIRANGE='YES',GDAL_HTTP_MAX_RETRY='3',
                  GDAL_HTTP_RETRY_DELAY='1'):
    for key in sorted(needed):
        item=item_by_key[key]
        href=item['assets']['data']['href']
        signed=pc.sign_url(href)
        group=points[points.tile_key==key]
        with rasterio.open('/vsicurl/'+signed) as ds:
            if ds.crs.to_epsg()!=4326 or ds.width!=3600 or ds.height!=3600:
                raise RuntimeError(f'Unexpected raster grid for {item["id"]}: {ds.crs} {ds.width}x{ds.height}')
            coords=list(zip(group.lon.astype(float),group.lat.astype(float)))
            samples=list(ds.sample(coords,masked=True))
            for (idx,p),sample in zip(group.iterrows(),samples):
                if np.ma.is_masked(sample[0]):
                    raise RuntimeError(f'Nodata DSM value at {p.lon},{p.lat}; tile {item["id"]}')
                value=float(sample[0])
                if not np.isfinite(value) or value < -500 or value > 9000:
                    raise RuntimeError(f'Invalid DSM value at {p.lon},{p.lat}: {sample}')
                row,col=ds.index(float(p.lon),float(p.lat))
                rows.append({'lon':float(p.lon),'lat':float(p.lat),
                    'copdem_glo30_dsm_elevation_m':value,'tile_id':item['id'],
                    'tile_key':f'N{key[0]:02d}_E{key[1]:03d}',
                    'pixel_row':int(row),'pixel_col':int(col),
                    'native_resolution_m':30,'sampling':'containing 1-arcsecond grid cell; no interpolation',
                    'collection':COLLECTION,'stac_item_datetime':item['properties'].get('datetime')})
        print(f'OK {item["id"]}: {len(group)} point(s)')

out=pd.DataFrame(rows).sort_values(['lat','lon']).reset_index(drop=True)
if len(out)!=76 or out[['lon','lat']].drop_duplicates().shape[0]!=76:
    raise RuntimeError(f'Output point count/uniqueness failure: {len(out)}')
out.to_csv(OUT,index=False)
summary=pd.DataFrame([{
    'sample_locations':len(out),'covered_locations':int(out.copdem_glo30_dsm_elevation_m.notna().sum()),
    'coverage_pct':100.0,'unique_dem_tiles':out.tile_id.nunique(),
    'elevation_min_m':out.copdem_glo30_dsm_elevation_m.min(),
    'elevation_median_m':out.copdem_glo30_dsm_elevation_m.median(),
    'elevation_max_m':out.copdem_glo30_dsm_elevation_m.max(),
    'source':'Copernicus DEM GLO-30 via Microsoft Planetary Computer STAC',
    'collection':COLLECTION,'stac_api':STAC,'access_date':'2026-11-29',
    'sampling':'one native 1-arcsecond pixel containing each sample coordinate; no interpolation',
    'surface_type':'DSM (includes vegetation/buildings; not bare-earth DTM)',
    'raw_tiles_downloaded':'No; cloud-optimized GeoTIFF range reads only',
}])
summary.to_csv(SUMMARY,index=False)
print('RESULT',summary.to_dict(orient='records')[0])
