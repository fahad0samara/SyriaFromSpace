"""Relate native-grid CHIRPS-IMERG disagreement to IMERG internal diagnostics.
Descriptive analysis only; no diagnostic is treated as independent truth.
"""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.stats import spearmanr, pearsonr

ROOT=Path(__file__).resolve().parents[2]
SOURCE_OUT=ROOT/'outputs/reports'
OUT=ROOT/'outputs/work/imerg_recovery_20261215'/'reports'
WEB=ROOT/'outputs/work/imerg_recovery_20261215'/'web'
DOC=ROOT/'outputs/work/imerg_recovery_20261215'/'docs'
OUT.mkdir(exist_ok=True,parents=True); WEB.mkdir(exist_ok=True,parents=True); DOC.mkdir(exist_ok=True,parents=True)
OUT.mkdir(exist_ok=True,parents=True); WEB.mkdir(exist_ok=True,parents=True)
d=pd.read_csv(OUT/'chirps_imerg_native_0p1deg_matched_panel.csv')
d['difference_mm']=d.chirps_native_0p1_mm-d.imerg_native_0p1_mm
d['absolute_difference_mm']=d.difference_mm.abs()
d['ratio_chirps_imerg']=d.chirps_native_0p1_mm/d.imerg_native_0p1_mm.where(d.imerg_native_0p1_mm>0)
d['log_ratio']=np.log(d.ratio_chirps_imerg.clip(lower=1e-8))
metrics=['difference_mm','absolute_difference_mm','log_ratio']
diags=['imerg_gauge_relative_weight_pct','imerg_random_error_mm_hr','imerg_quality_index']
# Month-demeaned values remove month-level shifts; rank correlations remain descriptive.
for c in diags+metrics:
    d[c+'_monthdev']=d[c]-d.groupby('month')[c].transform('median')
rows=[]
for diag in diags:
  for metric in metrics:
    xx=d[diag+'_monthdev']; yy=d[metric+'_monthdev']
    rows.append({'diagnostic':diag,'metric':metric,'within_month_demeaned_spearman':spearmanr(xx,yy).statistic,'within_month_demeaned_pearson':pearsonr(xx,yy).statistic})
assoc=pd.DataFrame(rows)
assoc.to_csv(OUT/'chirps_imerg_native_diagnostic_associations.csv',index=False)
monthly=[]
for month,g in d.groupby('month'):
  for diag in diags:
    for metric in metrics:
      monthly.append({'month':month,'diagnostic':diag,'metric':metric,'n':len(g),'spearman':spearmanr(g[diag],g[metric]).statistic,'pearson':pearsonr(g[diag],g[metric]).statistic})
mon=pd.DataFrame(monthly); mon.to_csv(OUT/'chirps_imerg_native_diagnostic_monthly_correlations.csv',index=False)
# Spatial-block bootstrap resamples 0.5- and 1-degree blocks, retaining all months per cell.
cell=d[['lon','lat']].drop_duplicates().copy()
for width in [0.5,1.0]:
  cell['block']=np.floor(cell.lon/width).astype(str)+'_'+np.floor(cell.lat/width).astype(str)
  block_map=cell.set_index(['lon','lat']).block
  dd=d.copy(); dd['block']=[block_map.loc[(x,y)] for x,y in zip(dd.lon,dd.lat)]
  blocks=np.array(sorted(dd.block.unique()))
  rng=np.random.default_rng(20261130+int(width*10))
  for diag,metric in [('imerg_gauge_relative_weight_pct','difference_mm'),('imerg_gauge_relative_weight_pct','absolute_difference_mm'),('imerg_random_error_mm_hr','difference_mm'),('imerg_random_error_mm_hr','absolute_difference_mm'),('imerg_quality_index','absolute_difference_mm')]:
    xcol=diag+'_monthdev'; ycol=metric+'_monthdev'
    vals=[]
    for _ in range(250):
      chosen=rng.choice(blocks,size=len(blocks),replace=True)
      pieces=[]
      for j,b in enumerate(chosen):
        z=dd.loc[dd.block==b,[xcol,ycol]].copy()
        pieces.append(z)
      sample=pd.concat(pieces,ignore_index=True)
      if sample[xcol].nunique()>1 and sample[ycol].nunique()>1:
        vals.append(spearmanr(sample[xcol],sample[ycol]).statistic)
    point=spearmanr(dd[xcol],dd[ycol]).statistic
    rows_out={'block_width_deg':width,'diagnostic':diag,'metric':metric,'n_blocks':len(blocks),'n_bootstrap':len(vals),'rho':point,'ci95_low':np.quantile(vals,.025),'ci95_high':np.quantile(vals,.975)}
    # collect after loop
    if 'bootrows' not in globals(): bootrows=[]
    bootrows.append(rows_out)
