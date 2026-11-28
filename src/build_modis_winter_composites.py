"""Build pixel-QA-screened winter NDVI composites from MODIS MOD13Q1.061."""
import json, pathlib, datetime, collections
import numpy as np
import warnings
import rasterio
from rasterio.mask import mask
from rasterio.warp import transform_geom
from pystac_client import Client
import planetary_computer

ROOT=pathlib.Path(__file__).resolve().parents[1]
BOUNDARY=json.loads((ROOT/'data/external/syria_boundary.geojson').read_text(encoding='utf-8'))['features'][0]['geometry']
OUT=ROOT/'data/processed'/'modis_winter'; OUT.mkdir(parents=True,exist_ok=True)
REPORT=ROOT/'outputs/reports'/'modis_winter_processing.json'
cat=Client.open('https://planetarycomputer.microsoft.com/api/stac/v1')
print('Submitting one paginated MODIS search...',flush=True)
search=cat.search(collections=['modis-13Q1-061'],bbox=[35.0,32.0,43.0,38.0],datetime='2015-10-01/2025-04-30',limit=500)
items=list(search.items()); print('Catalogue records retrieved:',len(items),flush=True)
selected={}
for item in items:
 if not item.id.startswith('MOD13Q1.'): continue
 tile=(item.properties.get('modis:horizontal-tile'),item.properties.get('modis:vertical-tile'))
 if tile not in [(20,5),(21,5)]: continue
 start=item.properties.get('start_datetime')
 if not start: continue
 dt=datetime.datetime.fromisoformat(start.replace('Z','+00:00'))
 if dt.month not in [10,11,12,1,2,3,4]: continue
 season=f'{dt.year}-{dt.year+1}' if dt.month>=10 else f'{dt.year-1}-{dt.year}'
 if not ('2015-2016'<=season<='2024-2025'): continue
 key=(season,tile,dt.strftime('%Y-%m-%d'))
 old=selected.get(key)
 if old is None or item.properties.get('created','')>old.properties.get('created',''): selected[key]=item
groups=collections.defaultdict(list)
for (season,tile,day),item in selected.items(): groups[(season,tile)].append(item)
print('Selected Terra acquisitions:',len(selected),'groups:',len(groups),flush=True)
summary=[]
for (season,tile),group in sorted(groups.items()):
 group.sort(key=lambda x:x.properties.get('start_datetime',''))
 arrays=[]; profile=None; out_transform=None; out_crs=None
 for idx,item in enumerate(group,1):
  try:
   signed=planetary_computer.sign(item)
   with rasterio.open(signed.assets['250m_16_days_NDVI'].href) as ds:
    geom_proj=transform_geom('EPSG:4326',ds.crs,BOUNDARY,precision=2)
    nd,tr=mask(ds,[geom_proj],crop=True,nodata=-3000,filled=True)
    profile=ds.profile.copy(); out_transform=tr; out_crs=ds.crs
   with rasterio.open(signed.assets['250m_16_days_VI_Quality'].href) as ds:
    qa,_=mask(ds,[geom_proj],crop=True,nodata=65535,filled=True)
   raw=nd[0].astype('float32'); q=qa[0].astype('uint16')
   land_water=(q>>11)&7
   good=((q&3)==0)&np.isin(land_water,[1,2])&(((q>>14)&1)==0)&(((q>>15)&1)==0)&(raw>-2000)&(raw<=10000)&(raw!=-3000)
   arrays.append(np.where(good,raw*0.0001,np.nan).astype('float32'))
   print(season,'tile',tile,'obs',idx,'/',len(group),'date',item.properties.get('start_datetime','')[:10],'valid',int(good.sum()),flush=True)
  except Exception as e: print('SCENE_ERROR',item.id,repr(e),flush=True)
 if not arrays: continue
 stack=np.stack(arrays,axis=0)
 valid=np.isfinite(stack); count=valid.sum(axis=0).astype('uint16')
 with warnings.catch_warnings():
  warnings.simplefilter('ignore',RuntimeWarning)
  med=np.nanmedian(stack,axis=0).astype('float32')
 med[count==0]=np.nan
 p=profile.copy(); p.update(driver='GTiff',height=med.shape[0],width=med.shape[1],count=1,dtype='float32',nodata=-9999,transform=out_transform,crs=out_crs,compress='deflate',predictor=3,tiled=True)
 tag=f'h{tile[0]}v{tile[1]}'; nd_path=OUT/f'NDVI_{season}_{tag}.tif'
 with rasterio.open(nd_path,'w',**p) as dst:
  dst.write(np.where(np.isfinite(med),med,-9999).astype('float32'),1)
  dst.update_tags(product='MOD13Q1.061',season=season,tile=tag,qa_rule='DetailedQA: VI quality=0; land/water=land or coast; no snow/shadow',scale_factor='0.0001')
 cp=p.copy(); cp.update(dtype='uint16',nodata=0,predictor=2)
 c_path=OUT/f'VALID_COUNT_{season}_{tag}.tif'
 with rasterio.open(c_path,'w',**cp) as dst: dst.write(count,1)
 rec={'season':season,'tile':tag,'n_acquisitions':len(group),'n_processed':len(arrays),'valid_pixel_pct':round(100*float(np.isfinite(med).mean()),2),'median_valid_observations':float(np.median(count[count>0])) if np.any(count>0) else 0,'ndvi_file':str(nd_path.relative_to(ROOT)),'count_file':str(c_path.relative_to(ROOT))}
 summary.append(rec); print('GROUP_DONE',rec,flush=True)
REPORT.write_text(json.dumps(summary,indent=2),encoding='utf-8')
print('PROCESSING_COMPLETE groups',len(summary),flush=True)
