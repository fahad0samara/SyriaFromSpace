"""Join governorate MODIS LST with CHIRPS daily-event and NDVI winter panels."""
from pathlib import Path
import numpy as np,pandas as pd
from scipy.stats import rankdata
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'outputs/reports';EV=OUT/'chirps_v3_rnl_daily_events/governorate_rainfall_event_ndvi_panel.csv';LST=OUT/'modis_lst_governorate_winter_summary.csv';NDVI=OUT/'monthly_governorate_winter_seasons.csv'
SEED=20261201;REPS=1000
EVENTS={'wet_day_frequency_pct_area_weighted_mean':'Wet-day frequency (%)','longest_dry_spell_days_area_weighted_mean':'Longest dry spell (days)','event_count_area_weighted_mean':'Event count','mean_event_duration_days_area_weighted_mean':'Mean event duration (days)'}
THERMAL={'day_lst_strict_mean_c':'Daytime LST (°C)','night_lst_strict_mean_c':'Nighttime LST (°C)','day_night_strict_difference_c':'Day–night LST difference (°C)'}
def rank(v):return rankdata(np.asarray(v,float),method='average')
def corr(a,b):
 a=np.asarray(a,float);b=np.asarray(b,float)
 if len(a)<8 or np.std(a)==0 or np.std(b)==0:return np.nan
 return float(np.corrcoef(a,b)[0,1])
def twoway(x,gov,season):
 z=pd.Series(np.asarray(x));g=pd.Series(np.asarray(gov));s=pd.Series(np.asarray(season))
 return z-z.groupby(g).transform('mean')-z.groupby(s).transform('mean')+z.mean()
def residualize(y,x):
 A=np.column_stack([np.ones(len(x)),x]);return y-A@np.linalg.lstsq(A,y,rcond=None)[0]
def stat_pair(d,x,y,precip_adjust=False):
 rx=twoway(rank(d[x]),d.adm1_name,d.winter_season).to_numpy();ry=twoway(rank(d[y]),d.adm1_name,d.winter_season).to_numpy()
 if precip_adjust:
  rp=twoway(rank(d.season_precip_mm_area_weighted_mean),d.adm1_name,d.winter_season).to_numpy();rx=residualize(rx,rp);ry=residualize(ry,rp)
 return corr(rx,ry)
