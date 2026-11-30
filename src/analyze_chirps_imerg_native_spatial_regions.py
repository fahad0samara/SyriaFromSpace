from pathlib import Path
import numpy as np, pandas as pd
from scipy.stats import rankdata, spearmanr
from scipy.spatial import cKDTree
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'outputs/reports'; DOC=ROOT/'docs'; WEB=ROOT/'web'
PANEL=OUT/'chirps_imerg_native_0p1deg_matched_panel.csv'
ASSIGN=OUT/'chirps_imerg_full_syria_grid_region_assignments.csv'
d=pd.read_csv(PANEL); a=pd.read_csv(ASSIGN)
# The native 0.1-degree cell centres fall between 0.05-degree CHIRPS centres.
# Transfer the existing ADM1/macroregion label from the nearest 0.05-degree centre.
tree=cKDTree(a[['lon','lat']].to_numpy()); distances,ix=tree.query(d[['lon','lat']].drop_duplicates().to_numpy())
cells=d[['lon','lat']].drop_duplicates().reset_index(drop=True)
cells['nearest_assignment_distance_deg']=distances
cells['macro_region']=a.iloc[ix].macro_region.to_numpy(); cells['adm1_name']=a.iloc[ix].adm1_name.to_numpy()
d=d.merge(cells,on=['lon','lat'],how='left',validate='many_to_one')
d['absolute_difference_mm']=(d.chirps_native_0p1_mm-d.imerg_native_0p1_mm).abs()
d['mean_intensity_mm']=(d.chirps_native_0p1_mm+d.imerg_native_0p1_mm)/2
d['relative_absolute_difference']=d.absolute_difference_mm/(d.mean_intensity_mm+1)
EPISODES={'2002-03':[f'{y}-{m:02d}' for y,m in [(2002,10),(2002,11),(2002,12),(2003,1),(2003,2),(2003,3),(2003,4)]], '2018-19':[f'{y}-{m:02d}' for y,m in [(2018,10),(2018,11),(2018,12),(2019,1),(2019,2),(2019,3),(2019,4)]]}
REGIONS=list(a.macro_region.drop_duplicates())
METRICS=['absolute_difference_mm','relative_absolute_difference']
def partial(g,metric):
 x=rankdata(g.imerg_random_error_mm_hr.to_numpy()); y=rankdata(g[metric].to_numpy()); z=rankdata(np.log1p(g.imerg_native_0p1_mm.to_numpy()))
 m=pd.get_dummies(g.month,drop_first=True,dtype=float).to_numpy(); X=np.column_stack([np.ones(len(g)),z,m])
 rx=x-X@np.linalg.lstsq(X,x,rcond=None)[0]; ry=y-X@np.linalg.lstsq(X,y,rcond=None)[0]
 return float(np.corrcoef(rx,ry)[0,1])
summary=[]; boot=[]; month_rows=[]
for region in REGIONS:
 for ep,months in EPISODES.items():
  base=d[(d.macro_region==region)&d.month.isin(months)].copy()
  for metric in METRICS:
   rho=partial(base,metric)
   summary.append({'macro_region':region,'episode':ep,'n_months':base.month.nunique(),'n_cells':base[['lon','lat']].drop_duplicates().shape[0],'n_cell_months':len(base),'metric':metric,'raw_spearman':spearmanr(base.imerg_random_error_mm_hr,base[metric]).statistic,'partial_rank_correlation':rho})
   for month,g in base.groupby('month',sort=True):
    month_rows.append({'macro_region':region,'episode':ep,'month':month,'metric':metric,'n_cells':len(g),'raw_spearman':spearmanr(g.imerg_random_error_mm_hr,g[metric]).statistic})
   for width in [.5,1.0]:
    b=base.copy(); b['block']=np.floor(b.lon/width).astype(str)+'_'+np.floor(b.lat/width).astype(str); blocks=np.array(sorted(b.block.unique()))
    rng=np.random.default_rng(20261130+int(width*10)+REGIONS.index(region)*100+list(EPISODES).index(ep)*1000)
    vals=[]
    for _ in range(60):
     chosen=rng.choice(blocks,size=len(blocks),replace=True)
     sample=pd.concat([b[b.block==x] for x in chosen],ignore_index=True)
     if sample.imerg_random_error_mm_hr.nunique()>1 and sample[metric].nunique()>1:
      v=partial(sample,metric)
      if np.isfinite(v): vals.append(v)
    boot.append({'macro_region':region,'episode':ep,'block_width_deg':width,'metric':metric,'n_blocks':len(blocks),'n_valid_draws':len(vals),'partial_rank_correlation':rho,'interval_95_low':float(np.quantile(vals,.025)),'interval_95_high':float(np.quantile(vals,.975))})
