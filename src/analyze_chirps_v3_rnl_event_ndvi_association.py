from pathlib import Path
import numpy as np,pandas as pd
from scipy.stats import spearmanr,pearsonr
from scipy.stats import rankdata
R=Path('outputs/reports');O=R/'chirps_v3_rnl_daily_events'; OUT=O
E=pd.read_csv(O/'governorate_season_event_metrics.csv');E=E[E.configuration.eq('t1_consecutive')].copy()
N=pd.read_csv(R/'modis_lst_climate_vegetation_merged.csv')
N['season']=N.winter_season.str.replace(r'^(\d{4})-(\d{2})$',lambda m:f"{m.group(1)}-20{m.group(2)}" if int(m.group(2))<50 else f"{m.group(1)}-19{m.group(2)}",regex=True)
keys=['season','adm1_name','adm1_pcode']
D=E.merge(N[keys+['ndvi_winter_mean','precipitation_monthly_mean_mm','valid_months','season_data_status']],left_on=['season','governorate','adm1_pcode'],right_on=keys,how='inner',validate='one_to_one')
assert len(D)==336 and D.ndvi_winter_mean.notna().all()
metrics={'event_count_area_weighted_mean':'Event count','longest_dry_spell_days_area_weighted_mean':'Longest dry spell','top_event_share_season_pct_area_weighted_mean':'Top-event share','wet_day_frequency_pct_area_weighted_mean':'Wet-day frequency','mean_event_duration_days_area_weighted_mean':'Mean event duration','season_precip_mm_area_weighted_mean':'Seasonal precipitation'}
# panel correlations: raw, governorate-demeaned, season-demeaned; also lag prior season to NDVI
rows=[]
for col,label in metrics.items():
 for scope,frame in [('pooled',D),('within_governorate',D.assign(x=D[col]-D.groupby('governorate')[col].transform('mean'),y=D.ndvi_winter_mean-D.groupby('governorate').ndvi_winter_mean.transform('mean'))),('within_season',D.assign(x=D[col]-D.groupby('season')[col].transform('mean'),y=D.ndvi_winter_mean-D.groupby('season').ndvi_winter_mean.transform('mean')))]:
  x=frame[col].to_numpy() if scope=='pooled' else frame.x.to_numpy(); y=frame.ndvi_winter_mean.to_numpy() if scope=='pooled' else frame.y.to_numpy()
  rows.append({'metric':col,'metric_label':label,'comparison':scope,'n':len(x),'pearson_r':pearsonr(x,y).statistic,'spearman_rho':spearmanr(x,y).statistic})
# Sensitivity restricted to the 322 governorate-seasons marked COMPLETE by the existing MODIS QA.
C=D[D.season_data_status.eq('COMPLETE')].copy()
for col,label in metrics.items():
 x=C[col]-C.groupby('governorate')[col].transform('mean'); y=C.ndvi_winter_mean-C.groupby('governorate').ndvi_winter_mean.transform('mean')
 rows.append({'metric':col,'metric_label':label,'comparison':'within_governorate_complete_MODIS_only','n':len(C),'pearson_r':pearsonr(x,y).statistic,'spearman_rho':spearmanr(x,y).statistic})
# seasonal first-difference associations; lag previous-season metrics
for col,label in metrics.items():
 q=D.sort_values(['governorate','season_start_year' if 'season_start_year' in D else 'season']).copy()
 q['metric_change']=q.groupby('governorate')[col].diff();q['ndvi_change']=q.groupby('governorate').ndvi_winter_mean.diff();z=q.dropna(subset=['metric_change','ndvi_change'])
 rows.append({'metric':col,'metric_label':label,'comparison':'within_governorate_first_difference','n':len(z),'pearson_r':pearsonr(z.metric_change,z.ndvi_change).statistic,'spearman_rho':spearmanr(z.metric_change,z.ndvi_change).statistic})
 # previous season metric vs current NDVI, same governorate
 q['previous_metric']=q.groupby('governorate')[col].shift(1);z=q.dropna(subset=['previous_metric','ndvi_winter_mean']).copy(); z['x']=z.previous_metric-z.groupby('governorate').previous_metric.transform('mean'); z['y']=z.ndvi_winter_mean-z.groupby('governorate').ndvi_winter_mean.transform('mean')
 rows.append({'metric':col,'metric_label':label,'comparison':'one_season_lag_within_governorate','n':len(z),'pearson_r':pearsonr(z.x,z.y).statistic,'spearman_rho':spearmanr(z.x,z.y).statistic})
