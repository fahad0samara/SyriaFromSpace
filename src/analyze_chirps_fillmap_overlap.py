import rasterio, numpy as np, pandas as pd
from pathlib import Path
from rasterio.windows import from_bounds
from collections import Counter
root=Path('data/external/chirps_v3_diagnostics/fillmaps'); out=Path('outputs/reports'); out.mkdir(exist_ok=True)
months=['2002.10','2002.11','2002.12','2003.01','2003.02','2003.03','2003.04','2012.12','2018.10','2018.11','2018.12','2019.01','2019.02','2019.03','2019.04']
rows=[]
for mo in months:
 y,m=mo.split('.'); cp=Path(f'data/processed/chirps_codab_monthly/CHIRPS_{y}-{m}.tif')
 with rasterio.open(cp) as c:
  a=c.read(1); valid=(a!=c.nodata)&np.isfinite(a); ix=np.argmax(np.where(valid,a,-9999)); rr,cc=np.unravel_index(ix,a.shape); maxval=float(a[rr,cc]); lon,lat=c.xy(rr,cc)
  # raster crop coordinates matching Syria raster extents
  with rasterio.open(root/f'era5-fill.mask.{mo}.tif') as f:
   win=from_bounds(*c.bounds,transform=f.transform); fm=f.read(1,window=win); transform=f.window_transform(win)
   # align to raster grid by resampling nearest
   from rasterio.warp import reproject,Resampling
   aligned=np.empty(a.shape,dtype='float32'); reproject(fm,aligned,src_transform=transform,src_crs=f.crs,dst_transform=c.transform,dst_crs=c.crs,resampling=Resampling.nearest)
   # sample local 25x25 maximum neighborhood
   neighborhood=a[max(0,rr-12):rr+13,max(0,cc-12):cc+13]; nm=aligned[max(0,rr-12):rr+13,max(0,cc-12):cc+13]
   # distribution over valid Syria pixels
   vals,counts=np.unique(aligned[valid],return_counts=True); distribution={int(v):int(n) for v,n in zip(vals,counts)}
   rows.append(dict(month=mo,max_mm=maxval,max_lon=lon,max_lat=lat,mask_at_max=int(aligned[rr,cc]),mask_25x25_nonzero=int(np.count_nonzero(nm)),mask_25x25_cells=int(nm.size),mask_syria_distribution=str(distribution),mask_syria_nonzero=int(np.count_nonzero(aligned[valid])),mask_syria_pixels=int(valid.sum()),mask_syria_nonzero_pct=float(np.count_nonzero(aligned[valid])/valid.sum()*100)))
df=pd.DataFrame(rows); df.to_csv(out/'chirps_v3_fillmap_overlap_monthly.csv',index=False); print(df.to_string(index=False))