summary=pd.DataFrame(summary); boot=pd.DataFrame(boot); month_rows=pd.DataFrame(month_rows)
summary.to_csv(OUT/'chirps_imerg_native_region_episode_summary.csv',index=False)
boot.to_csv(OUT/'chirps_imerg_native_region_episode_spatial_bootstrap.csv',index=False)
month_rows.to_csv(OUT/'chirps_imerg_native_region_episode_monthly.csv',index=False)
cells.groupby('macro_region').agg(n_native_cells=('lon','size'),median_nearest_assignment_distance_deg=('nearest_assignment_distance_deg','median'),max_nearest_assignment_distance_deg=('nearest_assignment_distance_deg','max')).reset_index().to_csv(OUT/'chirps_imerg_native_region_cell_counts.csv',index=False)
# Main figure: partial association with 0.5-degree spatial resampling sensitivity.
fig,axs=plt.subplots(1,2,figsize=(13,5.5),sharey=True)
for ax,ep in zip(axs,EPISODES):
 s=boot[(boot.episode==ep)&(boot.block_width_deg==.5)&(boot.metric=='absolute_difference_mm')].set_index('macro_region').loc[REGIONS]
 y=np.arange(len(REGIONS)); x=s.partial_rank_correlation.to_numpy()
 ax.errorbar(x,y,xerr=[x-s.interval_95_low.to_numpy(),s.interval_95_high.to_numpy()-x],fmt='o',capsize=4)
 ax.axvline(0,color='black',linewidth=.8); ax.set_title(ep); ax.set_xlabel('Partial rank correlation')
 ax.set_yticks(y,['West / coastal & upland','North / northeast','South / Damascus'])
 ax.grid(axis='x',alpha=.2)
fig.suptitle('Regional variation in IMERG randomError association\nAdjusted for IMERG intensity and month; 0.5? block resampling')
fig.tight_layout(); fig.savefig(WEB/'chirps-imerg-native-region-episode.png',dpi=190,bbox_inches='tight'); plt.close(fig)
# Month-specific coefficients for absolute disagreement.
fig,axs=plt.subplots(1,2,figsize=(13,4.8),sharey=True)
for ax,ep in zip(axs,EPISODES):
 for region in REGIONS:
  g=month_rows[(month_rows.episode==ep)&(month_rows.macro_region==region)&(month_rows.metric=='absolute_difference_mm')]
  ax.plot(g.month,g.raw_spearman,marker='o',label=region)
 ax.axhline(0,color='black',linewidth=.8); ax.set_title(ep); ax.tick_params(axis='x',rotation=45); ax.set_ylabel('Monthly Spearman rho')
