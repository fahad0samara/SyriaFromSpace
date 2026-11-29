from pathlib import Path
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'outputs/reports'
SEED=20261129
N_BOOT=10000
WIDTHS=(0.5,1.0,1.5,2.0)

def weighted_median(values, weights):
    values=np.asarray(values,float); weights=np.asarray(weights,float)
    ok=np.isfinite(values)&np.isfinite(weights)&(weights>0)
    if not ok.any(): return np.nan
    v=values[ok]; w=weights[ok]; order=np.argsort(v); v=v[order]; w=w[order]
    return float(v[np.searchsorted(np.cumsum(w),w.sum()/2,side='left')])

def main():
    d=pd.read_csv(R/'chirps_imerg_full_syria_regional_episode_cells.csv')
    rng=np.random.default_rng(SEED); rows=[]
    for (period,region),g in d.groupby(['event_period','macro_region'],sort=False):
        for width in WIDTHS:
            z=g.copy(); z['bx']=np.floor((z.lon-35)/width).astype(int); z['by']=np.floor((z.lat-32)/width).astype(int); z['block']=z.bx.astype(str)+'_'+z.by.astype(str)
            blocks=z.groupby('block').agg(block_median_ratio=('median_ratio','median'),block_area_weight=('area_weight_coslat','sum'),block_cells=('lon','size')).reset_index()
            values=blocks.block_median_ratio.to_numpy(); weights=blocks.block_area_weight.to_numpy(); n=len(values)
            draws=np.median(rng.choice(values,size=(N_BOOT,n),replace=True),axis=1)
            idx=rng.integers(0,n,size=(N_BOOT,n)); sampled=values[idx]; sampled_w=np.broadcast_to(weights[idx],sampled.shape)
            order=np.argsort(sampled,axis=1); sorted_v=np.take_along_axis(sampled,order,axis=1); sorted_w=np.take_along_axis(sampled_w,order,axis=1)
            cumulative=np.cumsum(sorted_w,axis=1); ix=(cumulative>=sorted_w.sum(axis=1,keepdims=True)/2).argmax(axis=1)
            weighted_draws=sorted_v[np.arange(N_BOOT),ix]
            rows.append({'event_period':period,'macro_region':region,'block_width_deg':width,'n_cells':len(z),'n_spatial_blocks':n,'observed_cell_median_ratio':z.median_ratio.median(),'observed_area_weighted_median_cell_ratio':weighted_median(z.median_ratio,z.area_weight_coslat),'observed_median_of_block_medians':np.median(values),'observed_area_weighted_median_of_block_medians':weighted_median(values,weights),'block_median_bootstrap_2_5pct':np.quantile(draws,.025),'block_median_bootstrap_median':np.median(draws),'block_median_bootstrap_97_5pct':np.quantile(draws,.975),'area_weighted_block_median_bootstrap_2_5pct':np.quantile(weighted_draws,.025),'area_weighted_block_median_bootstrap_97_5pct':np.quantile(weighted_draws,.975),'mean_cells_per_block':blocks.block_cells.mean(),'replicates':N_BOOT,'seed':SEED,'method':'resample occupied geographic blocks; one median ratio per block; block-level sensitivity distribution, not population CI'})
    out=pd.DataFrame(rows); out.to_csv(R/'chirps_imerg_full_syria_regional_spatial_block_sensitivity.csv',index=False)
    print(out[['event_period','macro_region','block_width_deg','n_spatial_blocks','observed_cell_median_ratio','block_median_bootstrap_2_5pct','block_median_bootstrap_97_5pct']].to_string(index=False))
if __name__=='__main__': main()
