from pathlib import Path
import pandas as pd
from scipy.stats import spearmanr
ROOT=Path(__file__).resolve().parents[1]; DATA=ROOT/"outputs/reports/chirps_v3_rnl_daily_events/governorate_temporal_event_trends.csv"; OUT=ROOT/"outputs/reports/chirps_v3_rnl_daily_events"
METRICS={"event_count_area_weighted_mean":"event_count","longest_dry_spell_days_area_weighted_mean":"longest_dry_spell","top_event_share_season_pct_area_weighted_mean":"top_event_share","wet_day_frequency_pct_area_weighted_mean":"wet_day_frequency","mean_event_duration_days_area_weighted_mean":"mean_event_duration"}
def analyze(df):
 d=df[df.geography_type=="governorate"].copy();d=d[d.metric.isin(METRICS)].pivot(index="geography",columns="metric",values="theil_sen_slope_per_decade");d=d[list(METRICS)];d=d.rename(columns=METRICS);
 if len(d)!=14 or d.isna().any().any():raise ValueError("Require complete 14-governorate panel")
 rows=[]
 for i,a in enumerate(d.columns):
  for b in list(d.columns)[i+1:]:
   r,p=spearmanr(d[a],d[b]);rows.append({"metric_a":a,"metric_b":b,"spearman_rho":r,"p_unadjusted":p,"n_governorates":14})
 return d,pd.DataFrame(rows)
if __name__=="__main__":
 d,c=analyze(pd.read_csv(DATA));d.to_csv(OUT/"governorate_trend_slope_matrix.csv");c.to_csv(OUT/"governorate_trend_slope_correlations.csv",index=False);print(c.to_string(index=False))
