#!/usr/bin/env python3
"""Assess daily-event metric trends conditional on seasonal precipitation totals."""
from pathlib import Path
import argparse
import numpy as np
import pandas as pd
from scipy.stats import linregress, pearsonr, theilslopes
ROOT=Path(__file__).resolve().parents[1]
DEFAULT_INPUT=ROOT/'outputs/reports/chirps_v3_rnl_daily_events/governorate_season_event_metrics.csv'
DEFAULT_NATIONAL=ROOT/'outputs/reports/chirps_v3_rnl_daily_events/national_season_event_metrics.csv'
DEFAULT_OUT=ROOT/'outputs/reports/chirps_v3_rnl_daily_events'
METRICS={
 'wet_day_frequency_pct_area_weighted_mean':('Wet-day frequency','percentage points/decade'),
 'event_count_area_weighted_mean':('Event count','events/cell/season/decade'),
 'mean_event_duration_days_area_weighted_mean':('Mean event duration','days/decade'),
 'longest_dry_spell_days_area_weighted_mean':('Longest dry spell','days/decade'),
 'top_event_share_season_pct_area_weighted_mean':('Top-event share','percentage points/decade'),
}
def fit_one(frame, metric, geography_type, geography):
 d=frame.sort_values('season').copy()
 x=d.season.str[:4].astype(int).to_numpy(float)+0.5
 p=pd.to_numeric(d.season_precip_mm_area_weighted_mean).to_numpy(float)
 y=pd.to_numeric(d[metric]).to_numpy(float)
 if len(y)!=24 or not np.isfinite(y).all() or not np.isfinite(p).all() or (p<0).any():
  raise ValueError(f'Invalid 24-season series for {geography} {metric}')
 z=np.log1p(p)
 xc=x-x.mean(); zc=z-z.mean()
 r=float(np.corrcoef(xc,zc)[0,1])
 vif=1/(1-r*r) if abs(r)<1 else float('inf')
 # OLS slope on time alone, and partial time coefficient with log seasonal total included.
 b0=float(np.linalg.lstsq(np.column_stack([np.ones(24),xc]),y,rcond=None)[0][1]*10)
 X=np.column_stack([np.ones(24),xc,zc])
 coef=np.linalg.lstsq(X,y,rcond=None)[0]
 pred=X@coef
 ssr=float(np.sum((y-pred)**2)); sst=float(np.sum((y-y.mean())**2))
 r2=1-ssr/sst if sst>0 else 1.0
 corr=pearsonr(xc,y).statistic
 sen=theilslopes(y,x)[0]*10
 p_slope=linregress(x,p).slope*10
 return {
  'geography_type':geography_type,'geography':geography,'metric':metric,'metric_label':METRICS[metric][0],
  'n_seasons':24,'seasonal_precip_median_mm':float(np.median(p)),
  'seasonal_precip_ols_slope_mm_per_decade':float(p_slope),
  'time_log_precip_correlation':r,'time_log_precip_vif':float(vif),
  'metric_ols_slope_unadjusted_per_decade':b0,
  'metric_theil_sen_unadjusted_per_decade':float(sen),
  'metric_ols_slope_adjusted_for_log_seasonal_precip_per_decade':float(coef[1]*10),
  'change_in_time_slope_after_precip_adjustment_pct':float((coef[1]/(b0/10)-1)*100) if abs(b0)>1e-12 else np.nan,
  'log_precip_partial_coefficient':float(coef[2]),'model_r_squared':r2,
  'early_8_median':float(np.median(y[:8])),'recent_8_median':float(np.median(y[16:])),
  'early_to_recent_median_difference':float(np.median(y[16:])-np.median(y[:8])),
  'ols_time_metric_correlation':float(corr),
 }
def run(input_path, national_path, output_dir):
 d=pd.read_csv(input_path)
 national=pd.read_csv(national_path)
 d=d[(d.configuration=='t1_consecutive')&(d.threshold_mm_day==1.0)].copy()
 d['season_start_year']=d.season.str[:4].astype(int)
 if len(d)!=336 or d.governorate.nunique()!=14 or d.season.nunique()!=24: raise ValueError('Expected 14 governorates x 24 primary-definition seasons')
 rows=[]
 for metric in METRICS:
  for gov,part in d.groupby('governorate'):
   rows.append(fit_one(part,metric,'governorate',gov))
  nat=national[(national.configuration=='t1_consecutive')&(national.threshold_mm_day==1.0)].copy()
  if len(nat)!=24: raise ValueError('Expected 24 national primary-definition seasons')
  rows.append(fit_one(nat,metric,'national','Syria'))
 out=pd.DataFrame(rows); output_dir.mkdir(parents=True,exist_ok=True)
 out.to_csv(output_dir/'seasonal_total_adjusted_event_trends.csv',index=False)
 trajectories=d[['season','governorate','adm1_pcode','cells','season_precip_mm_area_weighted_mean',*METRICS.keys()]].sort_values(['governorate','season'])
 trajectories.to_csv(output_dir/'seasonal_total_adjusted_event_trajectories.csv',index=False)
 print('OUTPUT rows',len(out),'trajectories',len(trajectories))
 for metric,(label,unit) in METRICS.items():
  g=out[(out.geography_type=='governorate')&(out.metric==metric)]
  before=(g.metric_ols_slope_unadjusted_per_decade>0).sum(); after=(g.metric_ols_slope_adjusted_for_log_seasonal_precip_per_decade>0).sum()
  sign_same=((np.sign(g.metric_ols_slope_unadjusted_per_decade)==np.sign(g.metric_ols_slope_adjusted_for_log_seasonal_precip_per_decade))).sum()
  print(f'{label}: positive slopes {before}/14 -> {after}/14 after adjustment; direction retained {sign_same}/14; median adjusted slope {g.metric_ols_slope_adjusted_for_log_seasonal_precip_per_decade.median():+.3f} {unit}')
 print('\nNATIONAL')
 print(out[out.geography_type=='national'][['metric_label','seasonal_precip_ols_slope_mm_per_decade','metric_ols_slope_unadjusted_per_decade','metric_ols_slope_adjusted_for_log_seasonal_precip_per_decade','time_log_precip_correlation','time_log_precip_vif']].to_string(index=False,float_format=lambda x:f'{x:.3f}'))
 return out
if __name__=='__main__':
 ap=argparse.ArgumentParser(description=__doc__); ap.add_argument('--input',type=Path,default=DEFAULT_INPUT); ap.add_argument('--national-input',type=Path,default=DEFAULT_NATIONAL); ap.add_argument('--output-dir',type=Path,default=DEFAULT_OUT); a=ap.parse_args(); run(a.input,a.national_input,a.output_dir)
