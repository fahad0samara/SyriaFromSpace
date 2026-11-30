from pathlib import Path
import numpy as np, pandas as pd
from scipy.stats import rankdata, spearmanr
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'outputs/reports'; DOC=ROOT/'docs'; WEB=ROOT/'web'
d=pd.read_csv(OUT/'chirps_imerg_native_0p1deg_matched_panel.csv')
d['month_num']=pd.to_datetime(d.month+'-01').dt.month
d['absolute_difference_mm']=(d.chirps_native_0p1_mm-d.imerg_native_0p1_mm).abs()
d['mean_intensity_mm']=(d.chirps_native_0p1_mm+d.imerg_native_0p1_mm)/2
d['relative_absolute_difference']=d.absolute_difference_mm/(d.mean_intensity_mm+1)
EPISODES={'2002-03': [f'{y}-{m:02d}' for y,m in [(2002,10),(2002,11),(2002,12),(2003,1),(2003,2),(2003,3),(2003,4)]], '2018-19':[f'{y}-{m:02d}' for y,m in [(2018,10),(2018,11),(2018,12),(2019,1),(2019,2),(2019,3),(2019,4)]]}
METRICS=['absolute_difference_mm','relative_absolute_difference']
def partial(g,metric):
 x=rankdata(g.imerg_random_error_mm_hr.to_numpy()); y=rankdata(g[metric].to_numpy()); z=rankdata(np.log1p(g.imerg_native_0p1_mm.to_numpy()))
 m=pd.get_dummies(g.month,drop_first=True,dtype=float).to_numpy(); X=np.column_stack([np.ones(len(g)),z,m])
 rx=x-X@np.linalg.lstsq(X,x,rcond=None)[0]; ry=y-X@np.linalg.lstsq(X,y,rcond=None)[0]
 return float(np.corrcoef(rx,ry)[0,1])
summary=[]; loo=[]; monthly=[]
for ep,months in EPISODES.items():
 g=d[d.month.isin(months)]
 for metric in METRICS:
  summary.append({'episode':ep,'months':','.join(months),'n_months':g.month.nunique(),'n_cell_months':len(g),'n_cells':g[['lon','lat']].drop_duplicates().shape[0],'metric':metric,'raw_spearman':spearmanr(g.imerg_random_error_mm_hr,g[metric]).statistic,'partial_rank_correlation':partial(g,metric)})
  for dropped in months:
   h=g[g.month!=dropped]
   loo.append({'episode':ep,'metric':metric,'omitted_month':dropped,'remaining_months':h.month.nunique(),'partial_rank_correlation':partial(h,metric)})
  for month,h in g.groupby('month',sort=True):
   monthly.append({'episode':ep,'month':month,'metric':metric,'n_cells':len(h),'raw_spearman':spearmanr(h.imerg_random_error_mm_hr,h[metric]).statistic})
summary=pd.DataFrame(summary); loo=pd.DataFrame(loo); monthly=pd.DataFrame(monthly)
summary.to_csv(OUT/'chirps_imerg_native_episode_summary.csv',index=False); loo.to_csv(OUT/'chirps_imerg_native_episode_leave_one_month_out.csv',index=False); monthly.to_csv(OUT/'chirps_imerg_native_episode_monthly.csv',index=False)
# Spatial block resampling: sample geographic blocks, keeping all months for each selected block.
cells=d[['lon','lat']].drop_duplicates(); boot=[]
for ep,months in EPISODES.items():
 base=d[d.month.isin(months)].copy()
 for width in [.5,1.0]:
  c=cells.copy(); c['block']=np.floor(c.lon/width).astype(str)+'_'+np.floor(c.lat/width).astype(str); mp=c.set_index(['lon','lat']).block
  base['block']=[mp.loc[(x,y)] for x,y in zip(base.lon,base.lat)]; blocks=np.array(sorted(base.block.unique()))
  for metric in METRICS:
   vals=[]; rng=np.random.default_rng(20261130+int(width*10)+(0 if ep=='2002-03' else 100))
   for _ in range(100):
    chosen=rng.choice(blocks,size=len(blocks),replace=True); sample=pd.concat([base[base.block==b] for b in chosen],ignore_index=True)
    if sample.imerg_random_error_mm_hr.nunique()>1 and sample[metric].nunique()>1:
     v=partial(sample,metric)
     if np.isfinite(v): vals.append(v)
   point=partial(base,metric)
   boot.append({'episode':ep,'block_width_deg':width,'metric':metric,'n_blocks':len(blocks),'n_bootstrap':len(vals),'partial_rank_correlation':point,'interval_95_low':float(np.quantile(vals,.025)),'interval_95_high':float(np.quantile(vals,.975))})
boot=pd.DataFrame(boot); boot.to_csv(OUT/'chirps_imerg_native_episode_spatial_bootstrap.csv',index=False)
# Figure for absolute disagreement
fig,axs=plt.subplots(1,2,figsize=(12,4.8))
for ax,width in zip(axs,[.5,1.0]):
 sub=boot[(boot.block_width_deg==width)&(boot.metric=='absolute_difference_mm')].set_index('episode').loc[list(EPISODES)]
 x=np.arange(len(sub)); y=sub.partial_rank_correlation.to_numpy()
 ax.errorbar(x,y,yerr=[y-sub.interval_95_low.to_numpy(),sub.interval_95_high.to_numpy()-y],fmt='o',capsize=5)
 ax.axhline(0,linewidth=.8); ax.set_xticks(x,list(sub.index)); ax.set_ylabel('Partial rank correlation'); ax.set_title(f'{width:.1f}° spatial blocks')
