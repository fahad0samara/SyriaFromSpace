from pathlib import Path
import pandas as pd,numpy as np
from scipy.stats import rankdata
w=Path('outputs/work/chirps_v3_rnl_rebuild_20261215');d=pd.read_csv(w/'spatial_rainfall_ndvi_cell_panel.csv');z=d[(d.configuration=='t1_consecutive')&(d.class_code==0)].dropna(subset=['mean_ndvi']).copy();_,cc=np.unique(z.cell_id.to_numpy(),return_inverse=True);_,sc=np.unique(z.season.to_numpy(),return_inverse=True)
def residual(v,n):
 r=rankdata(v.astype(float));r-=r.mean()
 for it in range(1,n+1):
  old=r.copy()
  for codes in (cc,sc):
   sums=np.bincount(codes,weights=r);counts=np.bincount(codes);r-=(sums/np.maximum(counts,1))[codes]
  delta=np.max(np.abs(r-old))
  if delta<1e-9:break
 return r,it,delta
for n in [100,250,500,1000,2000]:
 x,ix,dx=residual(z.mean_event_duration_days.to_numpy(),n);y,iy,dy=residual(z.mean_ndvi.to_numpy(),n);p,ip,dp=residual(z.season_precip_mm.to_numpy(),n);A=np.column_stack([np.ones(len(p)),p]);ex=x-A@np.linalg.lstsq(A,x,rcond=None)[0];ey=y-A@np.linalg.lstsq(A,y,rcond=None)[0]
 print('ITER',n,'raw',float(np.corrcoef(x,y)[0,1]),'partial',float(np.corrcoef(ex,ey)[0,1]),'its',(ix,iy,ip),'delta',(dx,dy,dp),flush=True)
