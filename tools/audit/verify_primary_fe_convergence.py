from pathlib import Path
import pandas as pd,numpy as np
from scipy.stats import rankdata
w=Path('outputs/work/chirps_v3_rnl_rebuild_20261215');d=pd.read_csv(w/'spatial_rainfall_ndvi_cell_panel.csv');z=d[(d.configuration=='t1_consecutive')&(d.class_code==0)].dropna(subset=['mean_ndvi']).copy();_,cc=np.unique(z.cell_id.to_numpy(),return_inverse=True);_,sc=np.unique(z.season.to_numpy(),return_inverse=True)
def resid(v):
 r=rankdata(v.astype(float));r-=r.mean()
 for it in range(1,101):
  old=r.copy()
  for codes in (cc,sc):
   sums=np.bincount(codes,weights=r);counts=np.bincount(codes);r-=(sums/np.maximum(counts,1))[codes]
  delta=np.max(np.abs(r-old))
  if delta<1e-9:return r,it,delta
 return r,100,delta
p,ip,dp=resid(z.season_precip_mm.to_numpy());A=np.column_stack([np.ones(len(p)),p]);out=[]
for m in ['wet_day_frequency_pct','event_count','longest_dry_spell_days','top_event_share_season_pct','mean_event_duration_days']:
 x,ix,dx=resid(z[m].to_numpy());y,iy,dy=resid(z.mean_ndvi.to_numpy());raw=np.corrcoef(x,y)[0,1];ex=x-A@np.linalg.lstsq(A,x,rcond=None)[0];ey=y-A@np.linalg.lstsq(A,y,rcond=None)[0];part=np.corrcoef(ex,ey)[0,1]
 out.append((m,round(float(raw),8),round(float(part),8),ix,iy,ip,max(dx,dy,dp)))
print('PRIMARY_METRIC_CONVERGENCE')
for x in out:print(x)