fig.suptitle('Episode-specific IMERG randomError association\nAdjusted for IMERG intensity and month'); fig.tight_layout(); fig.savefig(WEB/'chirps-imerg-native-episode-sensitivity.png',dpi=190,bbox_inches='tight'); plt.close(fig)
# LOO plot
fig,ax=plt.subplots(figsize=(11,5))
for ep in EPISODES:
 h=loo[(loo.episode==ep)&(loo.metric=='absolute_difference_mm')]
 ax.plot(h.omitted_month,h.partial_rank_correlation,marker='o',label=ep)
ax.axhline(0,linewidth=.8); ax.set_ylabel('Partial rank correlation after omitting month'); ax.set_xlabel('Omitted month'); ax.set_title('Leave-one-month-out stability by episode'); ax.legend(); fig.autofmt_xdate(); fig.tight_layout(); fig.savefig(WEB/'chirps-imerg-native-episode-leave-one-out.png',dpi=190,bbox_inches='tight'); plt.close(fig)
lines=['# Episode-specific robustness of IMERG randomError association','', '## Scope and design','', 'This analysis separates the two seven-month selected wet-season episodes (October 2002–April 2003 and October 2018–April 2019) and excludes December 2012 from both episode estimates. It uses the same native 0.1° matched-support panel, 1,788 cells per month. Within each episode, partial rank correlations relate IMERG randomError to absolute or relative absolute CHIRPS–IMERG disagreement, adjusting for ranked log(1 + IMERG precipitation) and month fixed effects. These are descriptive, selected-episode analyses, not independent validation.','', '## Episode estimates','', '| Episode | Months | Cell-months | Metric | Raw rho | Partial rho |','|---|---:|---:|---|---:|---:|']
for r in summary.itertuples(index=False): lines.append(f'| {r.episode} | {r.n_months} | {r.n_cell_months:,} | {r.metric} | {r.raw_spearman:.3f} | {r.partial_rank_correlation:.3f} |')
lines += ['', '## Spatial-block resampling sensitivity','', 'Geographic blocks were resampled 100 times within each episode, retaining all monthly observations for selected blocks. The intervals below are resampling sensitivity summaries, not formal confidence intervals; block counts are limited.','', '| Episode | Block width | Metric | Blocks | Valid draws | Partial rho | 95% resampling interval |','|---|---:|---|---:|---:|---:|---:|']
for r in boot.itertuples(index=False): lines.append(f'| {r.episode} | {r.block_width_deg:.1f}° | {r.metric} | {r.n_blocks} | {r.n_bootstrap} | {r.partial_rank_correlation:.3f} | {r.interval_95_low:.3f} to {r.interval_95_high:.3f} |')
lines += ['', '## Leave-one-month-out sensitivity','', 'Each episode was re-estimated seven times, omitting one month per run. This checks whether an episode-level result is dominated by a single selected month; it does not make the remaining months independent. The full results are in outputs/reports/chirps_imerg_native_episode_leave_one_month_out.csv.','', '| Episode | Metric | Omitted month | Remaining months | Partial rho |','|---|---|---|---:|---:|']
for r in loo[loo.metric=='absolute_difference_mm'].itertuples(index=False): lines.append(f'| {r.episode} | absolute difference | {r.omitted_month} | {r.remaining_months} | {r.partial_rank_correlation:.3f} |')
lines += ['', '## Month-specific raw associations','', 'The month-specific coefficients are provided in outputs/reports/chirps_imerg_native_episode_monthly.csv. They are spatial cross-sections, not independent temporal replications.','', '## Interpretation and limitations','', 'The episode split tests repeatability across two selected episodes, not general seasonal reproducibility. The original 15 months were selected for earlier event/extreme analyses, so both seven-month episodes are selection-conditioned and cannot represent all winters. The adjustment uses IMERG precipitation amount, which is part of the same product as randomError; residual mathematical dependence and unmeasured confounding remain possible. CHIRPS is not ground truth, and IMERG randomError is an internal estimate rather than observed error. No product validation, calibration, causal inference, or accuracy conclusion follows.','', 'December 2012 is excluded from the episode estimates by design; the two episodes are 2002–03 and 2018–19 only. Spatial blocks and month fixed effects do not eliminate all spatial or temporal dependence.','', '## Reproducibility','', '- src/analyze_chirps_imerg_native_episode_robustness.py','- outputs/reports/chirps_imerg_native_episode_summary.csv','- outputs/reports/chirps_imerg_native_episode_spatial_bootstrap.csv','- outputs/reports/chirps_imerg_native_episode_leave_one_month_out.csv','- outputs/reports/chirps_imerg_native_episode_monthly.csv','- web/chirps-imerg-native-episode-sensitivity.png','- web/chirps-imerg-native-episode-leave-one-out.png','']
(DOC/'CHIRPS_IMERG_EPISODE_ROBUSTNESS.md').write_text('\n'.join(lines),encoding='utf-8')
print('EPISODE SUMMARY\n',summary.to_string(index=False)); print('\nBOOTSTRAP\n',boot.to_string(index=False)); print('\nLOO ABSOLUTE\n',loo[loo.metric=='absolute_difference_mm'].to_string(index=False)); print('\nMONTHLY ABSOLUTE\n',monthly[monthly.metric=='absolute_difference_mm'].to_string(index=False))

