import json,re
from pathlib import Path
import numpy as np,rasterio
ROOT=Path(__file__).resolve().parents[1]
folder=ROOT/'data/processed/chirps_winter'; rows=[]
for p in sorted(folder.glob('CHIRPSv3_PPT_OctApr_*.tif')):
 season=p.stem.replace('CHIRPSv3_PPT_OctApr_','')
 with rasterio.open(p) as ds:
  a=ds.read(1).astype('float64'); tr=ds.transform; nd=ds.nodata
  valid=np.isfinite(a)
  if nd is not None: valid &= a!=nd
  rr=np.arange(a.shape[0]); lat=tr.f+(rr+.5)*tr.e
  weights=np.cos(np.deg2rad(lat))[:,None]*np.ones((1,a.shape[1]))
  wmean=float(np.sum(a[valid]*weights[valid])/np.sum(weights[valid]))
  vals=a[valid]
  rows.append({'season':season,'months_opened':7,'mean_oct_apr_mm_where_7_months':wmean,'area_weighted_mean_oct_apr_mm':wmean,'median_oct_apr_mm_where_7_months':float(np.median(vals)),'min_mm':float(vals.min()),'max_mm':float(vals.max()),'valid_pixels':int(valid.sum()),'output':str(p.relative_to(ROOT))})
for name,subset in [('chirps_early_winter_summary.json',[r for r in rows if int(r['season'][:4])<2015]),('chirps_winter_summary.json',[r for r in rows if int(r['season'][:4])>=2015])]:
 (ROOT/'outputs/reports'/name).write_text(json.dumps(subset,indent=2),encoding='utf-8')
print('SEASONS',len(rows))
print('WETTEST',max(rows,key=lambda r:r['mean_oct_apr_mm_where_7_months']))
print('DRIEST',min(rows,key=lambda r:r['mean_oct_apr_mm_where_7_months']))
