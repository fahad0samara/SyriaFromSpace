from pathlib import Path
import numpy as np, pandas as pd, geopandas as gpd, planetary_computer, rasterio
from rasterio.mask import raster_geometry_mask
from pystac_client import Client
from shapely.geometry import box
ROOT=Path.cwd(); OUT=ROOT/'outputs/reports/modis_lst_divergence_pilot.csv'
TARGET=['Damascus','Rural Damascus','Deir-ez-Zor','Quneitra','Tartous']
SEASONS=[(2017,'2017-10-01','2018-04-30'),(2002,'2002-10-01','2003-04-30')]
bound=gpd.read_file(ROOT/'data/external/hdx_cod_ab_syr/syr_admin1.geojson')
cat=Client.open('https://planetarycomputer.microsoft.com/api/stac/v1'); rows=[]
for season,start,end in SEASONS:
 items=list(cat.search(collections=['modis-11A2-061'],bbox=[35.5,32.3,42.4,37.4],datetime=f'{start}/{end}',limit=1000).items())
 items=sorted([i for i in items if i.id.startswith('MOD11A2.') and i.properties.get('platform')=='terra'],key=lambda i:(i.properties.get('start_datetime',''),i.id))
 stats={n:{'day':[],'night':[],'dobs':0,'nobs':0,'inside':0,'dates':set(),'dqa':0,'nqa':0} for n in TARGET}
 print('SEASON_START',season,'ITEMS',len(items),flush=True)
 for ix,item in enumerate(items,1):
  si=planetary_computer.sign(item)
  with rasterio.open(si.assets['LST_Day_1km'].href) as d, rasterio.open(si.assets['QC_Day'].href) as qd, rasterio.open(si.assets['LST_Night_1km'].href) as n, rasterio.open(si.assets['QC_Night'].href) as qn:
   geoms=bound[bound.adm1_name.isin(TARGET)].to_crs(d.crs)
   for _,r in geoms.iterrows():
    if not r.geometry.intersects(box(*d.bounds)): continue
    try: geom_mask, transform, window=raster_geometry_mask(d,[r.geometry],crop=True)
    except ValueError: continue
    if window is None: continue
    inside=~geom_mask
    dv=d.read(1,window=window); dq=qd.read(1,window=window); nv=n.read(1,window=window); nq=qn.read(1,window=window)
    # QC rasters have metadata nodata=0, but zero is the valid highest-quality bit pattern. Read raw bytes.
    gd=inside&(dv>0)&((dq&3)==0)&(((dq>>2)&3)==0)&(((dq>>4)&3)<=1)&(((dq>>6)&3)<=1)
    gn=inside&(nv>0)&((nq&3)==0)&(((nq>>2)&3)==0)&(((nq>>4)&3)<=1)&(((nq>>6)&3)<=1)
    s=stats[r.adm1_name]; s['inside']+=int(inside.sum()); s['dobs']+=int(gd.sum()); s['nobs']+=int(gn.sum())
    s['dqa']+=int((inside&((dq&3)==0)&(((dq>>2)&3)==0)&(((dq>>4)&3)<=1)&(((dq>>6)&3)<=1)).sum())
    s['nqa']+=int((inside&((nq&3)==0)&(((nq>>2)&3)==0)&(((nq>>4)&3)<=1)&(((nq>>6)&3)<=1)).sum())
    if gd.any(): s['day'].append(float(np.mean(dv[gd])*.02-273.15))
    if gn.any(): s['night'].append(float(np.mean(nv[gn])*.02-273.15))
    s['dates'].add(item.properties.get('start_datetime','')[:10])
  if ix%18==0: print('PROGRESS',season,ix,'/',len(items),flush=True)
 for name,s in stats.items():
  rows.append({'winter_season':f'{season}-{str(season+1)[-2:]}','adm1_name':name,'terra_lst_day_mean_c':np.mean(s['day']) if s['day'] else np.nan,'terra_lst_night_mean_c':np.mean(s['night']) if s['night'] else np.nan,'composite_count':len(s['dates']),'day_composite_count':len(s['day']),'night_composite_count':len(s['night']),'valid_day_pixel_observations':s['dobs'],'valid_night_pixel_observations':s['nobs'],'inside_pixel_observations':s['inside'],'day_valid_share_pct':100*s['dobs']/s['inside'] if s['inside'] else np.nan,'night_valid_share_pct':100*s['nobs']/s['inside'] if s['inside'] else np.nan,'qa_zero_day_observations':s['dqa'],'qa_zero_night_observations':s['nqa']})
 print('SEASON_DONE',season,flush=True)
df=pd.DataFrame(rows); df.to_csv(OUT,index=False,float_format='%.4f'); print('RESULT',df.to_string(index=False),flush=True)
