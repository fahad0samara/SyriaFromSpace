from pathlib import Path
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
IN=ROOT/'outputs/reports/chirps_v3_rnl_daily_events/governorate_spatial_event_trend_concentration.csv'
OUT=ROOT/'outputs/reports/chirps_v3_rnl_daily_events'
def run():
 d=pd.read_csv(IN); rows=[]; influence=[]
 for (cfg,reg,metric,label,unit),g in d.groupby(['configuration','macroregion','metric','metric_label','unit']):
  vals=g.set_index('governorate').adjusted_slope_per_decade; full=float(vals.median()); loo=[]
  for gov,v in vals.items():
   m=float(vals.drop(gov).median()); loo.append(m)
   influence.append({'configuration':cfg,'macroregion':reg,'metric':metric,'metric_label':label,'omitted_governorate':gov,'full_median_slope':full,'leave_one_governorate_out_median':m,'change_from_full':m-full})
  rows.append({'configuration':cfg,'macroregion':reg,'metric':metric,'metric_label':label,'unit':unit,'n_governorates':len(vals),'full_median_slope':full,'leave_one_out_min':min(loo),'leave_one_out_max':max(loo),'leave_one_out_range':max(loo)-min(loo),'sign_reversal':bool(min(loo)<=0<=max(loo)),'positive_governorates':int((vals>0).sum()),'negative_governorates':int((vals<0).sum()),'omission_count':len(loo)})
 s=pd.DataFrame(rows); i=pd.DataFrame(influence);s.to_csv(OUT/'macroregion_governorate_omission_sensitivity.csv',index=False);i.to_csv(OUT/'macroregion_governorate_omission_influence.csv',index=False)
 print('Primary definition summary:');print(s[s.configuration=='t1_consecutive'][['macroregion','metric_label','full_median_slope','leave_one_out_min','leave_one_out_max','sign_reversal']].to_string(index=False,float_format=lambda x:f'{x:.3f}'))
 print(f'rows {len(s)} influence rows {len(i)}')
if __name__=='__main__':run()
