from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[2]; SOURCE_OUT=ROOT/'outputs/reports'; OUT=ROOT/'outputs/work/imerg_recovery_20261215'/'reports'; WEB=ROOT/'outputs/work/imerg_recovery_20261215'/'web'; DOC=ROOT/'outputs/work/imerg_recovery_20261215'/'docs'
OUT.mkdir(exist_ok=True,parents=True); WEB.mkdir(exist_ok=True,parents=True); DOC.mkdir(exist_ok=True,parents=True)
SRC=OUT/'chirps_imerg_native_0p1deg_matched_panel.csv'
df=pd.read_csv(SRC); months=sorted(df.month.unique())
assert len(months)==15 and df.groupby('month').size().eq(1788).all()
episodes={'2002-03':[m for m in months if m.startswith(('2002-','2003-'))],'2018-19':[m for m in months if m.startswith(('2018-','2019-'))]}
assert [len(x) for x in episodes.values()]==[7,7]
monthly=[]; cellrows=[]; summaries=[]
for threshold in [50,100,150,200]:
 for month,g in df.groupby('month',sort=True):
  a=g.chirps_native_0p1_mm.to_numpy()>=threshold; b=g.imerg_native_0p1_mm.to_numpy()>=threshold
  inter=int((a&b).sum()); union=int((a|b).sum())
  monthly.append(dict(threshold_mm=threshold,month=month,chirps_cells=int(a.sum()),imerg_cells=int(b.sum()),shared_cells=inter,union_cells=union,jaccard=inter/union if union else np.nan,chirps_only=int((a&~b).sum()),imerg_only=int((b&~a).sum())))
 for ep,ms in episodes.items():
  sub=df[df.month.isin(ms)].copy(); wide=sub.pivot(index=['lon','lat'],columns='month',values=['chirps_native_0p1_mm','imerg_native_0p1_mm'])
  ca=wide['chirps_native_0p1_mm'][ms].to_numpy()>=threshold; ia=wide['imerg_native_0p1_mm'][ms].to_numpy()>=threshold
  def longest(mask):
   out=np.zeros(mask.shape[0],dtype=int)
   for j,row in enumerate(mask):
    best=run=0
    for v in row: run=run+1 if v else 0; best=max(best,run)
    out[j]=best
   return out
  cd=ca.sum(axis=1); idur=ia.sum(axis=1); cl=longest(ca); il=longest(ia); ce=cd>0; ie=idur>0; both=ce&ie; union=ce|ie
  cp=wide['chirps_native_0p1_mm'][ms].to_numpy().argmax(axis=1); ip=wide['imerg_native_0p1_mm'][ms].to_numpy().argmax(axis=1)
  onset_c=np.where(ce,ca.argmax(axis=1),-1); onset_i=np.where(ie,ia.argmax(axis=1),-1)
  for k,(lon,lat) in enumerate(wide.index):
   cellrows.append(dict(threshold_mm=threshold,episode=ep,lon=lon,lat=lat,chirps_event_months=int(cd[k]),imerg_event_months=int(idur[k]),chirps_longest_run=int(cl[k]),imerg_longest_run=int(il[k]),chirps_event=bool(ce[k]),imerg_event=bool(ie[k]),both_event=bool(both[k]),peak_month_match=bool(cp[k]==ip[k]) if both[k] else np.nan,onset_month_match=bool(onset_c[k]==onset_i[k]) if both[k] else np.nan))
  bothn=int(both.sum()); unionn=int(union.sum()); month_inter=int((ca&ia).sum()); month_union=int((ca|ia).sum())
  summaries.append(dict(threshold_mm=threshold,episode=ep,n_cells=len(wide),chirps_event_cells=int(ce.sum()),imerg_event_cells=int(ie.sum()),shared_event_cells=bothn,event_cell_jaccard=bothn/unionn if unionn else np.nan,event_presence_agreement=float((ce==ie).mean()),event_month_jaccard=month_inter/month_union if month_union else np.nan,peak_month_match_among_shared=float((cp[both]==ip[both]).mean()) if bothn else np.nan,onset_month_match_among_shared=float((onset_c[both]==onset_i[both]).mean()) if bothn else np.nan,median_duration_chirps_event_cells=float(np.median(cd[ce])) if ce.any() else np.nan,median_duration_imerg_event_cells=float(np.median(idur[ie])) if ie.any() else np.nan))
