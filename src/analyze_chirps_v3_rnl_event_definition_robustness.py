#!/usr/bin/env python3
"""Robustness of seasonal-total-adjusted daily-event trends to event definitions."""
from pathlib import Path
import argparse
import numpy as np
import pandas as pd
from analyze_chirps_v3_rnl_precip_adjusted_event_trends import METRICS, fit_one, DEFAULT_INPUT, DEFAULT_NATIONAL, DEFAULT_OUT
CONFIGS={
 't0p1_consecutive':(0.1,'>=0.1 mm/day, consecutive'),
 't1_consecutive':(1.0,'>=1 mm/day, consecutive (primary)'),
 't5_consecutive':(5.0,'>=5 mm/day, consecutive'),
 't1_bridge1day':(1.0,'>=1 mm/day, one-day gap bridge'),
}
def run(input_path=DEFAULT_INPUT,national_path=DEFAULT_NATIONAL,output_dir=DEFAULT_OUT):
 gov=pd.read_csv(input_path); nat=pd.read_csv(national_path)
 expected_gov=24*14*len(CONFIGS); expected_nat=24*len(CONFIGS)
 gov=gov[gov.configuration.isin(CONFIGS)].copy(); nat=nat[nat.configuration.isin(CONFIGS)].copy()
 if len(gov)!=expected_gov or len(nat)!=expected_nat: raise ValueError(f'Expected {expected_gov} governorate and {expected_nat} national rows')
 if gov.groupby(['configuration','governorate']).size().ne(24).any() or nat.groupby('configuration').size().ne(24).any(): raise ValueError('Incomplete 24-season panel')
 # Seasonal precipitation is shared by definitions; verify before fitting.
 pivot=gov.pivot_table(index=['season','governorate'],columns='configuration',values='season_precip_mm_area_weighted_mean')
 if not np.allclose(pivot.to_numpy(),pivot.iloc[:,[0]].to_numpy(),rtol=0,atol=1e-8): raise ValueError('Seasonal totals differ between event definitions')
 rows=[]
 for config in CONFIGS:
  for metric in METRICS:
   for name,part in gov[gov.configuration==config].groupby('governorate'):
    row=fit_one(part,metric,'governorate',name); row.update(configuration=config,definition_label=CONFIGS[config][1],threshold_mm_day=CONFIGS[config][0]); rows.append(row)
   row=fit_one(nat[nat.configuration==config],metric,'national','Syria'); row.update(configuration=config,definition_label=CONFIGS[config][1],threshold_mm_day=CONFIGS[config][0]); rows.append(row)
 result=pd.DataFrame(rows)
 output_dir.mkdir(parents=True,exist_ok=True)
 result.to_csv(output_dir/'seasonal_total_adjusted_event_definition_robustness.csv',index=False)
 trajectories=gov[['season','configuration','threshold_mm_day','governorate','adm1_pcode','cells','season_precip_mm_area_weighted_mean',*METRICS.keys()]].sort_values(['configuration','governorate','season'])
 trajectories.to_csv(output_dir/'seasonal_total_adjusted_event_definition_trajectories.csv',index=False)
 summary=[]
 for (config,metric),g in result[result.geography_type=='governorate'].groupby(['configuration','metric']):
  raw=g.metric_ols_slope_unadjusted_per_decade; adj=g.metric_ols_slope_adjusted_for_log_seasonal_precip_per_decade
  summary.append({'configuration':config,'definition_label':CONFIGS[config][1],'metric':metric,'metric_label':g.metric_label.iloc[0], 'n_governorates':len(g),'raw_positive':int((raw>0).sum()),'raw_negative':int((raw<0).sum()),'adjusted_positive':int((adj>0).sum()),'adjusted_negative':int((adj<0).sum()),'direction_retained':int((np.sign(raw)==np.sign(adj)).sum()),'median_raw_slope':float(raw.median()),'median_adjusted_slope':float(adj.median()),'national_raw_slope':float(result[(result.configuration==config)&(result.metric==metric)&(result.geography_type=='national')].metric_ols_slope_unadjusted_per_decade.iloc[0]),'national_adjusted_slope':float(result[(result.configuration==config)&(result.metric==metric)&(result.geography_type=='national')].metric_ols_slope_adjusted_for_log_seasonal_precip_per_decade.iloc[0])})
 summary=pd.DataFrame(summary); summary.to_csv(output_dir/'seasonal_total_adjusted_event_definition_summary.csv',index=False)
 print('ROBUSTNESS rows',len(result),'governorate',sum(result.geography_type=='governorate'),'national',sum(result.geography_type=='national'))
 for metric,(label,unit) in METRICS.items():
  print('\n'+label)
  for config in CONFIGS:
   s=summary[(summary.metric==metric)&(summary.configuration==config)].iloc[0]
   print(f" {config}: adjusted positive {s.adjusted_positive}/14; same direction {s.direction_retained}/14; median adjusted {s.median_adjusted_slope:+.3f}; national {s.national_adjusted_slope:+.3f}")
 print('\nPRECIPITATION TOTALS: identical across configurations; all definitions share same seasonal-total covariate.')
 return result,summary
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__); p.add_argument('--input',type=Path,default=DEFAULT_INPUT); p.add_argument('--national-input',type=Path,default=DEFAULT_NATIONAL); p.add_argument('--output-dir',type=Path,default=DEFAULT_OUT); a=p.parse_args(); run(a.input,a.national_input,a.output_dir)
