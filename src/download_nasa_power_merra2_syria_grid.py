from pathlib import Path
import json,time,calendar,requests,numpy as np,pandas as pd,rasterio
from concurrent.futures import ThreadPoolExecutor,as_completed
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
CH=Path('data/processed/chirps_codab_monthly'); CACHE=Path('data/external/nasa_power_merra2_monthly_syria'); CACHE.mkdir(parents=True,exist_ok=True)
files=sorted(CH.glob('CHIRPS_*.tif'))
with rasterio.open(files[-1]) as ds:
    # Regular half-degree coordinate lattice over Syria's CHIRPS raster extent.
    xs=np.arange(35.0,42.51,.5); ys=np.arange(32.0,37.51,.5)
    pts=[]
    for lat in ys:
      for lon in xs:
        try: v=next(ds.sample([(float(lon),float(lat))]))[0]
        except Exception: continue
        if np.isfinite(v) and (ds.nodata is None or v!=ds.nodata): pts.append((round(float(lon),3),round(float(lat),3)))
print('Selected POWER query points',len(pts),flush=True)
def fetch(pt):
    lon,lat=pt; key=f'{lat:.2f}_{lon:.2f}'; dest=CACHE/f'{key}.json'
    if dest.exists():
        try:
            j=json.loads(dest.read_text(encoding='utf-8'))
            if len(j.get('properties',{}).get('parameter',{}).get('PRECTOTCORR',{}))>=300:return key,'cached',len(j['properties']['parameter']['PRECTOTCORR'])
        except Exception: pass
    u='https://power.larc.nasa.gov/api/temporal/monthly/point'
    params={'parameters':'PRECTOTCORR','community':'AG','longitude':lon,'latitude':lat,'start':'2001','end':'2025','format':'JSON'}
    s=requests.Session(); s.mount('https://',HTTPAdapter(max_retries=Retry(total=4,backoff_factor=1,status_forcelist=[429,500,502,503,504],allowed_methods=['GET'])))
    for attempt in range(4):
      try:
        r=s.get(u,params=params,timeout=(15,90)); r.raise_for_status(); j=r.json()
        vals=j.get('properties',{}).get('parameter',{}).get('PRECTOTCORR',{})
        if len(vals)<300: raise ValueError(f'incomplete months {len(vals)}')
        tmp=dest.with_suffix('.tmp'); tmp.write_text(json.dumps(j),encoding='utf-8'); tmp.replace(dest)
        return key,'downloaded',len(vals)
      except Exception as e:
        if attempt==3:return key,'ERROR '+str(e)[:180],0
        time.sleep(2**attempt)
with ThreadPoolExecutor(max_workers=4) as ex:
    futs=[ex.submit(fetch,p) for p in pts]
    for i,f in enumerate(as_completed(futs),1):
      r=f.result();
      if i%10==0 or r[1].startswith('ERROR'): print(i,'/',len(pts),r,flush=True)
# Assemble a point-month panel; POWER values are monthly mean mm/day, convert to monthly accumulation.
rows=[]
for lon,lat in pts:
    key=f'{lat:.2f}_{lon:.2f}'; f=CACHE/f'{key}.json'
    if not f.exists(): continue
    j=json.loads(f.read_text(encoding='utf-8')); p=j['properties']['parameter']['PRECTOTCORR']; fill=j.get('header',{}).get('fill_value',-999)
    for ym,rate in p.items():
      if len(ym)!=6 or int(ym[4:])>12: continue
      y,m=int(ym[:4]),int(ym[4:]); rate=float(rate)
      if y<2001 or y>2025 or rate==fill or rate<0: continue
      rows.append({'lon':lon,'lat':lat,'month':f'{y:04d}-{m:02d}','power_precip_mm_day':rate,'power_precip_mm':rate*calendar.monthrange(y,m)[1],'power_source':'MERRA2'})
out=Path('outputs/reports'); out.mkdir(exist_ok=True)
pd.DataFrame(rows).to_csv(out/'nasa_power_merra2_monthly_syria_grid.csv',index=False)
print('POINTS',len(pts),'downloaded/cached',len(list(CACHE.glob('*.json'))),'records',len(rows),'unique months',len(set(x['month'] for x in rows)),flush=True)
