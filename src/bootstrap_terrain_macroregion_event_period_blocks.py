from pathlib import Path
import pandas as pd, numpy as np
R=Path('outputs/reports'); s=pd.read_csv(R/'terrain_macroregion_three_product_event_period_site.csv')
rng=np.random.default_rng(20261129); rows=[]
pairs=['CHIRPS/IMERG','CHIRPS/MERRA-2','IMERG/MERRA-2']
for (period,reg),g in s.groupby(['event_period','macro_region']):
 g=g.copy(); g['bx']=np.floor((g.lon-35)/1).astype(int); g['by']=np.floor((g.lat-32)/1).astype(int); g['block']=g.bx.astype(str)+'_'+g.by.astype(str)
 for pair in pairs:
  col=pair+'_median_ratio'; z=g[['block',col]].dropna(); groups=[x[col].to_numpy() for _,x in z.groupby('block')]; n=len(groups); draws=np.empty(10000)
  for i in range(len(draws)):
   ix=rng.integers(0,n,n); draws[i]=np.median(np.concatenate([groups[j] for j in ix]))
  rows.append({'event_period':period,'macro_region':reg,'pair':pair,'n_sites':len(z),'n_spatial_blocks':n,'observed_median':z[col].median(),'bootstrap_2_5pct':np.quantile(draws,.025),'bootstrap_median':np.median(draws),'bootstrap_97_5pct':np.quantile(draws,.975),'replicates':10000,'seed':20261129,'method':'1-degree occupied spatial block resampling of site-level period median ratios'})
pd.DataFrame(rows).to_csv(R/'terrain_macroregion_event_period_spatial_block_sensitivity.csv',index=False)
print(pd.DataFrame(rows).to_string(index=False))
