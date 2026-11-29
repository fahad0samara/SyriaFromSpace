import pandas as pd,numpy as np
from pathlib import Path
from scipy.stats import spearmanr
R=Path('outputs/reports'); d=pd.read_csv(R/'chirps_terrain_all_grid_cells.csv'); thresholds=[300,400,500,600,700]; reps=5000
rows=[]
for th in thresholds:
 flag=d.max_monthly_mm>=th
 event=d[flag]; other=d[~flag]
 for metric in ['slope_deg','elevation_m']:
  # spatial block resampling of event vs control median difference (blocks sampled independently)
  diffs=[]
  for width in [.25,.5,1.0]:
   blocks=np.floor((d.lon-35)/width).astype(int).astype(str)+'_'+np.floor((d.lat-32)/width).astype(int).astype(str)
   evblocks=np.unique(blocks[flag]); conblocks=np.unique(blocks[~flag]); rng=np.random.default_rng(20261129+th+int(width*100))
   e_groups=[event.loc[blocks[flag]==k,metric].to_numpy() for k in evblocks]; c_groups=[other.loc[blocks[~flag]==k,metric].to_numpy() for k in conblocks]
   eboot=np.array([np.median(np.concatenate([e_groups[i] for i in rng.integers(0,len(e_groups),len(e_groups))])) for _ in range(reps)])
   cboot=np.array([np.median(np.concatenate([c_groups[i] for i in rng.integers(0,len(c_groups),len(c_groups))])) for _ in range(reps)])
   db=eboot-cboot
   rows.append({'threshold':th,'metric':metric,'block_width_deg':width,'event_blocks':len(e_groups),'control_blocks':len(c_groups),'median_difference':event[metric].median()-other[metric].median(),'bootstrap_lo95':np.quantile(db,.025),'bootstrap_hi95':np.quantile(db,.975)})
pd.DataFrame(rows).to_csv(R/'chirps_threshold_terrain_spatial_block_sensitivity.csv',index=False); print(pd.DataFrame(rows).to_string(index=False))