axs[1].legend(fontsize=7,loc='best'); fig.suptitle('Month-specific raw association by macroregion (descriptive)'); fig.tight_layout()
fig.savefig(WEB/'chirps-imerg-native-region-monthly.png',dpi=190,bbox_inches='tight'); plt.close(fig)
lines=['# Spatial concentration of the IMERG randomError?disagreement association','','## Question and data','','This analysis asks whether the weak episode-level association between IMERG randomError and absolute CHIRPS?IMERG disagreement is spatially concentrated in broad Syrian macroregions. It uses the native 0.1? matched panel (1,788 cells per month) and the two previously selected seven-month episodes: October 2002?April 2003 and October 2018?April 2019. December 2012 is excluded.','','## Spatial assignment','','Macroregion and governorate labels were transferred from the existing 0.05? CHIRPS-cell assignment table to each 0.1? native IMERG cell centre using the nearest 0.05? centre. The native centres are offset from the 0.05? centres by approximately 0.03535? (median and maximum; diagonal half-cell offset). This is a nearest-centre label transfer, not a new polygon-intersection calculation. Boundary-adjacent cells may therefore inherit the nearest source-cell label. The three macroregions are analytical groupings, not official physiographic zones.','','| Macroregion | Native cells |','','|---|---:|']
for r in cells.groupby('macro_region').size().items(): lines.append(f'| {r[0]} | {r[1]:,} |')
lines += ['', '## Regional episode estimates', '', 'Within each region and episode, ranks of randomError and the disagreement metric were residualized against ranked log(1 + IMERG monthly precipitation) and month fixed effects. The resulting residual correlation is a partial rank association. Each episode has seven selected months; cell-months are spatially and temporally dependent.', '', '| Macroregion | Episode | Cells | Cell-months | Metric | Raw rho | Partial rho |', '|---|---|---:|---:|---|---:|---:|']
for r in summary.itertuples(index=False): lines.append(f'| {r.macro_region} | {r.episode} | {r.n_cells:,} | {r.n_cell_months:,} | {r.metric} | {r.raw_spearman:.3f} | {r.partial_rank_correlation:.3f} |')
lines += ['', '## Spatial-block resampling sensitivity', '', 'Geographic blocks were resampled within each macroregion and episode (60 draws per setting when valid). Intervals are exploratory resampling sensitivity summaries, not formal confidence intervals. One-degree blocks can leave few effective blocks in smaller regions.', '', '| Macroregion | Episode | Block width | Metric | Blocks | Valid draws | Partial rho | 95% resampling interval |', '|---|---|---:|---|---:|---:|---:|---:|']
for r in boot.itertuples(index=False): lines.append(f'| {r.macro_region} | {r.episode} | {r.block_width_deg:.1f}? | {r.metric} | {r.n_blocks} | {r.n_valid_draws} | {r.partial_rank_correlation:.3f} | {r.interval_95_low:.3f} to {r.interval_95_high:.3f} |')
lines += ['', '## Interpretation and limitations', '', 'Regional estimates are descriptive and should not be ranked as product accuracy. A regional coefficient can change with the selected months, precipitation-intensity adjustment, spatial grouping, and block width. Month-specific raw coefficients are supplied in the companion CSV and visualized separately; they are not independent temporal replications. The analysis does not establish a physical cause or a regional retrieval mechanism.', '', 'The original months were selected for prior extreme-event comparisons, not sampled randomly from the climatology. IMERG randomError is an internal product estimate, not observed error; CHIRPS is not ground truth. Residual mathematical dependence remains because IMERG precipitation is used as the intensity control. No validation, calibration, causal or accuracy claim follows.', '', '## Reproducibility', '', '- `src/analyze_chirps_imerg_native_spatial_regions.py`', '- `outputs/reports/chirps_imerg_native_region_episode_summary.csv`', '- `outputs/reports/chirps_imerg_native_region_episode_spatial_bootstrap.csv`', '- `outputs/reports/chirps_imerg_native_region_episode_monthly.csv`', '- `outputs/reports/chirps_imerg_native_region_cell_counts.csv`', '- `web/chirps-imerg-native-region-episode.png`', '- `web/chirps-imerg-native-region-monthly.png`', '']
(DOC/'CHIRPS_IMERG_SPATIAL_REGION_DIAGNOSTICS.md').write_text('\n'.join(lines),encoding='utf-8')
print('SUMMARY\n',summary.to_string(index=False)); print('\nBOOTSTRAP\n',boot.to_string(index=False)); print('\nCOUNTS\n',cells.groupby('macro_region').size())

