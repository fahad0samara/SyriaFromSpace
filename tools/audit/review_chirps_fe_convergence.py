from pathlib import Path
import pandas as pd,numpy as np
from scipy.stats import rankdata
w=Path('outputs/work/chirps_v3_rnl_rebuild_20261215')
d=pd.read_csv(w/'spatial_rainfall_ndvi_cell_panel.csv')
z=d[(d.configuration=='t1_consecutive')&(d.class_code==0)].dropna(subset=['mean_ndvi']).copy()
ci,cc=np.unique(z.cell_id.to_numpy(),return_inverse=True);si,sc=np.unique(z.season.to_numpy(),return_inverse=True)
def resid(v):
 r=rankdata(v.astype(float));r-=r.mean();
 for it in range(1,1001):
  old=r.copy()
  for codes in (cc,sc):
   sums=np.bincount(codes,weights=r);counts=np.bincount(codes);r-= (sums/np.maximum(counts,1))[codes]
  delta=np.max(np.abs(r-old))
  if delta<1e-12:break
 cellmean=np.max(np.abs(np.bincount(cc,weights=r)/np.bincount(cc)))
 seasmean=np.max(np.abs(np.bincount(sc,weights=r)/np.bincount(sc)))
 return it,delta,cellmean,seasmean
for c in ['wet_day_frequency_pct','mean_ndvi','season_precip_mm']:
 print('CONVERGENCE',c,resid(z[c].to_numpy()))
cell=pd.read_csv(w/'spatial_cellwise_temporal_ndvi_correlations.csv')
print('INCOMPLETE CELLS')
print(cell.loc[cell.seasons<24,['cell_id','seasons','wetday_n','dryspell_n']].to_string(index=False))
print('PANEL UNIQUE ALL CONFIG CLASS',z.shape,'cells',z.cell_id.nunique(),'seasons',z.season.nunique(),'min rows/cell',z.groupby('cell_id').size().min(),'max rows/cell',z.groupby('cell_id').size().max())
