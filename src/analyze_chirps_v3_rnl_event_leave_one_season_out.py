#!/usr/bin/env python3
"""Leave-one-season-out influence audit for rainfall-event trend slopes."""
from pathlib import Path
import argparse
import numpy as np
import pandas as pd
from analyze_chirps_v3_rnl_precip_adjusted_event_trends import METRICS, DEFAULT_OUT
from analyze_chirps_v3_rnl_event_definition_robustness import CONFIGS
ROOT=Path(__file__).resolve().parents[1]
GOV_INPUT=DEFAULT_OUT/'seasonal_total_adjusted_event_definition_trajectories.csv'
NAT_INPUT=DEFAULT_OUT/'national_season_event_metrics.csv'

def slope(frame,metric):
 d=frame.sort_values('season')
 if len(d)<3: raise ValueError('At least three seasons required')
 x=d.season.str[:4].astype(int).to_numpy(float)+0.5
 p=pd.to_numeric(d.season_precip_mm_area_weighted_mean).to_numpy(float)
 y=pd.to_numeric(d[metric]).to_numpy(float)
 if not (np.isfinite(x).all() and np.isfinite(p).all() and np.isfinite(y).all()) or (p<0).any(): raise ValueError('Non-finite or invalid model data')
 xc=x-x.mean(); z=np.log1p(p); zc=z-z.mean()
 coef=np.linalg.lstsq(np.column_stack([np.ones(len(d)),xc,zc]),y,rcond=None)[0]
 return float(coef[1]*10)

def run(gov_path=GOV_INPUT,nat_path=NAT_INPUT,out_dir=DEFAULT_OUT):
 gov=pd.read_csv(gov_path); nat=pd.read_csv(nat_path)
 gov=gov[gov.configuration.isin(CONFIGS)].copy(); nat=nat[nat.configuration.isin(CONFIGS)].copy()
 if len(gov)!=24*14*4 or len(nat)!=24*4: raise ValueError('Expected complete 24-season x 14-governorate x 4-definition panel plus national panel')
 rows=[]; summaries=[]
 for config in CONFIGS:
  for metric in METRICS:
   groups=[('governorate',name,g) for name,g in gov[gov.configuration==config].groupby('governorate')]
   groups.append(('national','Syria',nat[nat.configuration==config]))
   for geography_type,geography,part in groups:
    part=part.sort_values('season').reset_index(drop=True)
    if len(part)!=24 or part.season.nunique()!=24: raise ValueError(f'Incomplete season series: {config}/{geography}/{metric}')
    full=slope(part,metric); loo=[]
    for i,rec in part.iterrows():
     reduced=part.drop(index=i); estimate=slope(reduced,metric)
     loo.append((rec.season,estimate))
     rows.append({'configuration':config,'threshold_mm_day':CONFIGS[config][0],'metric':metric,'metric_label':METRICS[metric][0],'geography_type':geography_type,'geography':geography,'omitted_season':rec.season,'n_seasons':23,'adjusted_ols_slope_per_decade':estimate,'full_24_season_slope_per_decade':full,'slope_change_from_full':estimate-full})
    vals=np.array([v for _,v in loo]); deltas=vals-full
    max_i=int(np.argmax(np.abs(deltas)))
    summaries.append({'configuration':config,'threshold_mm_day':CONFIGS[config][0],'metric':metric,'metric_label':METRICS[metric][0],'geography_type':geography_type,'geography':geography,'full_slope_per_decade':full,'loo_min_slope_per_decade':float(vals.min()),'loo_max_slope_per_decade':float(vals.max()),'loo_median_slope_per_decade':float(np.median(vals)),'loo_same_sign_count':int((np.sign(vals)==np.sign(full)).sum()),'loo_opposite_sign_count':int((np.sign(vals)!=np.sign(full)).sum()),'max_abs_slope_change':float(np.max(np.abs(deltas))),'most_influential_omitted_season':loo[max_i][0],'slope_after_most_influential_omission':float(vals[max_i]),'full_sign_stable_all_24':bool(np.all(np.sign(vals)==np.sign(full)))})
 loo_df=pd.DataFrame(rows); summary=pd.DataFrame(summaries);out_dir.mkdir(parents=True,exist_ok=True)
 loo_df.to_csv(out_dir/'seasonal_total_adjusted_event_leave_one_season_out.csv',index=False)
 summary.to_csv(out_dir/'seasonal_total_adjusted_event_leave_one_season_out_summary.csv',index=False)
 print('LOO estimates',len(loo_df),'summaries',len(summary),'governorate',sum(summary.geography_type=='governorate'),'national',sum(summary.geography_type=='national'))
 for metric,(label,unit) in METRICS.items():
  print('\n'+label)
  for config in CONFIGS:
   g=summary[(summary.metric==metric)&(summary.configuration==config)&(summary.geography_type=='governorate')]
   n=summary[(summary.metric==metric)&(summary.configuration==config)&(summary.geography_type=='national')].iloc[0]
   stable=int(g.full_sign_stable_all_24.sum()); flipped=int((g.loo_opposite_sign_count>0).sum())
   print(f" {config}: governorates sign-stable {stable}/14; sign-flipped by omission {flipped}/14; national range [{n.loo_min_slope_per_decade:+.3f},{n.loo_max_slope_per_decade:+.3f}] vs full {n.full_slope_per_decade:+.3f}; worst omission {n.most_influential_omitted_season}")
 print('\nMOST SENSITIVE GOVERNORATE SERIES')
 z=summary[summary.geography_type=='governorate'].sort_values('max_abs_slope_change',ascending=False).head(15)
 print(z[['configuration','metric_label','geography','full_slope_per_decade','loo_min_slope_per_decade','loo_max_slope_per_decade','loo_opposite_sign_count','most_influential_omitted_season']].to_string(index=False,float_format=lambda x:f'{x:.3f}'))
 return loo_df,summary
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--governorate-input',type=Path,default=GOV_INPUT);p.add_argument('--national-input',type=Path,default=NAT_INPUT);p.add_argument('--output-dir',type=Path,default=DEFAULT_OUT);a=p.parse_args();run(a.governorate_input,a.national_input,a.output_dir)
