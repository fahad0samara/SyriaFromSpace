from pathlib import Path
import numpy as np, pandas as pd
R=Path('outputs/reports'); SEED=20261129; N=10000
metrics=['median_ratio','ratio_of_medians','median_difference_mm']
def main():
 d=pd.read_csv(R/'terrain_precipitation_region_site_summary.csv')
 rng=np.random.default_rng(SEED); rows=[]
 for region,g in d.groupby('macro_region',sort=False):
  for width in [0.5,1.0,1.5,2.0]:
   # Fixed grid origin makes block membership reproducible and transparent.
   bx=np.floor((g.lon.to_numpy()-35.0)/width).astype(int)
   by=np.floor((g.lat.to_numpy()-32.0)/width).astype(int)
   block=np.array([f'{x}_{y}' for x,y in zip(bx,by)])
   ids=np.unique(block); n_blocks=len(ids)
   block_values={b:g.loc[block==b,metrics].to_numpy(float) for b in ids}
   for metric_i,metric in enumerate(metrics):
    vals=g[metric].to_numpy(float)
    observed=float(np.median(vals))
    boot=np.empty(N)
    for i in range(N):
     sampled=rng.choice(ids,size=n_blocks,replace=True)
     sample=np.concatenate([block_values[b][:,metric_i] for b in sampled])
     boot[i]=np.median(sample)
    rows.append({'macro_region':region,'metric':metric,'block_width_deg':width,'n_locations':len(g),'n_spatial_blocks':n_blocks,'observed_median':observed,'bootstrap_2_5pct':float(np.quantile(boot,.025)),'bootstrap_median':float(np.median(boot)),'bootstrap_97_5pct':float(np.quantile(boot,.975)),'replicates':N,'seed':SEED,'method':'resample occupied geographic blocks with replacement; retain all sites within sampled blocks'})
 out=pd.DataFrame(rows); out.to_csv(R/'terrain_precipitation_region_spatial_block_bootstrap.csv',index=False)
 print(out[out.block_width_deg.isin([1.0,2.0])].to_string(index=False))
 print('\nBLOCK COUNTS')
 print(out[['macro_region','block_width_deg','n_spatial_blocks']].drop_duplicates().to_string(index=False))
if __name__=='__main__': main()
