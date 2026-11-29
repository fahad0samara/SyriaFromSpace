from __future__ import annotations
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import spearmanr, pearsonr
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt

ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'outputs'/'reports'; F=ROOT/'outputs'/'figures'
cop=pd.read_csv(R/'three_product_sample_copdem_glo30_elevation.csv')
nas=pd.read_csv(R/'three_product_sample_nasadem_elevation.csv')
loc=pd.read_csv(R/'chirps_merra2_location_median_by_elevation.csv')
x=(cop.merge(nas,on=['lon','lat'],validate='one_to_one')
   .merge(loc[['lon','lat','median_ratio','median_difference_mm']],on=['lon','lat'],validate='one_to_one'))
if len(x)!=76 or x[['copdem_glo30_dsm_elevation_m','nasadem_elevation_m']].isna().any().any():
    raise ValueError('Incomplete paired elevation panel')
x['nasadem_minus_copdem_m']=x.nasadem_elevation_m-x.copdem_glo30_dsm_elevation_m
x['copdem_quartile']=pd.qcut(x.copdem_glo30_dsm_elevation_m.rank(method='first'),4,labels=['Q1','Q2','Q3','Q4'])
x['nasadem_quartile']=pd.qcut(x.nasadem_elevation_m.rank(method='first'),4,labels=['Q1','Q2','Q3','Q4'])
rho=spearmanr(x.copdem_glo30_dsm_elevation_m,x.nasadem_elevation_m)
pear=pearsonr(x.copdem_glo30_dsm_elevation_m,x.nasadem_elevation_m)
r_ratio=spearmanr(x.nasadem_elevation_m,x.median_ratio)
r_diff=spearmanr(x.nasadem_elevation_m,x.median_difference_mm)
summary=pd.DataFrame([{
 'n_locations':len(x),'coverage_pct':100.0,'unique_nasadem_tiles':nas.tile_id.nunique(),
 'spearman_copdem_nasadem_elevation':rho.statistic,'pearson_copdem_nasadem_elevation':pear.statistic,
 'median_nasadem_minus_copdem_m':x.nasadem_minus_copdem_m.median(),
 'median_absolute_elevation_difference_m':x.nasadem_minus_copdem_m.abs().median(),
 'max_absolute_elevation_difference_m':x.nasadem_minus_copdem_m.abs().max(),
 'elevation_quartile_exact_agreement_count':int((x.copdem_quartile==x.nasadem_quartile).sum()),
 'elevation_quartile_exact_agreement_share':float((x.copdem_quartile==x.nasadem_quartile).mean()),
 'spearman_nasadem_elevation_vs_location_median_ratio':r_ratio.statistic,
 'spearman_nasadem_elevation_vs_location_median_difference_mm':r_diff.statistic,
 'vertical_datum_note':'NASADEM merged elevations EGM96; Copernicus DEM GLO-30 EGM2008; no transformation applied',
 'interpretation':'Alternative DEM consistency check, not ground validation; NASADEM is SRTM reprocessing with auxiliary void fills and may share source dependencies with Copernicus DEM.'
}])
summary.to_csv(R/'copdem_nasadem_elevation_crosscheck_summary.csv',index=False)
x[['lon','lat','copdem_glo30_dsm_elevation_m','nasadem_elevation_m','nasadem_minus_copdem_m','copdem_quartile','nasadem_quartile','median_ratio','median_difference_mm']].to_csv(R/'copdem_nasadem_elevation_crosscheck_points.csv',index=False)

fig,ax=plt.subplots(figsize=(7,6))
ax.scatter(x.copdem_glo30_dsm_elevation_m,x.nasadem_elevation_m,s=38,alpha=.8,edgecolor='black',linewidth=.25)
lo=min(x.copdem_glo30_dsm_elevation_m.min(),x.nasadem_elevation_m.min()); hi=max(x.copdem_glo30_dsm_elevation_m.max(),x.nasadem_elevation_m.max())
ax.plot([lo,hi],[lo,hi],linestyle='--',linewidth=1)
ax.set_xlabel('Copernicus DEM GLO-30 DSM elevation (m; EGM2008)')
ax.set_ylabel('NASADEM elevation (m; EGM96)')
ax.set_title(f'Alternative elevation product check (n=76; Spearman rho={rho.statistic:.4f})')
ax.grid(alpha=.2); fig.tight_layout(); fig.savefig(F/'copdem_nasadem_elevation_crosscheck.png',dpi=300); plt.close(fig)
print(summary.to_string(index=False))
