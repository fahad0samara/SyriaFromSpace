"""Test whether IMERG random-error/disagreement association persists within intensity strata."""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.stats import spearmanr, rankdata
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'outputs/reports'; WEB=ROOT/'web'; DOC=ROOT/'docs'
d=pd.read_csv(OUT/'chirps_imerg_native_0p1deg_matched_panel.csv')
d['absolute_difference_mm']=(d.chirps_native_0p1_mm-d.imerg_native_0p1_mm).abs()
d['mean_intensity_mm']=(d.chirps_native_0p1_mm+d.imerg_native_0p1_mm)/2
d['relative_absolute_difference']=d.absolute_difference_mm/(d.mean_intensity_mm+1.0)
d['intensity_bin']=pd.cut(d.imerg_native_0p1_mm,[-0.001,25,50,100,200,np.inf],labels=['0-25','25-50','50-100','100-200','200+'])
# Within-bin correlations, overall and month-demeaned diagnostic sensitivity.
binrows=[]
for label,g in d.groupby('intensity_bin',observed=True):
 for metric in ['absolute_difference_mm','relative_absolute_difference']:
  binrows.append({'intensity_bin_mm':str(label),'n':len(g),'metric':metric,'spearman_rho':spearmanr(g.imerg_random_error_mm_hr,g[metric]).statistic,'median_random_error_mm_hr':g.imerg_random_error_mm_hr.median(),'median_metric':g[metric].median()})
bins=pd.DataFrame(binrows); bins.to_csv(OUT/'chirps_imerg_native_intensity_strata.csv',index=False)
# Partial rank correlation controlling log1p IMERG monthly amount and month fixed effects.
def partial_rank(g, metric):
 x=rankdata(g.imerg_random_error_mm_hr.to_numpy()); y=rankdata(g[metric].to_numpy()); z=rankdata(np.log1p(g.imerg_native_0p1_mm.to_numpy()))
 M=pd.get_dummies(g.month,drop_first=True,dtype=float).to_numpy()
 X=np.column_stack([np.ones(len(g)),z,M])
 rx=x-X@np.linalg.lstsq(X,x,rcond=None)[0]; ry=y-X@np.linalg.lstsq(X,y,rcond=None)[0]
 return float(np.corrcoef(rx,ry)[0,1])
partial=[]
for metric in ['absolute_difference_mm','relative_absolute_difference']:
 partial.append({'metric':metric,'n':len(d),'partial_rank_correlation':partial_rank(d,metric),'controls':'log1p(IMERG monthly precipitation) + month fixed effects'})
partial=pd.DataFrame(partial); partial.to_csv(OUT/'chirps_imerg_native_intensity_partial_rank.csv',index=False)
# Spatial blocks retain all months for sampled cells. Bootstrap bin-specific correlations and partial rank correlation.
cell=d[['lon','lat']].drop_duplicates().copy(); bootrows=[]
for width in [0.5,1.0]:
 c=cell.copy(); c['block']=np.floor(c.lon/width).astype(str)+'_'+np.floor(c.lat/width).astype(str)
 mp=c.set_index(['lon','lat']).block; dd=d.copy(); dd['block']=[mp.loc[(x,y)] for x,y in zip(dd.lon,dd.lat)]
 blocks=np.array(sorted(dd.block.unique())); rng=np.random.default_rng(20261201+int(width*10))
 # Keep bootstrap modest but report actual successful draws.
 for label in dd.intensity_bin.cat.categories:
  base=dd[dd.intensity_bin==label]
  if len(base)<100: continue
  vals=[]
  for _ in range(60):
   chosen=rng.choice(blocks,size=len(blocks),replace=True)
   sample=pd.concat([dd.loc[dd.block==b] for b in chosen],ignore_index=True)
   sample=sample[sample.intensity_bin==label]
   if len(sample)>20 and sample.imerg_random_error_mm_hr.nunique()>1 and sample.absolute_difference_mm.nunique()>1:
    vals.append(spearmanr(sample.imerg_random_error_mm_hr,sample.absolute_difference_mm).statistic)
  bootrows.append({'block_width_deg':width,'stratum':str(label),'n_blocks':len(blocks),'n_bootstrap':len(vals),'rho':spearmanr(base.imerg_random_error_mm_hr,base.absolute_difference_mm).statistic,'ci95_low':np.quantile(vals,.025),'ci95_high':np.quantile(vals,.975)})
 for metric in ['absolute_difference_mm','relative_absolute_difference']:
  vals=[]
  for _ in range(60):
   chosen=rng.choice(blocks,size=len(blocks),replace=True)
   sample=pd.concat([dd.loc[dd.block==b] for b in chosen],ignore_index=True)
   if len(sample)>100: vals.append(partial_rank(sample,metric))
  bootrows.append({'block_width_deg':width,'stratum':'ALL_PARTIAL_'+metric,'n_blocks':len(blocks),'n_bootstrap':len(vals),'rho':partial_rank(dd,metric),'ci95_low':np.quantile(vals,.025),'ci95_high':np.quantile(vals,.975)})
