import requests, rasterio, numpy as np, pandas as pd, os, hashlib, json, time
from pathlib import Path
from rasterio.warp import reproject,Resampling
from rasterio.windows import from_bounds
root=Path('data/external/chirps_v3_diagnostics/fillmaps/full_series'); root.mkdir(parents=True,exist_ok=True)
base='https://data.chc.ucsb.edu/products/CHIRPS/v3.0/diagnostics/fillmaps/monthly/'
chirps_dir=Path('data/processed/chirps_codab_monthly'); months=[]
for f in sorted(chirps_dir.glob('*.tif')):
 name=f.name
 import re
 m=re.search(r'(\d{4})-(\d{2})',name)
 if m: months.append((m.group(1),m.group(2),f))
months=months[:]
rows=[]; manifest=[]; errors=[]
for i,(y,m,cpath) in enumerate(months,1):
 mo=f'{y}.{m}'; fp=root/f'era5-fill.mask.{mo}.tif'
 try:
  if not fp.exists():
   r=requests.get(base+fp.name,timeout=90); r.raise_for_status(); fp.write_bytes(r.content)
  sha=hashlib.sha256(fp.read_bytes()).hexdigest(); manifest.append({'file':fp.name,'sha256':sha,'bytes':fp.stat().st_size})
  with rasterio.open(cpath) as c, rasterio.open(fp) as f:
   a=c.read(1); valid=(a!=c.nodata)&np.isfinite(a)
   fm=f.read(1,window=from_bounds(*c.bounds,transform=f.transform)); tf=f.window_transform(from_bounds(*c.bounds,transform=f.transform))
   aligned=np.zeros(a.shape,dtype='float32'); reproject(fm,aligned,src_transform=tf,src_crs=f.crs,dst_transform=c.transform,dst_crs=c.crs,resampling=Resampling.nearest)
   vals,counts=np.unique(aligned[valid],return_counts=True); distrib={str(v):int(n) for v,n in zip(vals,counts)}
   maxix=np.argmax(np.where(valid,a,-9999)); rr,cc=np.unravel_index(maxix,a.shape); nbh=aligned[max(0,rr-12):min(a.shape[0],rr+13),max(0,cc-12):min(a.shape[1],cc+13)]
   rows.append({'month':mo,'max_rain_mm':float(a[rr,cc]),'max_lon':float(c.xy(rr,cc)[0]),'max_lat':float(c.xy(rr,cc)[1]),'fillmask_at_max':float(aligned[rr,cc]),'mask_distribution':json.dumps(distrib),'mask_nonzero_pixels':int(np.count_nonzero(aligned[valid])),'valid_pixels':int(valid.sum()),'mask_nonzero_pct':float(np.count_nonzero(aligned[valid])/valid.sum()*100),'max_neighborhood_nonzero':int(np.count_nonzero(nbh))})
 except Exception as e: errors.append({'month':mo,'error':repr(e)})
 if i%12==0: print(f'progress {i}/{len(months)}; {len(rows)} complete; {len(errors)} errors',flush=True)
rep=Path('outputs/reports'); rep.mkdir(exist_ok=True)
pd.DataFrame(rows).to_csv(rep/'chirps_v3_fillmap_full_monthly.csv',index=False)
pd.DataFrame(manifest).to_csv(rep/'chirps_v3_fillmap_full_manifest.csv',index=False)
pd.DataFrame(errors).to_csv(rep/'chirps_v3_fillmap_full_errors.csv',index=False)
print('TOTAL',len(months),'processed',len(rows),'errors',len(errors),'months with mask nonzero',sum(x['mask_nonzero_pixels']>0 for x in rows))
print(pd.DataFrame(rows).sort_values('max_rain_mm',ascending=False).head(20).to_string(index=False))
