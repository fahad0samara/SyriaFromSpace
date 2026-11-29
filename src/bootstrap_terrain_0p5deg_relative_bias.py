from pathlib import Path
import numpy as np,pandas as pd
from scipy.stats import spearmanr
ROOT=Path(__file__).resolve().parents[1]; R=ROOT/'outputs'/'reports'
loc=pd.read_csv(R/'chirps_merra2_location_median_by_elevation.csv')[['lon','lat','median_ratio','median_chirps_mm','median_merra2_mm']]
loc['ratio_of_medians']=loc.median_chirps_mm/loc.median_merra2_mm
rng=np.random.default_rng(20261129); out=[]
for product in ['copernicus','nasadem']:
    d=pd.read_csv(R/f'terrain_0p5deg_cell_syria_{product}.csv').merge(loc,on=['lon','lat'],validate='one_to_one')
    d['block1']=np.floor(d.lon).astype(str)+'_'+np.floor(d.lat).astype(str)
    d['block2']=np.floor(d.lon/2).astype(str)+'_'+np.floor(d.lat/2).astype(str)
    for block,width in [('block1',1),('block2',2)]:
        groups=[g.index.to_numpy() for _,g in d.groupby(block)]
        for metric in ['slope_median_deg','slope_p90_deg','tri_median_m','tri_p90_m']:
            x=d[metric].to_numpy()
            for response in ['ratio_of_medians','median_ratio']:
                y=d[response].to_numpy(); observed=spearmanr(x,y).statistic; values=[]
                for _ in range(5000):
                    selected=rng.integers(0,len(groups),size=len(groups)); ix=np.concatenate([groups[j] for j in selected])
                    if np.ptp(x[ix])>0 and np.ptp(y[ix])>0: values.append(spearmanr(x[ix],y[ix]).statistic)
                values=np.asarray(values)
                out.append({'dem_product':product,'block_width_deg':width,'n_blocks':len(groups),'terrain_metric':metric,'response':response,'observed_spearman':observed,'bootstrap_median':float(np.median(values)),'lower_95':float(np.quantile(values,.025)),'upper_95':float(np.quantile(values,.975)),'positive_share':float(np.mean(values>0)),'n_bootstrap':len(values),'seed':20261129})
result=pd.DataFrame(out); result.to_csv(R/'terrain_0p5deg_cell_relative_bias_spatial_block_bootstrap.csv',index=False)
print(result.to_string(index=False))