boot=pd.DataFrame(bootrows); boot.to_csv(OUT/'chirps_imerg_native_intensity_spatial_bootstrap.csv',index=False)
# Figure: correlation by IMERG intensity and block intervals.
fig,axs=plt.subplots(1,2,figsize=(12,4.8))
labels=['0-25','25-50','50-100','100-200','200+']
g= bins[bins.metric=='absolute_difference_mm'].set_index('intensity_bin_mm').loc[labels]
axs[0].bar(labels,g.spearman_rho); axs[0].axhline(0,linewidth=.8); axs[0].set_xlabel('IMERG monthly precipitation (mm)'); axs[0].set_ylabel('Spearman rho'); axs[0].set_title('Random error vs absolute difference\nwithin intensity strata')
for width,marker in [(0.5,'o'),(1.0,'s')]:
 b=boot[(boot.block_width_deg==width)&boot.stratum.str.startswith('ALL_PARTIAL_absolute_difference_mm')].iloc[0]
 axs[1].errorbar([f'{width:.1f}?'],[b.rho],yerr=[[b.rho-b.ci95_low],[b.ci95_high-b.rho]],fmt=marker,capsize=5,label=f'{width:.1f}-degree blocks')
axs[1].axhline(0,linewidth=.8); axs[1].set_ylabel('Partial Spearman rho'); axs[1].set_title('After controlling intensity and month'); axs[1].legend()
fig.suptitle('Does the IMERG random-error association persist after intensity control?\n15 selected months | 1,788 native-grid cells/month',fontsize=11)
fig.tight_layout(); fig.savefig(WEB/'chirps-imerg-native-intensity-control.png',dpi=190,bbox_inches='tight'); plt.close(fig)
# Report
lines=['# Intensity-controlled IMERG diagnostic analysis','',
'## Question and scope','',
'This follow-up tests whether the positive association between IMERG randomError and absolute CHIRPS-IMERG disagreement remains after comparing cells with similar IMERG monthly precipitation. It uses the same selected 15 months, 1,788 complete-support native 0.1-degree cells per month, and 26,820 cell-month records. IMERG monthly precipitation is used as the intensity stratifier because randomError is an IMERG internal diagnostic. This is a sensitivity analysis, not independent validation.','',
'## Within-intensity strata','',
'Cells were grouped by IMERG monthly precipitation: 0-25, 25-50, 50-100, 100-200, and >200 mm/month. Correlations are Spearman rank correlations between IMERG randomError (mm/hr) and product disagreement. The relative absolute difference is |CHIRPS-IMERG| divided by mean(CHIRPS, IMERG)+1 mm.','',
'| IMERG amount (mm/month) | n | Metric | Spearman rho | Median randomError (mm/hr) | Median metric |','|---|---:|---|---:|---:|---:|']
for r in bins.itertuples(index=False): lines.append(f'| {r.intensity_bin_mm} | {r.n} | {r.metric} | {r.spearman_rho:.3f} | {r.median_random_error_mm_hr:.3f} | {r.median_metric:.3f} |')
lines += ['', '## Partial rank correlation','', 'A pooled partial rank correlation was calculated by ranking the diagnostic and disagreement metric, then residualizing both against ranked log(1+IMERG monthly precipitation) and month fixed effects. This controls a monotonic intensity association and month-wide offsets, but not all spatial, retrieval, or storm-regime confounding.', '', '| Metric | n | Partial Spearman rho | Controls |','|---|---:|---:|---|']
for r in partial.itertuples(index=False): lines.append(f'| {r.metric} | {r.n} | {r.partial_rank_correlation:.3f} | {r.controls} |')
lines += ['', '## Spatial-block bootstrap','', 'Geographic blocks were resampled with replacement while retaining all months for sampled cells. Intervals are sensitivity ranges; they are not causal estimates. Each setting uses 60 bootstrap draws when valid.', '', '| Block width | Stratum / metric | Blocks | Valid draws | rho | 95% interval |','|---:|---|---:|---:|---:|---:|']
for r in boot.itertuples(index=False): lines.append(f'| {r.block_width_deg:.1f} degree | {r.stratum} | {r.n_blocks} | {r.n_bootstrap} | {r.rho:.3f} | {r.ci95_low:.3f} to {r.ci95_high:.3f} |')
lines += ['', '## Interpretation','',
'Controlling for IMERG precipitation intensity and month substantially attenuates the pooled association between randomError and absolute product disagreement compared with the unadjusted month-demeaned rank association reported in the companion diagnostic analysis. Within-intensity-stratum correlations remain positive but modest and vary across bins. This suggests that part of the raw association is associated with precipitation intensity; the residual association is weaker and should not be interpreted as a calibrated error relationship. The relative disagreement metric provides a complementary scale-normalized view.', '',
'Neither IMERG nor CHIRPS is ground truth. The IMERG randomError field is a product-internal estimate, not an observed error. Intensity stratification uses IMERG itself and therefore is not independent of the diagnostic. Month fixed effects and geographic block resampling do not remove all confounding. The 15 months were selected for prior comparison and are not climatologically representative. No causal, accuracy, or calibration conclusion is warranted.', '',
'## Reproducibility','',
'- `src/analyze_chirps_imerg_native_intensity_control.py` - analysis and figure generation.',
'- `outputs/reports/chirps_imerg_native_intensity_strata.csv` - within-bin associations.',
'- `outputs/reports/chirps_imerg_native_intensity_partial_rank.csv` - intensity- and month-adjusted rank correlations.',
'- `outputs/reports/chirps_imerg_native_intensity_spatial_bootstrap.csv` - spatial-block sensitivity intervals.',
'- `web/chirps-imerg-native-intensity-control.png` - figure.', '']
(DOC/'CHIRPS_IMERG_NATIVE_INTENSITY_CONTROL.md').write_text('\n'.join(lines),encoding='utf-8')
print('STRATA\n',bins.to_string(index=False)); print('\nPARTIAL\n',partial.to_string(index=False)); print('\nBOOTSTRAP\n',boot.to_string(index=False))

