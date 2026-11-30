from pathlib import Path
import pandas as pd
from scipy.stats import spearmanr, theilslopes
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'outputs/reports/chirps_v3_rnl_daily_events'; IN=OUT/'governorate_temporal_event_trajectories.csv'
MACRO={'North/northeast':['Aleppo','Al-Hasakeh','Ar-Raqqa','Deir-ez-Zor'],'West/coastal/upland':['Lattakia','Tartous','Idleb','Hama','Homs'],'South/Damascus':['As-Sweida',"Dar'a",'Quneitra','Damascus','Rural Damascus']}
def analyze():
 d=pd.read_csv(IN); d['macroregion']=d.governorate.map({g:r for r,gs in MACRO.items() for g in gs});
 d=d.rename(columns={'top_event_share_season_pct_area_weighted_mean':'top_share','event_count_area_weighted_mean':'events'})
 rows=[];series=[]
 for region,g in d.groupby('macroregion'):
  season=g.groupby('season_start_year')[['top_share','events']].median()
  for y,v in season.iterrows():
   for metric,value in v.items():series.append({'macroregion':region,'year':y,'metric':metric,'median_governorate_value':value})
  for metric in ['top_share','events']:
   s=season[metric]; slope=theilslopes(s.values,s.index.values).slope*10
   rows.append({'macroregion':region,'metric':metric,'sen_slope_per_decade':slope,'early_8_seasons_median':s.iloc[:8].median(),'middle_8_seasons_median':s.iloc[8:16].median(),'recent_8_seasons_median':s.iloc[16:].median(),'rho_seasonal_macro_medians':spearmanr(season.top_share,season.events).statistic,'n_seasons':len(s)})
 summary=pd.DataFrame(rows);trajectory=pd.DataFrame(series);summary.to_csv(OUT/'macroregion_event_concentration_trajectories_summary.csv',index=False);trajectory.to_csv(OUT/'macroregion_event_concentration_trajectories.csv',index=False);return summary,trajectory
if __name__=='__main__':
 s,t=analyze();print(s.to_string(index=False,float_format=lambda x:f'{x:.3f}'))
