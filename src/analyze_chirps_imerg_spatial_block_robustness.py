from pathlib import Path
import numpy as np, pandas as pd
p=Path('outputs/reports/chirps_imerg_spatial_comparison_15months_full_syria.csv')
d=pd.read_csv(p)
# Approximate geographic blocks of 0.25 degrees; the analysis remains descriptive.
d['block_lon']=np.floor(d.lon/0.25).astype(int)
d['block_lat']=np.floor(d.lat/0.25).astype(int)
d['block_id']=d.block_lon.astype(str)+'_'+d.block_lat.astype(str)
# Per-month, per-group summaries: months are the temporal replication unit.
mg=d.groupby(['month','ever_chirps_ge500']).agg(cells=('chirps_mm','size'),median_ratio=('ratio','median'),median_diff=('difference_mm','median'),mean_diff=('difference_mm','mean'),median_chirps=('chirps_mm','median'),median_imerg=('imerg_mm','median')).reset_index()
piv=mg.pivot(index='month',columns='ever_chirps_ge500',values='median_ratio')
mgdiff=mg.pivot(index='month',columns='ever_chirps_ge500',values='median_diff')
month=pd.DataFrame({'month':piv.index,'nonextreme_median_ratio':piv[False].values,'extreme_median_ratio':piv[True].values,'ratio_gap':(piv[True]-piv[False]).values,'nonextreme_median_diff_mm':mgdiff[False].values,'extreme_median_diff_mm':mgdiff[True].values,'difference_gap_mm':(mgdiff[True]-mgdiff[False]).values})
month.to_csv('outputs/reports/chirps_imerg_monthly_contrast_full_syria.csv',index=False)
# Aggregate by geographic block first, to prevent dense blocks dominating the summary.
bg=d.groupby(['block_id','ever_chirps_ge500']).agg(cells=('chirps_mm','size'),median_ratio=('ratio','median'),median_diff=('difference_mm','median'),months=('month','nunique')).reset_index()
bp=bg.pivot(index='block_id',columns='ever_chirps_ge500',values='median_ratio')
bp=bp.dropna(subset=[False,True]); bp['ratio_gap']=bp[True]-bp[False]
bp.to_csv('outputs/reports/chirps_imerg_spatial_block_contrast_full_syria.csv')
# Bootstrap spatial blocks (cluster units), separately within each group. This quantifies spatial heterogeneity only.
rng=np.random.default_rng(20261129)
hi=d[d.ever_chirps_ge500].groupby('block_id').ratio.median().dropna().to_numpy()
lo=d[~d.ever_chirps_ge500].groupby('block_id').ratio.median().dropna().to_numpy()
B=10000; vals=np.empty(B)
for i in range(B): vals[i]=np.median(rng.choice(hi,len(hi),replace=True))-np.median(rng.choice(lo,len(lo),replace=True))
res={'months':int(d.month.nunique()),'cells':int(d[['lon','lat']].drop_duplicates().shape[0]),'blocks_total':int(d.block_id.nunique()),'blocks_extreme':int(d[d.ever_chirps_ge500].block_id.nunique()),'blocks_nonextreme':int(d[~d.ever_chirps_ge500].block_id.nunique()),'blocks_with_both_groups':int(len(bp)),'months_extreme_ratio_higher':int((month.ratio_gap>0).sum()),'median_monthly_ratio_gap':float(month.ratio_gap.median()),'median_monthly_diff_gap_mm':float(month.difference_gap_mm.median()),'block_median_ratio_extreme':float(np.median(hi)),'block_median_ratio_nonextreme':float(np.median(lo)),'block_median_ratio_gap':float(np.median(hi)-np.median(lo)),'spatial_block_bootstrap_95pct_low':float(np.quantile(vals,.025)),'spatial_block_bootstrap_95pct_high':float(np.quantile(vals,.975)),'bootstrap_reps':B,'block_size_degrees':0.25,'seed':20261129}
pd.DataFrame([res]).to_csv('outputs/reports/chirps_imerg_spatial_block_bootstrap_summary.csv',index=False)
print(pd.Series(res).to_string())
print('\nMONTHLY CONTRASTS\n',month.to_string(index=False))