monthly=pd.DataFrame(monthly); cells=pd.DataFrame(cellrows); summaries=pd.DataFrame(summaries)
monthly.to_csv(OUT/'chirps_imerg_native_event_monthly_concordance.csv',index=False)
cells.to_csv(OUT/'chirps_imerg_native_event_episode_cells.csv',index=False)
summaries.to_csv(OUT/'chirps_imerg_native_event_episode_summary.csv',index=False)
# Geographic block bootstrap at 0.5 and 1.0 degrees.
rng=np.random.default_rng(20261130); boot=[]
for (threshold,ep),g in cells.groupby(['threshold_mm','episode']):
 for width in [.5,1.0]:
  z=g.copy(); z['block']=np.floor(z.lon/width).astype(int).astype(str)+'_'+np.floor(z.lat/width).astype(int).astype(str)
  ag=z.groupby('block').agg(ch=('chirps_event','sum'),im=('imerg_event','sum'),shared=('both_event','sum'),peak=('peak_month_match',lambda x:int((x==True).sum())),both=('both_event','sum')).reset_index()
  ag['union']=ag.ch+ag.im-ag.shared; v=ag[['shared','union','peak','both']].to_numpy(float); reps=[]
  for _ in range(1000):
   q=v[rng.integers(0,len(v),len(v))].sum(axis=0); reps.append((q[0]/q[1] if q[1] else np.nan,q[2]/q[3] if q[3] else np.nan))
  a=np.asarray(reps)
  for metric,j in [('event_cell_jaccard',0),('peak_month_match',1)]: boot.append(dict(threshold_mm=threshold,episode=ep,block_width_deg=width,metric=metric,blocks=len(v),estimate=float(np.nanmedian(a[:,j])),ci95_low=float(np.nanquantile(a[:,j],.025)),ci95_high=float(np.nanquantile(a[:,j],.975)),replicates=1000,seed=20261130))
boot=pd.DataFrame(boot); boot.to_csv(OUT/'chirps_imerg_native_event_spatial_block_bootstrap.csv',index=False)
# Compare 0.05-degree full-Syria event overlap with the 0.1-degree full-support common grid.
old=pd.read_csv(SOURCE_OUT/'chirps_imerg_event_episode_summary.csv'); old=old[['threshold_mm','episode','n_cells','event_cell_jaccard','peak_month_match_among_shared','onset_month_match_among_shared']].rename(columns={'n_cells':'cells_0p05','event_cell_jaccard':'jaccard_0p05','peak_month_match_among_shared':'peak_match_0p05','onset_month_match_among_shared':'onset_match_0p05'})
new=summaries[['threshold_mm','episode','n_cells','event_cell_jaccard','peak_month_match_among_shared','onset_month_match_among_shared']].rename(columns={'n_cells':'cells_0p1','event_cell_jaccard':'jaccard_0p1','peak_month_match_among_shared':'peak_match_0p1','onset_month_match_among_shared':'onset_match_0p1'})
comparison=old.merge(new,on=['threshold_mm','episode']); comparison.to_csv(OUT/'chirps_imerg_native_event_scale_comparison.csv',index=False)
# Monthly Jaccard plot.
fig,axs=plt.subplots(2,2,figsize=(13,8),sharex=True,sharey=True)
for ax,t in zip(axs.flat,[50,100,150,200]):
 z=monthly[monthly.threshold_mm==t]; ax.plot(z.month,z.jaccard,marker='o',linewidth=1.8)
 ax.set_title(f'{t} mm/month'); ax.set_ylim(0,1); ax.grid(alpha=.25); ax.tick_params(axis='x',rotation=55); ax.set_ylabel('Spatial Jaccard')
