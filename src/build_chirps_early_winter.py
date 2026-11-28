"""Clip CHIRPS v3 monthly COGs and sum Oct-Apr precipitation by winter."""
import pathlib,json,datetime
import numpy as np
import rasterio
from rasterio.mask import mask
ROOT=pathlib.Path(__file__).resolve().parents[1]
geom=json.loads((ROOT/'data/external/syria_boundary.geojson').read_text(encoding='utf-8'))['features'][0]['geometry']
outdir=ROOT/'data/processed'/'chirps_winter'; outdir.mkdir(parents=True,exist_ok=True)
base='https://data.chc.ucsb.edu/products/CHIRPS/v3.0/monthly/global/cogs/'
summary=[]
for y in range(2001,2015):
 season=f'{y}-{y+1}'; total=None; valid_months=None; transform=None; profile=None; n=0
 for month in [10,11,12,1,2,3,4]:
  year=y if month>=10 else y+1
  url=f'{base}chirps-v3.0.{year}.{month:02d}.cog'
  try:
   with rasterio.open(url) as ds:
    arr,tr=mask(ds,[geom],crop=True,filled=False)
    a=arr[0].astype('float32'); valid=~np.ma.getmaskarray(arr[0]) & np.isfinite(a) & (a>=0)
    if total is None:
     total=np.zeros(a.shape,dtype='float32'); valid_months=np.zeros(a.shape,dtype='uint8'); transform=tr; profile=ds.profile.copy()
    total[valid]+=a[valid]; valid_months[valid]+=1; n+=1
   print('MONTH_OK',season,year,month,'valid',int(valid.sum()),flush=True)
  except Exception as e: print('MONTH_ERROR',season,year,month,repr(e),flush=True)
 if total is None: continue
 p=profile.copy(); p.update(driver='GTiff',height=total.shape[0],width=total.shape[1],count=1,dtype='float32',nodata=-9999,transform=transform,compress='deflate',predictor=3)
 out=outdir/f'CHIRPSv3_PPT_OctApr_{season}.tif'
 with rasterio.open(out,'w',**p) as dst:
  dst.write(np.where(valid_months>0,total,-9999),1); dst.update_tags(product='CHIRPS v3.0 monthly',season=season,units='mm/season',months_used=n)
 cp=p.copy(); cp.update(dtype='uint8',nodata=0,predictor=2)
 with rasterio.open(outdir/f'VALID_MONTHS_{season}.tif','w',**cp) as dst: dst.write(valid_months,1)
 valid=valid_months==7; vals=total[valid]
 lat=transform.f+(np.arange(total.shape[0])+.5)*transform.e
 weights=np.cos(np.deg2rad(lat))[:,None]*np.ones((1,total.shape[1]))
 weighted_mean=float(np.sum(total[valid]*weights[valid])/np.sum(weights[valid])) if vals.size else None
 summary.append({'season':season,'months_opened':n,'mean_oct_apr_mm_where_7_months':weighted_mean,'area_weighted_mean_oct_apr_mm':weighted_mean,'median_oct_apr_mm_where_7_months':float(np.median(vals)) if vals.size else None,'output':str(out.relative_to(ROOT))})
 print('SEASON_DONE',summary[-1],flush=True)
(ROOT/'outputs/reports/chirps_early_winter_summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
print('CHIRPS_COMPLETE',len(summary),flush=True)
