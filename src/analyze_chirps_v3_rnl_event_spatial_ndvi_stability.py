"""Spatial block bootstrap of per-cell temporal correlations; bootstrap median over cells."""
from pathlib import Path
import numpy as np,pandas as pd
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'outputs/reports/chirps_v3_rnl_daily_events'
def main():
 d=pd.read_csv(OUT/'spatial_cellwise_temporal_ndvi_correlations.csv').dropna(subset=['wetday_spearman','dryspell_spearman']).copy()
 grid=pd.read_csv(ROOT/'data/external/chirps_v3_daily_rnl_syria/grid_cells.csv');d=d.drop(columns=['longitude','latitude']).merge(grid[['cell_id','longitude','latitude']],on='cell_id',validate='one_to_one')
 rng=np.random.default_rng(20261201);rows=[]
 for m in ['wetday_spearman','wetday_partial_precip_rank','dryspell_spearman','dryspell_partial_precip_rank']:
  full=d[m].to_numpy();rows.append({'metric':m,'audit':'full_grid','scale':0,'replicate':0,'estimate':np.nanmedian(full)})
  for w in [.25,.5,1.0]:
   blocks=(np.floor(d.longitude/w).astype(int).astype(str)+'_'+np.floor(d.latitude/w).astype(int).astype(str)).to_numpy();unique=np.unique(blocks);arrays=[full[blocks==b] for b in unique]
   for b in range(500):
    idx=rng.integers(0,len(unique),len(unique));sample=np.concatenate([arrays[i] for i in idx]);rows.append({'metric':m,'audit':'spatial_block_bootstrap','scale':w,'replicate':b,'estimate':np.nanmedian(sample)})
 out=pd.DataFrame(rows);out.to_csv(OUT/'spatial_ndvi_cellwise_block_bootstrap.csv',index=False,float_format='%.8f')
 summary=[]
 for m,g in out.groupby('metric'):
  full=float(g[g.audit.eq('full_grid')].estimate.iloc[0]);summary.append({'metric':m,'full_grid_median':full})
  for w in [.25,.5,1.0]:
   b=g[(g.audit.eq('spatial_block_bootstrap'))&(g.scale.eq(w))].estimate;summary[-1][f'block_{w}_lo']=b.quantile(.025);summary[-1][f'block_{w}_median']=b.median();summary[-1][f'block_{w}_hi']=b.quantile(.975);summary[-1][f'block_{w}_sign_share']=float((np.sign(b)==np.sign(full)).mean())
 pd.DataFrame(summary).to_csv(OUT/'spatial_ndvi_cellwise_block_bootstrap_summary.csv',index=False,float_format='%.8f');print(pd.DataFrame(summary).to_string(index=False),flush=True)
if __name__=='__main__':main()
