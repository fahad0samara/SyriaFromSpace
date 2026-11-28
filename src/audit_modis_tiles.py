from pathlib import Path
import json, numpy as np, rasterio
ROOT=Path(__file__).resolve().parents[1]
d=ROOT/'data/processed/modis_winter'
rows=[]
for p in sorted(d.glob('NDVI_*.tif')):
 with rasterio.open(p) as ds:
  a=ds.read(1,masked=True)
  valid=a.compressed()
  row={'file':p.name,'width':ds.width,'height':ds.height,'crs':str(ds.crs),'nodata':ds.nodata,'valid_pixels':int(valid.size),'min':float(valid.min()) if valid.size else None,'max':float(valid.max()) if valid.size else None,'mean':float(valid.mean()) if valid.size else None,'bounds':[ds.bounds.left,ds.bounds.bottom,ds.bounds.right,ds.bounds.top]}
  cp=d/p.name.replace('NDVI_','VALID_COUNT_')
  if cp.exists():
   with rasterio.open(cp) as cs:
    c=cs.read(1); row['count_shape_match']=cs.shape==ds.shape; row['count_max']=int(c.max()); row['count_nonzero']=int((c>0).sum())
  rows.append(row)
bad=[r for r in rows if r['valid_pixels'] and (r['min'] < -0.2001 or r['max'] > 1.0001)]
summary={'n_tile_composites':len(rows),'n_valid':sum(r['valid_pixels']>0 for r in rows),'n_invalid_range':len(bad),'seasons':sorted(set(x['file'].split('_')[1] for x in rows)),'tiles':sorted(set(x['file'].split('_')[-1].replace('.tif','') for x in rows)),'records':rows}
out=ROOT/'outputs/reports/modis_tile_qa.json'; out.parent.mkdir(parents=True,exist_ok=True); out.write_text(json.dumps(summary,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in summary.items() if k!='records'},indent=2))
