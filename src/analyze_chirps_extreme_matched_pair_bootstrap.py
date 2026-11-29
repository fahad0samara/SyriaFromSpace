import numpy as np, pandas as pd
from scipy.stats import wilcoxon
from pathlib import Path
R=Path('outputs/reports'); d=pd.read_csv(R/'chirps_extreme_spatial_matched_controls.csv')
# paired differences, standard bootstrap
rng=np.random.default_rng(20261129); n=len(d); reps=10000
metrics=['slope_deg','max_monthly_mm','elevation_m']
summary=[]
for m in metrics:
 diff=d['event_'+m]-d['control_'+m]
 boot=np.median(diff.to_numpy()[rng.integers(0,n,size=(reps,n))],axis=1)
 summary.append({'metric':m,'n_pairs':n,'median_event':d['event_'+m].median(),'median_control':d['control_'+m].median(),'median_paired_difference':diff.median(),'bootstrap_pair_lo95':np.quantile(boot,.025),'bootstrap_pair_hi95':np.quantile(boot,.975),'wilcoxon_p':wilcoxon(d['event_'+m],d['control_'+m]).pvalue})
pd.DataFrame(summary).to_csv(R/'chirps_extreme_matched_pair_bootstrap_summary.csv',index=False)
# spatial-block bootstrap: block coordinates at midpoint; median pair difference resampled by blocks
from pyproj import Transformer
tr=Transformer.from_crs('EPSG:4326','EPSG:32636',always_xy=True)
lon=(d.event_lon+d.control_lon)/2; lat=(d.event_lat+d.control_lat)/2; x,y=tr.transform(lon,lat)
blockout=[]
for width in [.25,.5,1.0]:
 bx=np.floor((lon-35.0)/width).astype(int); by=np.floor((lat-32.0)/width).astype(int); keys=bx.astype(str)+'_'+by.astype(str); unique=np.unique(keys); groups=[np.where(keys==k)[0] for k in unique]
 for metric in metrics:
  diff=(d['event_'+metric]-d['control_'+metric]).to_numpy(); blockmed=np.array([np.median(diff[g]) for g in groups]); rng=np.random.default_rng(20261129+int(width*100)+len(metric)); boot=np.median(blockmed[rng.integers(0,len(groups),size=(reps,len(groups)))],axis=1)
  blockout.append({'block_width_deg':width,'metric':metric,'n_pairs':n,'n_occupied_blocks':len(groups),'median_block_difference':np.median(blockmed),'block_bootstrap_lo95':np.quantile(boot,.025),'block_bootstrap_hi95':np.quantile(boot,.975)})
pd.DataFrame(blockout).to_csv(R/'chirps_extreme_matched_pair_spatial_block_bootstrap.csv',index=False)
print(pd.DataFrame(summary).to_string(index=False)); print('\nBLOCKS\n',pd.DataFrame(blockout).to_string(index=False))