# class-level NDVI association by landcover class; independent aggregation already existing, summarize seasonal
LC=pd.read_csv(R/'landcover_seasonal_ndvi_by_governorate.csv')
LC=LC.groupby(['season','adm1_name'],as_index=False).apply(lambda g:pd.Series({'landcover_weighted_ndvi':np.average(g.mean_ndvi,weights=g.valid_pixel_count) if g.valid_pixel_count.sum()>0 else np.nan,'landcover_classes':g.landcover_class.nunique()}),include_groups=False).reset_index(drop=True)
# Partial association of within-governorate seasonal changes, controlling for changes in seasonal precipitation.
q=D.sort_values(['governorate','season']).copy()
for v in [*list(metrics)[:5],'season_precip_mm_area_weighted_mean','ndvi_winter_mean']:
 q[v+'_diff']=q.groupby('governorate')[v].diff()
z=q.dropna(subset=[v+'_diff' for v in [*list(metrics)[:5],'season_precip_mm_area_weighted_mean','ndvi_winter_mean']]).copy()
for col,label in list(metrics.items())[:5]:
 x=rankdata(z[col+'_diff']); y=rankdata(z['ndvi_winter_mean_diff']); p=rankdata(z['season_precip_mm_area_weighted_mean_diff'])
 A=np.column_stack([np.ones(len(p)),p]); rx=x-A@np.linalg.lstsq(A,x,rcond=None)[0]; ry=y-A@np.linalg.lstsq(A,y,rcond=None)[0]
 rows.append({'metric':col,'metric_label':label,'comparison':'first_difference_partial_rank_control_precip_change','n':len(z),'pearson_r':pearsonr(rx,ry).statistic,'spearman_rho':pearsonr(rx,ry).statistic})
# Cluster bootstrap: resample governorates, retaining all seasons within each selected cluster.
rng=np.random.default_rng(20261130);boot=[]
for col,label in list(metrics.items())[:5]:
 blocks=[]
 for gov,g in D.groupby('governorate'):
  x=(g[col]-g[col].mean()).to_numpy(); y=(g.ndvi_winter_mean-g.ndvi_winter_mean.mean()).to_numpy(); blocks.append((x,y))
 vals=[]
 for b in range(1000):
  chosen=rng.integers(0,len(blocks),size=len(blocks)); x=np.concatenate([blocks[i][0] for i in chosen]); y=np.concatenate([blocks[i][1] for i in chosen]); vals.append(spearmanr(x,y).statistic)
 boot.append({'metric':col,'metric_label':label,'bootstrap_reps':1000,'seed':20261130,'rho_median':np.nanmedian(vals),'rho_ci_lower':np.nanquantile(vals,.025),'rho_ci_upper':np.nanquantile(vals,.975)})
D.to_csv(OUT/'governorate_rainfall_event_ndvi_panel.csv',index=False)
pd.DataFrame(rows).to_csv(OUT/'rainfall_event_ndvi_associations.csv',index=False)
pd.DataFrame(boot).to_csv(OUT/'rainfall_event_ndvi_governorate_bootstrap.csv',index=False)
LC.to_csv(OUT/'landcover_weighted_ndvi_seasonal_governorate.csv',index=False)
print('Panel',D.shape,'gov',D.governorate.nunique(),'seasons',D.season.nunique(),'NDVI status',D.season_data_status.value_counts().to_dict())
print(pd.DataFrame(rows).query("comparison=='within_governorate'").to_string(index=False))
print(pd.DataFrame(boot).to_string(index=False))
