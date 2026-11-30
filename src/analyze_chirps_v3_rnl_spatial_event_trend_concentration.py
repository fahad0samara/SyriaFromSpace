"""Map governorate concentration of adjusted daily rainfall-event trends."""
from pathlib import Path
import pandas as pd, numpy as np
ROOT=Path(__file__).resolve().parents[1]; IN=ROOT/'outputs/reports/chirps_v3_rnl_daily_events/seasonal_total_adjusted_event_definition_trajectories.csv'; OUT=ROOT/'outputs/reports/chirps_v3_rnl_daily_events'
REGIONS={'West/coastal/upland':['Lattakia','Tartous','Idleb','Hama','Homs'],'North/northeast':['Aleppo','Al-Hasakeh','Ar-Raqqa','Deir-ez-Zor'],'South/Damascus':['As-Sweida',"Dar'a",'Quneitra','Damascus','Rural Damascus']}
METRICS={'wet_day_frequency_pct_area_weighted_mean':('Wet-day frequency','percentage points'),'event_count_area_weighted_mean':('Event count','events/cell/season'),'mean_event_duration_days_area_weighted_mean':('Mean event duration','days'),'longest_dry_spell_days_area_weighted_mean':('Longest dry spell','days'),'top_event_share_season_pct_area_weighted_mean':('Top-event share','percentage points')}
CONFIGS=['t0p1_consecutive','t1_consecutive','t5_consecutive','t1_bridge1day']
def fit(g,m):
 g=g.sort_values('season');x=g.season.str[:4].astype(float).to_numpy()+.5;z=np.log1p(g.season_precip_mm_area_weighted_mean.to_numpy(float));y=g[m].to_numpy(float);xc=x-x.mean();zc=z-z.mean();b=np.linalg.lstsq(np.c_[np.ones(len(g)),xc,zc],y,rcond=None)[0];return float(b[1]*10)
def run():
 d=pd.read_csv(IN); rows=[]
 for cfg in CONFIGS:
  for gov,g in d[d.configuration==cfg].groupby('governorate'):
   for metric,(label,unit) in METRICS.items():
    if len(g)!=24:raise ValueError(f'Incomplete {cfg}/{gov}')
    region=next(r for r,gs in REGIONS.items() if gov in gs)
    rows.append({'configuration':cfg,'governorate':gov,'macroregion':region,'metric':metric,'metric_label':label,'unit':unit,'adjusted_slope_per_decade':fit(g,metric),'n_seasons':len(g),'grid_cells':int(g.cells.iloc[0])})
 gov=pd.DataFrame(rows);gov.to_csv(OUT/'governorate_spatial_event_trend_concentration.csv',index=False)
 reg=gov.groupby(['configuration','macroregion','metric','metric_label','unit']).agg(governorates=('governorate','count'),median_slope_per_decade=('adjusted_slope_per_decade','median'),mean_slope_per_decade=('adjusted_slope_per_decade','mean'),positive_governorates=('adjusted_slope_per_decade',lambda x:int((x>0).sum())),negative_governorates=('adjusted_slope_per_decade',lambda x:int((x<0).sum())),minimum_slope=('adjusted_slope_per_decade','min'),maximum_slope=('adjusted_slope_per_decade','max')).reset_index();reg.to_csv(OUT/'macroregion_spatial_event_trend_concentration.csv',index=False)
 print('GOVERNORATE SLOPES t1_consecutive')
 print(gov[gov.configuration=='t1_consecutive'].pivot(index='governorate',columns='metric_label',values='adjusted_slope_per_decade').round(3).to_string())
 print('\nREGION MEDIAN SLOPES t1_consecutive')
 print(reg[reg.configuration=='t1_consecutive'][['macroregion','metric_label','median_slope_per_decade','positive_governorates','governorates','minimum_slope','maximum_slope']].to_string(index=False,float_format=lambda x:f'{x:.3f}'))
 return gov,reg
if __name__=='__main__':run()
