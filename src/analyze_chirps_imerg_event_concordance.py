from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1]
SRC=ROOT/'outputs/reports/chirps_imerg_spatial_comparison_15months_full_syria.csv'
OUT=ROOT/'outputs/reports'
WEB=ROOT/'web'
df=pd.read_csv(SRC)
months=sorted(df.month.unique())
assert len(months)==15 and df.groupby('month').size().eq(7428).all()
# Event episodes are the two genuinely consecutive seven-month windows; Dec-2012 is kept in monthly, not duration, metrics.
episodes={'2002-03': [m for m in months if m.startswith(('2002-','2003-'))],
          '2018-19': [m for m in months if m.startswith(('2018-','2019-'))]}
assert [len(v) for v in episodes.values()]==[7,7]
monthly=[]; cells=[]; summaries=[]
for threshold in [50,100,150,200]:
  for month,g in df.groupby('month',sort=True):
    a=g.chirps_mm.to_numpy()>=threshold; b=g.imerg_mm.to_numpy()>=threshold
    inter=int((a&b).sum()); union=int((a|b).sum())
    monthly.append(dict(threshold_mm=threshold,month=month,chirps_cells=int(a.sum()),imerg_cells=int(b.sum()),shared_cells=inter,union_cells=union,jaccard=inter/union if union else np.nan,chirps_only=int((a&~b).sum()),imerg_only=int((b&~a).sum())))
  for ep,ms in episodes.items():
    sub=df[df.month.isin(ms)].copy()
    wide=sub.pivot(index=['lon','lat'],columns='month',values=['chirps_mm','imerg_mm'])
    ca=wide['chirps_mm'][ms].to_numpy()>=threshold
    ia=wide['imerg_mm'][ms].to_numpy()>=threshold
    # Per-cell event duration counts and longest consecutive run within each seven-month episode.
    def longest(mask):
      out=np.zeros(mask.shape[0],dtype=int)
      for j,row in enumerate(mask):
        best=run=0
        for v in row:
          run=run+1 if v else 0; best=max(best,run)
        out[j]=best
      return out
    cd=ca.sum(axis=1); idur=ia.sum(axis=1); cl=longest(ca); il=longest(ia)
    cp=wide['chirps_mm'][ms].to_numpy().argmax(axis=1); ip=wide['imerg_mm'][ms].to_numpy().argmax(axis=1)
    ce=cd>0; ie=idur>0; both=ce&ie; union=ce|ie
    month_inter=(ca&ia).sum(); month_union=(ca|ia).sum()
    peak_match=int((cp[both]==ip[both]).sum()) if both.any() else 0
    onset_c=np.where(ce,ca.argmax(axis=1),-1); onset_i=np.where(ie,ia.argmax(axis=1),-1)
    onset_match=int((onset_c[both]==onset_i[both]).sum()) if both.any() else 0
    for k,(lon,lat) in enumerate(wide.index):
      cells.append(dict(threshold_mm=threshold,episode=ep,lon=lon,lat=lat,chirps_event_months=int(cd[k]),imerg_event_months=int(idur[k]),chirps_longest_run=int(cl[k]),imerg_longest_run=int(il[k]),chirps_event=bool(ce[k]),imerg_event=bool(ie[k]),event_presence_match=bool(ce[k]==ie[k]),both_event=bool(both[k]),chirps_peak_month=ms[int(cp[k])],imerg_peak_month=ms[int(ip[k])],peak_month_match=bool(cp[k]==ip[k]) if both[k] else np.nan,chirps_onset_month=ms[int(onset_c[k])] if ce[k] else '',imerg_onset_month=ms[int(onset_i[k])] if ie[k] else '',onset_month_match=bool(onset_c[k]==onset_i[k]) if both[k] else np.nan))
    n=len(wide); union_n=int(union.sum()); both_n=int(both.sum())
    summaries.append(dict(threshold_mm=threshold,episode=ep,n_cells=n,chirps_event_cells=int(ce.sum()),imerg_event_cells=int(ie.sum()),shared_event_cells=both_n,event_cell_jaccard=both_n/union_n if union_n else np.nan,event_presence_agreement=float((ce==ie).mean()),event_month_jaccard=month_inter/month_union if month_union else np.nan,peak_month_match_among_shared=peak_match/both_n if both_n else np.nan,onset_month_match_among_shared=onset_match/both_n if both_n else np.nan,median_duration_chirps_event_cells=float(np.median(cd[ce])) if ce.any() else np.nan,median_duration_imerg_event_cells=float(np.median(idur[ie])) if ie.any() else np.nan,median_longest_run_chirps_event_cells=float(np.median(cl[ce])) if ce.any() else np.nan,median_longest_run_imerg_event_cells=float(np.median(il[ie])) if ie.any() else np.nan))
