from pathlib import Path
import numpy as np,pandas as pd
from scipy.stats import spearmanr
R=Path('outputs/reports')
cp=pd.read_csv(R/'three_product_sample_copernicus_terrain_metrics.csv'); na=pd.read_csv(R/'three_product_sample_nasadem_terrain_metrics.csv')
loc=pd.read_csv(R/'chirps_merra2_location_median_by_elevation.csv')
base=cp.merge(na,on=['lon','lat'],suffixes=('_copdem','_nasadem')).merge(loc[['lon','lat','median_ratio','median_difference_mm']],on=['lon','lat'])
base['block_1deg']=np.floor(base.lon).astype(str)+'_'+np.floor(base.lat).astype(str)
base['block_2deg']=np.floor(base.lon/2).astype(str)+'_'+np.floor(base.lat/2).astype(str)
rng=np.random.default_rng(20261129); rows=[]
for blockcol in ['block_1deg','block_2deg']:
 groups=[g.index.to_numpy() for _,g in base.groupby(blockcol)]
 for metric in ['slope_horn_3x3_deg','tri_riley_3x3_m','local_roughness_sd_3x3_m']:
  for product in ['copdem','nasadem']:
   x=base[f'{metric}_{product}'].to_numpy(); y=base.median_ratio.to_numpy()
   point=spearmanr(x,y).statistic; vals=[]
   for b in range(5000):
    selected=rng.integers(0,len(groups),size=len(groups)); ix=np.concatenate([groups[j] for j in selected])
    if len(np.unique(x[ix]))>1 and len(np.unique(y[ix]))>1: vals.append(spearmanr(x[ix],y[ix]).statistic)
   rows.append({'block_width_deg':1 if blockcol=='block_1deg' else 2,'n_blocks':len(groups),'terrain_metric':metric,'dem_product':product,'observed_spearman':point,'bootstrap_median':float(np.median(vals)),'bootstrap_2_5pct':float(np.quantile(vals,.025)),'bootstrap_97_5pct':float(np.quantile(vals,.975)),'bootstrap_positive_share':float(np.mean(np.array(vals)>0)),'n_bootstrap':len(vals),'seed':20261129})
out=pd.DataFrame(rows); out.to_csv(R/'chirps_merra2_terrain_spatial_block_bootstrap.csv',index=False)
print(out.to_string(index=False))
print('BLOCK COUNTS',base.groupby(['block_1deg','block_2deg']).size().shape,base.block_1deg.nunique(),base.block_2deg.nunique())