fig.suptitle('Native 0.1-degree CHIRPS-IMERG event-footprint overlap\n1,788 full-support native cells; 15 selected months',fontsize=14)
fig.tight_layout(); fig.savefig(WEB/'chirps-imerg-native-event-concordance.png',dpi=220,bbox_inches='tight'); plt.close(fig)
lines=['# CHIRPS-IMERG event concordance at native IMERG support','',
'## Scope','',
'This analysis repeats the event-footprint and timing comparison after aggregating CHIRPS to the native approximately 0.1-degree IMERG grid. It uses 1,788 native cells with at least 99.9% CHIRPS source coverage per month, 26,820 cell-month records, and the same 15 selected months. Thresholds are 50, 100, 150 and 200 mm/month. Two consecutive seven-month windows are analysed separately; December 2012 is a single-month comparison only.', '',
'Event presence is at least one threshold-exceeding month; duration is the number of qualifying months; peak and onset timing are compared only where both products register an event. The scale comparison below contrasts this full-support native grid with the earlier 0.05-degree full-Syria panel; the spatial domain and grid support both differ, so changes cannot be attributed to resolution alone.', '',
'## Native-grid monthly spatial overlap','',
'| Threshold | Month | CHIRPS cells | IMERG cells | Shared | Jaccard |','|---:|---|---:|---:|---:|---:|']
for r in monthly.itertuples(): lines.append(f'| {r.threshold_mm} | {r.month} | {r.chirps_cells} | {r.imerg_cells} | {r.shared_cells} | {r.jaccard:.3f} |')
lines += ['', '## Episode timing metrics','',
'| Threshold | Episode | CHIRPS event cells | IMERG event cells | Shared | Event-cell Jaccard | Peak-month match | Onset match |','|---:|---|---:|---:|---:|---:|---:|---:|']
for r in summaries.itertuples(): lines.append(f'| {r.threshold_mm} | {r.episode} | {r.chirps_event_cells} | {r.imerg_event_cells} | {r.shared_event_cells} | {r.event_cell_jaccard:.3f} | {r.peak_month_match_among_shared:.3f} | {r.onset_month_match_among_shared:.3f} |')
lines += ['', '## Scale comparison with the 0.05-degree full-Syria panel','',
'| Threshold | Episode | 0.05-degree cells | 0.05 Jaccard | 0.1-degree cells | 0.1 Jaccard | Peak match 0.05 | Peak match 0.1 |','|---:|---|---:|---:|---:|---:|---:|---:|']
for r in comparison.itertuples(): lines.append(f'| {r.threshold_mm} | {r.episode} | {r.cells_0p05} | {r.jaccard_0p05:.3f} | {r.cells_0p1} | {r.jaccard_0p1:.3f} | {r.peak_match_0p05:.3f} | {r.peak_match_0p1:.3f} |')
lines += ['', '## Spatial block sensitivity','',
'Geographic blocks of 0.5 and 1.0 degrees were resampled for 1,000 replicates (seed 20261130). These intervals assess spatial sensitivity within this selected panel, not population-level uncertainty.','',
'| Threshold | Episode | Block width | Metric | Blocks | Estimate | 95% interval |','|---:|---|---:|---|---:|---:|---:|']
for r in boot.itertuples(): lines.append(f'| {r.threshold_mm} | {r.episode} | {r.block_width_deg:.1f} deg | {r.metric} | {r.blocks} | {r.estimate:.3f} | {r.ci95_low:.3f}-{r.ci95_high:.3f} |')
lines += ['', '## Interpretation and limitations','',
'These results test whether event-footprint and timing discrepancies remain when CHIRPS is aggregated to IMERG native support. The comparison is still conditional on the 15 selected months and the full-coverage interior-cell mask. The 0.05 versus 0.1 degree comparison changes both spatial resolution and geographic support, so it is a sensitivity analysis rather than a pure resolution experiment. Cells and months are spatially and temporally dependent; no naive inferential p-values are used.', '',
'IMERG Final V07B is a merged microwave-infrared-gauge product. Gauge-relative weighting is a product diagnostic, not independent validation. Neither product is ground truth. Results are descriptive concordance, not accuracy assessment, validation, calibration, or causal inference.', '',
'## Outputs','',
'- `outputs/reports/chirps_imerg_native_event_monthly_concordance.csv` - monthly event footprints.',
'- `outputs/reports/chirps_imerg_native_event_episode_cells.csv` - cell-level episode metrics.',
'- `outputs/reports/chirps_imerg_native_event_episode_summary.csv` - episode summaries.',
'- `outputs/reports/chirps_imerg_native_event_scale_comparison.csv` - 0.05 versus 0.1 degree sensitivity.',
'- `outputs/reports/chirps_imerg_native_event_spatial_block_bootstrap.csv` - spatial block intervals.',
'- `web/chirps-imerg-native-event-concordance.png` - monthly Jaccard figure.','']
(DOC/'CHIRPS_IMERG_NATIVE_EVENT_CONCORDANCE.md').write_text('\n'.join(lines),encoding='utf-8')
print('MONTHLY MEDIANS',monthly.groupby('threshold_mm').jaccard.median().round(3).to_dict())
print('EPISODES\n',summaries.round(3).to_string(index=False))
print('SCALE\n',comparison.round(3).to_string(index=False))
