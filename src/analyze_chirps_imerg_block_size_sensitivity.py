import numpy as np,pandas as pd
D=pd.read_csv('outputs/reports/chirps_imerg_spatial_comparison_15months_full_syria.csv')
rng=np.random.default_rng(20261129); out=[]
for size in [.10,.25,.50,1.0]:
 d=D.copy(); d['block']=np.floor(d.lon/size).astype(int).astype(str)+'_'+np.floor(d.lat/size).astype(int).astype(str)
 med=d.groupby(['block','ever_chirps_ge500']).ratio.median().unstack().dropna(subset=[False,True])
 hi=d[d.ever_chirps_ge500].groupby('block').ratio.median().dropna().to_numpy(); lo=d[~d.ever_chirps_ge500].groupby('block').ratio.median().dropna().to_numpy()
 vals=[]
 for _ in range(10000): vals.append(np.median(rng.choice(hi,len(hi),replace=True))-np.median(rng.choice(lo,len(lo),replace=True)))
 out.append({'block_degrees':size,'all_blocks':d.block.nunique(),'extreme_blocks':d[d.ever_chirps_ge500].block.nunique(),'nonextreme_blocks':d[~d.ever_chirps_ge500].block.nunique(),'blocks_with_both':len(med),'median_extreme_block_ratio':np.median(hi),'median_nonextreme_block_ratio':np.median(lo),'gap':np.median(hi)-np.median(lo),'ci_low':np.quantile(vals,.025),'ci_high':np.quantile(vals,.975)})
r=pd.DataFrame(out); r.to_csv('outputs/reports/chirps_imerg_spatial_block_size_sensitivity.csv',index=False); print(r.to_string(index=False))