monthly=pd.DataFrame(monthly); cells=pd.DataFrame(cells); summaries=pd.DataFrame(summaries)
monthly.to_csv(OUT/'chirps_imerg_event_month_spatial_concordance.csv',index=False)
cells.to_csv(OUT/'chirps_imerg_event_episode_cell_metrics.csv',index=False)
summaries.to_csv(OUT/'chirps_imerg_event_episode_summary.csv',index=False)
# Spatial-block bootstrap: resample geographic blocks, not individual grid cells.
rng=np.random.default_rng(20261130)
boot=[]
for width in [0.5,1.0]:
  for (threshold,ep),g in cells.groupby(['threshold_mm','episode']):
    g=g.copy(); g['block']=np.floor(g.lon/width).astype(int).astype(str)+'_'+np.floor(g.lat/width).astype(int).astype(str)
    agg=g.groupby('block').agg(chirps=('chirps_event','sum'),imerg=('imerg_event','sum'),shared=('both_event','sum'),union=('event_presence_match',lambda x: 0),peak_match=('peak_month_match',lambda x: int((x==True).sum())),both=('both_event','sum')).reset_index()
    # Union count is n(A)+n(B)-n(intersection), not the agreement count.
    agg['union']=agg.chirps+agg.imerg-agg.shared
    vals=agg[['chirps','imerg','shared','union','peak_match','both']].to_numpy(dtype=float)
    reps=[]
    for _ in range(1000):
      pick=rng.integers(0,len(vals),len(vals)); z=vals[pick].sum(axis=0)
      reps.append((z[2]/z[3] if z[3] else np.nan,z[4]/z[5] if z[5] else np.nan))
    a=np.asarray(reps,dtype=float)
    for metric,j in [('event_cell_jaccard',0),('peak_month_match',1)]:
      boot.append(dict(threshold_mm=threshold,episode=ep,block_width_deg=width,metric=metric,blocks=len(vals),estimate=float(np.nanmedian(a[:,j])),ci95_low=float(np.nanquantile(a[:,j],.025)),ci95_high=float(np.nanquantile(a[:,j],.975)),replicates=1000,seed=20261130))
boot=pd.DataFrame(boot)
boot.to_csv(OUT/'chirps_imerg_event_concordance_spatial_block_bootstrap.csv',index=False)
# Plot per-month spatial Jaccard, keeping the isolated Dec-2012 month visible.
fig,axs=plt.subplots(2,2,figsize=(13,8),sharex=True,sharey=True)
for ax,t in zip(axs.flat,[50,100,150,200]):
  z=monthly[monthly.threshold_mm==t]
  ax.plot(z.month,z.jaccard,marker='o',linewidth=1.8)
  ax.set_title(f'{t} mm/month threshold'); ax.set_ylim(0,1); ax.grid(alpha=.25); ax.tick_params(axis='x',rotation=55)
  ax.set_ylabel('Spatial Jaccard')