boot=pd.DataFrame(bootrows); boot.to_csv(OUT/'chirps_imerg_native_diagnostic_spatial_block_bootstrap.csv',index=False)
# Compact summary tables
summ=[]
for diag in diags:
 for metric in metrics:
  g=mon[(mon.diagnostic==diag)&(mon.metric==metric)]
  summ.append({'diagnostic':diag,'metric':metric,'median_monthly_spearman':g.spearman.median(),'min_monthly_spearman':g.spearman.min(),'max_monthly_spearman':g.spearman.max(),'positive_months':int((g.spearman>0).sum()),'months':len(g)})
summary=pd.DataFrame(summ); summary.to_csv(OUT/'chirps_imerg_native_diagnostic_monthly_summary.csv',index=False)
# Figure: month-demeaned association strength plus monthly rank-correlation distributions.
fig,axs=plt.subplots(1,2,figsize=(13,5.2))
labels={'imerg_gauge_relative_weight_pct':'Gauge-relative weighting (%)','imerg_random_error_mm_hr':'IMERG random error (mm/hr)','imerg_quality_index':'IMERG quality index'}
for diag in diags:
 g=summary[summary.diagnostic==diag]
 vals=[g.loc[g.metric==m,'median_monthly_spearman'].iloc[0] for m in metrics]
 axs[0].plot(['Signed difference','Absolute difference','Log ratio'],vals,marker='o',label=labels[diag])
axs[0].axhline(0,linewidth=.8); axs[0].set_ylabel('Median monthly Spearman rho'); axs[0].set_title('Month-by-month diagnostic associations'); axs[0].legend(fontsize=8); axs[0].tick_params(axis='x',rotation=15)
for diag in diags:
 g=mon[(mon.diagnostic==diag)&(mon.metric=='absolute_difference_mm')]
 axs[1].scatter([labels[diag]]*len(g),g.spearman,s=24,alpha=.75,label=labels[diag])
