from pathlib import Path
import numpy as np, pandas as pd, geopandas as gpd, planetary_computer, rasterio
from rasterio.mask import raster_geometry_mask
from pystac_client import Client
from shapely.geometry import box

ROOT=Path.cwd(); OUT=ROOT/'outputs/reports/modis_lst_divergence_pilot_v2.csv'
TARGET=['Damascus','Rural Damascus','Deir-ez-Zor','Quneitra','Tartous']
SEASONS=[(2017,'2017-10-01','2018-04-30'),(2002,'2002-10-01','2003-04-30')]

def qa_accept(q):
    q=np.asarray(q,dtype=np.uint8)
    return ((q&3)==0)&(((q>>2)&3)==0)&(((q>>4)&3)<=1)&(((q>>6)&3)<=1)

assert np.array_equal(qa_accept(np.array([0,16,64,80,1,4,32,128,255],dtype=np.uint8)),[1,1,1,1,0,0,0,0,0])
assert bool(qa_accept(np.array([0],dtype=np.uint8))[0])
print('QA_UNIT_TEST_PASS',flush=True)

bound=gpd.read_file(ROOT/'data/external/hdx_cod_ab_syr/syr_admin1.geojson')
cat=Client.open('https://planetarycomputer.microsoft.com/api/stac/v1')
rows=[]
for season,start,end in SEASONS:
    items=list(cat.search(collections=['modis-11A2-061'],bbox=[35.5,32.3,42.4,37.4],datetime=f'{start}/{end}',limit=1000).items())
    items=sorted([i for i in items if i.id.startswith('MOD11A2.') and i.properties.get('platform')=='terra'],key=lambda i:(i.properties.get('start_datetime',''),i.id))
    if len(items)!=54: raise RuntimeError(f'Expected 54 Terra tile-items, got {len(items)}')
    stats={name:{} for name in TARGET}
    print('SEASON_START',season,'ITEMS',len(items),flush=True)
    for ix,item in enumerate(items,1):
        date=item.properties.get('start_datetime','')[:10]
        if not date: raise RuntimeError('Missing date '+item.id)
        si=planetary_computer.sign(item)
        with rasterio.open(si.assets['LST_Day_1km'].href) as d, rasterio.open(si.assets['QC_Day'].href) as qd, rasterio.open(si.assets['LST_Night_1km'].href) as n, rasterio.open(si.assets['QC_Night'].href) as qn:
            ref=(d.crs,d.transform,d.width,d.height)
            for label,ds in [('QC_Day',qd),('LST_Night',n),('QC_Night',qn)]:
                if (ds.crs,ds.transform,ds.width,ds.height)!=ref: raise RuntimeError(f'Grid mismatch {item.id} {label}')
            geoms=bound[bound.adm1_name.isin(TARGET)].to_crs(d.crs)
            for _,r in geoms.iterrows():
                if not r.geometry.intersects(box(*d.bounds)): continue
                try: gm,_,win=raster_geometry_mask(d,[r.geometry],crop=True)
                except ValueError: continue
                inside=~gm
                if not inside.any(): continue
                dv=d.read(1,window=win,masked=False); dq=qd.read(1,window=win,masked=False)
                nv=n.read(1,window=win,masked=False); nq=qn.read(1,window=win,masked=False)
                if not (dv.shape==dq.shape==nv.shape==nq.shape==inside.shape): raise RuntimeError('Window shape mismatch')
                dvalid=inside&(dv>=7500); nvalid=inside&(nv>=7500)
                dgood=dvalid&qa_accept(dq); ngood=nvalid&qa_accept(nq)
                e=stats[r.adm1_name].setdefault(date,dict(di=0,dv=0,dg=0,ds=0.,dn=0,ni=0,nv=0,ng=0,ns=0.,nn=0))
                e['di']+=int(inside.sum()); e['dv']+=int(dvalid.sum()); e['dg']+=int(dgood.sum())
                e['ni']+=int(inside.sum()); e['nv']+=int(nvalid.sum()); e['ng']+=int(ngood.sum())
                if dgood.any(): e['ds']+=float(dv[dgood].astype('float64').sum()); e['dn']+=int(dgood.sum())
                if ngood.any(): e['ns']+=float(nv[ngood].astype('float64').sum()); e['nn']+=int(ngood.sum())
        if ix%18==0: print('PROGRESS',season,ix,'/',len(items),flush=True)
    label=f'{season}-{str(season+1)[-2:]}'
    for name in TARGET:
        entries=stats[name]; dm=[]; nm=[]; di=dv=dg=ni=nv=ng=0
        for date,e in sorted(entries.items()):
            di+=e['di']; dv+=e['dv']; dg+=e['dg']; ni+=e['ni']; nv+=e['nv']; ng+=e['ng']
            if e['dn']: dm.append(e['ds']/e['dn']*.02-273.15)
            if e['nn']: nm.append(e['ns']/e['nn']*.02-273.15)
        rows.append(dict(winter_season=label,adm1_name=name,composite_dates_available=len(entries),
            day_composite_dates_valid=len(dm),night_composite_dates_valid=len(nm),
            terra_lst_day_mean_c=np.mean(dm) if dm else np.nan,terra_lst_day_median_composite_c=np.median(dm) if dm else np.nan,
            terra_lst_night_mean_c=np.mean(nm) if nm else np.nan,terra_lst_night_median_composite_c=np.median(nm) if nm else np.nan,
            day_inside_pixel_observations=di,day_valid_lst_pixel_observations=dv,day_qa_accepted_pixel_observations=dg,
            day_lst_availability_pct=100*dv/di if di else np.nan,day_qa_acceptance_pct_of_valid_lst=100*dg/dv if dv else np.nan,
            night_inside_pixel_observations=ni,night_valid_lst_pixel_observations=nv,night_qa_accepted_pixel_observations=ng,
            night_lst_availability_pct=100*nv/ni if ni else np.nan,night_qa_acceptance_pct_of_valid_lst=100*ng/nv if nv else np.nan))
    print('SEASON_DONE',season,flush=True)
df=pd.DataFrame(rows); OUT.parent.mkdir(parents=True,exist_ok=True); df.to_csv(OUT,index=False,float_format='%.4f')
print('RESULT',df.to_string(index=False),flush=True); print('OUTPUT',OUT,'ROWS',len(df),flush=True)