def main():
 e=pd.read_csv(EV);e=e[(e.configuration=='t1_consecutive')&(e.threshold_mm_day==1.0)].copy();e['winter_season']=e.season.str.replace(r'^(\d{4})-(\d{4})$',lambda m:f"{m.group(1)}-{m.group(2)[-2:]}",regex=True)
 l=pd.read_csv(LST);n=pd.read_csv(NDVI)
 n['winter_season']=n['winter_season'].astype(str).apply(lambda y: f'{int(y)}-{str(int(y)+1)[-2:]}' if y.isdigit() else y)
 d=e.merge(l,on=['winter_season','adm1_name','adm1_pcode'],how='inner',validate='one_to_one',suffixes=('','_lst'))
 # The event panel and LST summary share a governorate-season NDVI source; use that one common NDVI series.
 d=d.drop(columns=['ndvi_winter_mean','precipitation_monthly_mean_mm','valid_months'],errors='ignore').merge(n[['winter_season','adm1_name','ndvi_winter_mean','valid_months']],on=['winter_season','adm1_name'],how='left',validate='many_to_one')
 if len(d)!=336 or d.adm1_name.nunique()!=14 or d.winter_season.nunique()!=24:raise ValueError(f'Unexpected join shape {d.shape}')
 d['season_precip_mm_area_weighted_mean']=pd.to_numeric(d.season_precip_mm_area_weighted_mean,errors='coerce')
 d.to_csv(OUT/'modis_lst_chirps_event_ndvi_joined.csv',index=False,float_format='%.8f')
 # Primary balanced panel excludes the single winter with incomplete MODIS composite coverage for all governorates.
 p=d[d.season_data_status.eq('COMPLETE')].copy();p=p[np.isfinite(p.season_precip_mm_area_weighted_mean)]
 if len(p)!=322 or p.winter_season.nunique()!=23:raise ValueError('Complete-case panel must contain 23 seasons x 14 governorates')
 pairs=[]
 xvars=list(THERMAL)+list(EVENTS)
 for x in xvars:
  for y in list(THERMAL)+['ndvi_winter_mean']:
   if x==y or x not in p or y not in p:continue
   z=p[[x,y,'adm1_name','winter_season','season_precip_mm_area_weighted_mean']].dropna()
   if len(z)<200:continue
   pairs.append({'predictor':x,'predictor_label':THERMAL.get(x,EVENTS.get(x,x)),'outcome':y,'outcome_label':THERMAL.get(y,'Winter mean NDVI' if y=='ndvi_winter_mean' else y),'n_governorate_seasons':len(z),'governorates':z.adm1_name.nunique(),'seasons':z.winter_season.nunique(),'within_governorate_and_season_rank_correlation':stat_pair(z,x,y,False),'within_governorate_and_season_precipitation_adjusted_rank_correlation':stat_pair(z,x,y,True),'estimand':'two-way fixed-effect residual correlation of ranked variables; descriptive'})
 res=pd.DataFrame(pairs);res.to_csv(OUT/'modis_lst_chirps_event_ndvi_associations.csv',index=False,float_format='%.8f')
 # Fast cluster bootstrap: balanced 14 x 23 matrices, two-way demeaning by governorate and season.
 focus=[]
 for x in list(THERMAL)+list(EVENTS):
  y='ndvi_winter_mean' if x in THERMAL else 'day_lst_strict_mean_c'
  z=p[[x,y,'adm1_name','winter_season','season_precip_mm_area_weighted_mean']].dropna()
  govs=sorted(z.adm1_name.unique());seasons=sorted(z.winter_season.unique())
  if len(z)!=len(govs)*len(seasons) or len(govs)!=14 or len(seasons)!=23: continue
  def matrices(frame,col):return frame.pivot(index='adm1_name',columns='winter_season',values=col).loc[govs,seasons].to_numpy(float)
  X=matrices(z,x);Y=matrices(z,y);P=matrices(z,'season_precip_mm_area_weighted_mean')
  def twfe(a):return a-a.mean(axis=1,keepdims=True)-a.mean(axis=0,keepdims=True)+a.mean()
  def matrix_stat(ix,adjust):
   a=X[ix,:].ravel();b=Y[ix,:].ravel();pr=P[ix,:].ravel()
   a=twfe(rank(a).reshape(len(ix),len(seasons))).ravel();b=twfe(rank(b).reshape(len(ix),len(seasons))).ravel()
   if adjust:
    c=twfe(rank(pr).reshape(len(ix),len(seasons))).ravel();A=np.column_stack([np.ones(len(c)),c]);a=a-A@np.linalg.lstsq(A,a,rcond=None)[0];b=b-A@np.linalg.lstsq(A,b,rcond=None)[0]
   return corr(a,b)
  point=matrix_stat(np.arange(14),False);adj=matrix_stat(np.arange(14),True);rng=np.random.default_rng(SEED+len(focus));b0=[];b1=[]
  for _ in range(REPS):
   ix=rng.integers(0,14,size=14);a=matrix_stat(ix,False);b=matrix_stat(ix,True)
   if np.isfinite(a):b0.append(a)
   if np.isfinite(b):b1.append(b)
  lo,hi=np.quantile(b0,[.025,.975]);la,ha=np.quantile(b1,[.025,.975])
  focus.append({'predictor':x,'predictor_label':THERMAL.get(x,EVENTS.get(x,x)),'outcome':y,'outcome_label':THERMAL.get(y,'Winter mean NDVI'),'n_governorate_seasons':len(z),'point_rank_correlation':point,'cluster_bootstrap_ci_low':lo,'cluster_bootstrap_ci_high':hi,'precip_adjusted_rank_correlation':adj,'precip_adjusted_cluster_ci_low':la,'precip_adjusted_cluster_ci_high':ha,'clusters':len(govs),'bootstrap_replicates':REPS,'seed':SEED,'resampling_unit':'governorate clusters'})
 boot=pd.DataFrame(focus);boot.to_csv(OUT/'modis_lst_chirps_event_ndvi_governorate_bootstrap.csv',index=False,float_format='%.8f')
 # QA and missing-composite sensitivity: strict vs detailed-review QA; 23 complete vs all 24 winters.
 sens=[]
 for label,subset,daycol,nightcol,daynightcol in [
  ('Strict QA ? 23 complete winters',p,'day_lst_strict_mean_c','night_lst_strict_mean_c','day_night_strict_difference_c'),
  ('Strict QA ? all 24 winters',d,'day_lst_strict_mean_c','night_lst_strict_mean_c','day_night_strict_difference_c'),
  ('Detailed-review QA ? 23 complete winters',p,'day_lst_review_mean_c','night_lst_review_mean_c','day_night_review_difference_c')]:
  for x in [daycol,nightcol,daynightcol]:
   z=subset[[x,'ndvi_winter_mean','adm1_name','winter_season','season_precip_mm_area_weighted_mean']].dropna()
   a=twoway(rank(z[x]),z.adm1_name,z.winter_season).to_numpy();b=twoway(rank(z.ndvi_winter_mean),z.adm1_name,z.winter_season).to_numpy();raw=corr(a,b)
   pr=twoway(rank(z.season_precip_mm_area_weighted_mean),z.adm1_name,z.winter_season).to_numpy();a=residualize(a,pr);b=residualize(b,pr)
   sens.append({'sensitivity_case':label,'lst_metric':x,'n_governorate_seasons':len(z),'seasons':z.winter_season.nunique(),'ndvi_within_governorate_season_rho':raw,'ndvi_precipitation_adjusted_rho':corr(a,b)})
 pd.DataFrame(sens).to_csv(OUT/'modis_lst_chirps_event_ndvi_sensitivity.csv',index=False,float_format='%.8f')
 # Quality-control and sample audit
 audit={'joined_rows':len(d),'governorates':int(d.adm1_name.nunique()),'seasons':int(d.winter_season.nunique()),'complete_modis_rows':len(p),'complete_seasons':int(p.winter_season.nunique()),'incomplete_rows':int((d.season_data_status!='COMPLETE').sum()),'incomplete_seasons':sorted(d.loc[d.season_data_status!='COMPLETE','winter_season'].unique().tolist()),'day_lst_valid_dates_min_complete':int(p.day_strict_valid_dates.min()),'night_lst_valid_dates_min_complete':int(p.night_strict_valid_dates.min()),'ndvi_valid_months_min':int(p.valid_months.min()),'event_definition':'t1_consecutive, threshold 1 mm/day','lst_product':'MOD11A2.061 8-day 1 km; strict QA only in primary analysis','limitations':['LST is land-surface skin temperature, not 2-m air temperature','one missing MODIS composite date makes one winter incomplete for all governorates','governorate aggregation masks within-governorate spatial heterogeneity','24 winters and temporal dependence limit inference','CHIRPS v3 RNL daily timing is disaggregated from pentadal totals using ERA5 daily precipitation','no causal inference']}
 import json;(OUT/'modis_lst_chirps_event_ndvi_manifest.json').write_text(json.dumps(audit,indent=2),encoding='utf-8')
 print('AUDIT',audit,flush=True);print('\nASSOCIATIONS\n',res.to_string(index=False,float_format=lambda x:f'{x:+.3f}'),flush=True);print('\nBOOTSTRAP\n',boot.to_string(index=False,float_format=lambda x:f'{x:+.3f}'),flush=True)
if __name__=='__main__':main()