axs[1].axhline(0,linewidth=.8); axs[1].set_ylabel('Monthly Spearman rho'); axs[1].set_title('Association with absolute product difference'); axs[1].tick_params(axis='x',rotation=18)
fig.suptitle('IMERG internal diagnostics vs CHIRPS-IMERG disagreement\nNative 0.1? grid | 15 selected months | 1,788 cells/month',fontsize=12)
fig.tight_layout(); fig.savefig(WEB/'chirps-imerg-native-diagnostics.png',dpi=190,bbox_inches='tight'); plt.close(fig)
# Human-readable report
lines=['# IMERG internal diagnostics and CHIRPS-IMERG disagreement','',
'## Scope and data','',
'This exploratory analysis uses the 1,788 complete-support native 0.1-degree IMERG cells and 15 previously selected months (26,820 cell-month records). CHIRPS v3 was area-aggregated to the native IMERG grid. The retained IMERG fields are gauge-relative weighting (%), random error (mm/hr), and precipitation quality index. They are product-internal diagnostics, not independent observations or ground truth.','',
'For each cell-month, the comparison metrics are signed CHIRPS minus IMERG difference (mm/month), its absolute value, and the log CHIRPS/IMERG ratio. To reduce confounding by month-wide shifts, pooled associations are calculated after subtracting the monthly median from both variables. Monthly correlations are also reported separately.','',
'## Within-month demeaned associations','',
'| IMERG diagnostic | Comparison metric | Spearman rho | Pearson r |','|---|---|---:|---:|']
for r in assoc.itertuples(index=False): lines.append(f'| {r.diagnostic} | {r.metric} | {r.within_month_demeaned_spearman:.3f} | {r.within_month_demeaned_pearson:.3f} |')
lines += ['', '## Monthly association summary','', '| Diagnostic | Metric | Median monthly Spearman rho | Range | Positive months |','|---|---|---:|---:|---:|']
for r in summary.itertuples(index=False): lines.append(f'| {r.diagnostic} | {r.metric} | {r.median_monthly_spearman:.3f} | {r.min_monthly_spearman:.3f} to {r.max_monthly_spearman:.3f} | {r.positive_months}/{r.months} |')
lines += ['', '## Spatial-block bootstrap sensitivity','', 'The following intervals resample geographic blocks with replacement, retaining all months for each sampled block. They are sensitivity intervals, not causal or validation intervals. The selected months and geographic cells remain a restricted, dependent sample.', '', '| Block width | Diagnostic | Metric | Blocks | rho | 95% block-bootstrap interval |','|---:|---|---|---:|---:|---:|']
for r in boot.itertuples(index=False): lines.append(f'| {r.block_width_deg:.1f}? | {r.diagnostic} | {r.metric} | {r.n_blocks} | {r.rho:.3f} | {r.ci95_low:.3f} to {r.ci95_high:.3f} |')
lines += ['', '## Interpretation','',
'The gauge-relative-weighting diagnostic has weak and month-sensitive associations with product disagreement; it does not provide a stable simple explanation of the signed difference. The random-error diagnostic shows a more consistent positive association with the absolute disagreement in many months, while its association with the signed difference is negative in most months. This is an association between an IMERG-estimated uncertainty field and inter-product disagreement, not evidence that the random-error estimate is calibrated or that IMERG is less accurate where the field is larger. The quality index is included as a secondary diagnostic and should not be interpreted as an independent quality score against observations.','',
'## Limitations','',
'- Only 15 previously selected months are included; they are not a random or climatologically representative sample.',
'- The 1,788 cells are spatially dependent; spatial-block bootstrap intervals are sensitivity checks and depend on block width and the small number of blocks.',
'- The gauge-relative-weighting, random-error, and quality-index fields are internal IMERG product diagnostics, not independent gauge observations.',
'- CHIRPS is also not ground truth. Product disagreement does not identify which product is closer to actual precipitation.',
'- Associations may reflect precipitation intensity, retrieval regime, season, geography, or other shared structure; no causal attribution is attempted.',
'- No national correction factor, calibration, or product ranking is supported by this analysis.', '',
'## Reproducibility outputs','',
'- `src/analyze_chirps_imerg_native_diagnostics.py` - analysis and figure generation.',
'- `outputs/reports/chirps_imerg_native_diagnostic_associations.csv` - month-demeaned association coefficients.',
'- `outputs/reports/chirps_imerg_native_diagnostic_monthly_correlations.csv` - all month-level correlations.',
'- `outputs/reports/chirps_imerg_native_diagnostic_monthly_summary.csv` - compact monthly summary.',
'- `outputs/reports/chirps_imerg_native_diagnostic_spatial_block_bootstrap.csv` - 0.5-degree and 1? block-bootstrap sensitivity.',
'- `web/chirps-imerg-native-diagnostics.png` - diagnostic association figure.', '']
(DOC/'CHIRPS_IMERG_NATIVE_DIAGNOSTICS.md').write_text('\n'.join(lines),encoding='utf-8')
print('Wrote diagnostics report, figure and CSVs')
print('\nWITHIN-MONTH\n',assoc.to_string(index=False))
print('\nMONTHLY SUMMARY\n',summary.to_string(index=False))
print('\nBLOCK BOOTSTRAP\n',boot.to_string(index=False))