fig.suptitle('Monthly CHIRPS–IMERG event-footprint overlap\n15 selected months; 7,428 matched Syria grid cells',fontsize=14)
fig.tight_layout()
fig.savefig(WEB/'chirps-imerg-event-concordance.png',dpi=220,bbox_inches='tight'); plt.close(fig)
lines=['# CHIRPS–IMERG event timing and spatial concordance','',
'## Scope and design','',
'This analysis reuses the matched 7,428-cell Syria panel for 15 selected months (111,420 cell-month pairs): October 2002–April 2003, December 2012, and October 2018–April 2019. It does not extend the IMERG comparison to a continuous climatology. Four absolute monthly precipitation thresholds (50, 100, 150 and 200 mm) define an event at a cell-month. Monthly spatial Jaccard measures overlap of the two products’ event footprints. Episode metrics are computed separately for the two contiguous seven-month windows; December 2012 is retained only in month-specific metrics because it is an isolated selected month.', '',
'For each episode and threshold, event presence means at least one threshold-exceeding month; event duration is the number of qualifying months; longest run counts consecutive qualifying months. Onset and peak month are compared only for cells where both products register an event. Peak month is the month of each product’s maximum precipitation within that episode, which need not exceed the event threshold.', '',
'## Results','',
'### Monthly spatial overlap','',
'| Threshold | Month | CHIRPS event cells | IMERG event cells | Shared | Jaccard |','|---:|---|---:|---:|---:|---:|']
for r in monthly.itertuples(): lines.append(f'| {r.threshold_mm} | {r.month} | {r.chirps_cells} | {r.imerg_cells} | {r.shared_cells} | {r.jaccard:.3f} |')
lines += ['', '### Episode-level temporal concordance','',
'| Threshold | Episode | CHIRPS event cells | IMERG event cells | Shared | Event-cell Jaccard | Presence agreement? | Peak-month match* | Onset match* |','|---:|---|---:|---:|---:|---:|---:|---:|---:|']
for r in summaries.itertuples(): lines.append(f'| {r.threshold_mm} | {r.episode} | {r.chirps_event_cells} | {r.imerg_event_cells} | {r.shared_event_cells} | {r.event_cell_jaccard:.3f} | {r.event_presence_agreement:.3f} | {r.peak_month_match_among_shared:.3f} | {r.onset_month_match_among_shared:.3f} |')
lines += ['', '*Among cells with an event in both products. Overall presence agreement includes cells where neither product crosses the threshold and can be high when events are rare. Event-cell Jaccard is more informative for sparse events.','',
'### Geographic block-bootstrap sensitivity','',
'Geographic blocks were resampled (1,000 replicates; seed 20261130) at 0.5- and 1.0-degree widths. These intervals describe spatial sensitivity within this selected panel; they are not population-level sampling uncertainty.','',
'| Threshold | Episode | Block width | Metric | Blocks | Estimate | 95% interval |','|---:|---|---:|---|---:|---:|---:|']
for r in boot.itertuples(): lines.append(f'| {r.threshold_mm} | {r.episode} | {r.block_width_deg:.1f} deg | {r.metric} | {r.blocks} | {r.estimate:.3f} | {r.ci95_low:.3f}-{r.ci95_high:.3f} |')
lines += ['', '## Interpretation and limitations','',
'These metrics distinguish footprint overlap from event timing: two products can flag the same cell somewhere in an episode but disagree on the months in which the threshold is crossed. Episode summaries are conditional on two selected seven-month windows and the thresholds; they are not unbiased estimates of general product agreement. December 2012 is a single selected month and cannot support event-duration or onset inference.','',
'The IMERG values in this panel were previously matched/interpolated to CHIRPS cell centres. The nominal 0.05-degree cell count must not be interpreted as 7,428 independent native-resolution IMERG observations. Spatial dependence, differing product support, selection of months for prior extreme-event analysis, and the absence of ground truth remain. These are descriptive concordance diagnostics, not product validation, causal attribution, or evidence that either product is correct.','',
'## Outputs','',
'- `outputs/reports/chirps_imerg_event_month_spatial_concordance.csv` - per-month event-footprint overlap by threshold.','- `outputs/reports/chirps_imerg_event_episode_cell_metrics.csv` - cell-level event presence, duration, longest run, onset and peak month.','- `outputs/reports/chirps_imerg_event_episode_summary.csv` - episode-level summary metrics.','- `outputs/reports/chirps_imerg_event_concordance_spatial_block_bootstrap.csv` - geographic block-bootstrap sensitivity.','- `web/chirps-imerg-event-concordance.png` - monthly spatial Jaccard plot.','']
( ROOT/'docs/CHIRPS_IMERG_EVENT_CONCORDANCE.md').write_text('\n'.join(lines),encoding='utf-8')
print('MONTHLY\n',monthly.groupby('threshold_mm').jaccard.agg(['min','median','max']).round(3).to_string())
print('EPISODES\n',summaries.round(3).to_string(index=False))
print('rows',len(monthly),len(cells),len(summaries))
