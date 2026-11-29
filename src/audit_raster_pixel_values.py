from pathlib import Path
from collections import Counter
import calendar, csv, json, math
import numpy as np
import rasterio

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'outputs/reports'
rows=[]
for path in sorted((ROOT/'data/processed').rglob('*.tif')):
    rec={'path':path.relative_to(ROOT).as_posix(),'status':'ok','dtype':'','nodata':'','valid_pixels':0,'masked_pixels':0,'min':'','p01':'','median':'','p99':'','max':'','mean':'','unique_count':'','nonfinite_valid':0,'outside_mask_non_nodata':0,'tags':''}
    try:
        with rasterio.open(path) as ds:
            a=ds.read(1,masked=False)
            mask=ds.read_masks(1)>0
            finite=np.isfinite(a) if np.issubdtype(a.dtype,np.number) else np.ones(a.shape,bool)
            nodata=ds.nodata
            valid=mask & finite
            if nodata is not None:
                if isinstance(nodata,float) and math.isnan(nodata): valid &= ~np.isnan(a)
                else: valid &= a != nodata
            vals=a[valid]
            rec.update(dtype=str(a.dtype),nodata=str(nodata),valid_pixels=int(valid.sum()),
                       masked_pixels=int((~mask).sum()),nonfinite_valid=int((mask & ~finite).sum()),
                       outside_mask_non_nodata=int((~mask & finite & ((a!=nodata) if nodata is not None and not (isinstance(nodata,float) and math.isnan(nodata)) else np.ones(a.shape,bool))).sum()),
                       tags=json.dumps(ds.tags(),ensure_ascii=False,sort_keys=True))
            if vals.size:
                q=np.quantile(vals.astype('float64'),[0,.01,.5,.99,1])
                rec.update(min=float(q[0]),p01=float(q[1]),median=float(q[2]),p99=float(q[3]),max=float(q[4]),mean=float(vals.astype('float64').mean()))
                if vals.size<=100000: rec['unique_count']=int(np.unique(vals).size)
            name=path.name.upper()
            lo,hi=None,None
            if name.startswith('NDVI_') and not any(
                token in name for token in ('ANOMALY','TREND','VALID','COUNT')
            ):
                lo,hi=-0.2,1.0
            elif name.startswith('CHIRPS_') or name.startswith('COUNT_'):
                lo=0.0
            elif name.startswith('VALID_DAYS_'):
                date_token=name.split('_')[2]
                year,month=map(int,date_token.split('-'))
                lo,hi=0.0,float(calendar.monthrange(year,month)[1])
            outside_mask=np.zeros(vals.shape,dtype=bool)
            if lo is not None: outside_mask |= vals < lo
            if hi is not None: outside_mask |= vals > hi
            if vals.size and outside_mask.any():
                outside=int(outside_mask.sum())
                rec['status']=f'range_warning:{outside}'
            if rec['nonfinite_valid'] or rec['outside_mask_non_nodata']:
                rec['status']='mask_warning'
            if not vals.size: rec['status']='no_valid_pixels'
    except Exception as e:
        rec['status']='read_error';rec['tags']=f'{type(e).__name__}: {e}'
    rows.append(rec)

out=OUT/'raster_pixel_value_audit.csv'
with out.open('w',newline='',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
counts=Counter(r['status'] for r in rows)
summary={'raster_count':len(rows),'status_counts':dict(counts),'zero_valid':sum(r['valid_pixels']==0 for r in rows),
         'total_valid_pixels':sum(r['valid_pixels'] for r in rows),
         'by_prefix':{},'warnings':[r for r in rows if r['status']!='ok'],'csv':out.relative_to(ROOT).as_posix()}
for prefix in sorted(set(r['path'].split('/')[-1].split('_')[0] for r in rows)):
    arr=[r for r in rows if r['path'].split('/')[-1].split('_')[0]==prefix]
    summary['by_prefix'][prefix]={'count':len(arr),'status':dict(Counter(r['status'] for r in arr)),
      'min_range':[min((r['min'] for r in arr if isinstance(r['min'],(int,float))),default=None),max((r['min'] for r in arr if isinstance(r['min'],(int,float))),default=None)],
      'max_range':[min((r['max'] for r in arr if isinstance(r['max'],(int,float))),default=None),max((r['max'] for r in arr if isinstance(r['max'],(int,float))),default=None)]}
(OUT/'raster_pixel_value_audit_summary.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding='utf-8')
print(json.dumps({k:v for k,v in summary.items() if k!='warnings'},indent=2))
if summary['warnings']:
 print('WARNINGS')
 for r in summary['warnings'][:100]:print(r['path'],r['status'],r['min'],r['max'],r['valid_pixels'],r['nodata'])
