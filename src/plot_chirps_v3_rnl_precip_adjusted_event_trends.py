#!/usr/bin/env python3
"""Plot raw and seasonal-total-adjusted temporal slopes by governorate."""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1]
IN=ROOT/'outputs/reports/chirps_v3_rnl_daily_events/seasonal_total_adjusted_event_trends.csv'
OUT=ROOT/'web/chirps-v3-rnl-precip-adjusted-event-trends.png'
METRICS=[
 ('wet_day_frequency_pct_area_weighted_mean','Wet-day frequency','percentage points/decade'),
 ('event_count_area_weighted_mean','Event count','events/cell/season/decade'),
 ('longest_dry_spell_days_area_weighted_mean','Longest dry spell','days/decade'),
 ('top_event_share_season_pct_area_weighted_mean','Top-event share','percentage points/decade'),
]
def main():
 d=pd.read_csv(IN); d=d[d.geography_type=='governorate']
 order=d[d.metric==METRICS[0][0]].sort_values('metric_ols_slope_unadjusted_per_decade').geography.tolist()
 fig,axs=plt.subplots(2,2,figsize=(15,12))
 for ax,(metric,label,unit) in zip(axs.flat,METRICS):
  p=d[d.metric==metric].set_index('geography').loc[order]
  y=range(len(order)); raw=p.metric_ols_slope_unadjusted_per_decade; adj=p.metric_ols_slope_adjusted_for_log_seasonal_precip_per_decade
  ax.scatter(raw,y,label='Unadjusted OLS time slope',marker='o')
  ax.scatter(adj,y,label='Adjusted for log seasonal total',marker='D')
  for i,(a,b) in enumerate(zip(raw,adj)): ax.plot([a,b],[i,i],linewidth=.8,alpha=.55)
  ax.axvline(0,linewidth=1); ax.set_yticks(list(y)); ax.set_yticklabels(order); ax.invert_yaxis(); ax.grid(axis='x',alpha=.25)
  ax.set_title(f'{label} ({unit})',loc='left',fontsize=11); ax.set_xlabel('OLS trend slope per decade')
 axs[0,0].legend(fontsize=8,loc='best')
 fig.suptitle('How seasonal precipitation totals change governorate event-metric trends',fontsize=15)
 fig.text(.5,.01,'24 wet seasons (2001–02 to 2024–25). Adjusted model: metric ~ season midpoint + log(1 + seasonal precipitation). Descriptive OLS coefficients; no inferential claims.',ha='center',fontsize=8)
 fig.tight_layout(rect=[0,0.035,1,.96]); fig.savefig(OUT,dpi=220,bbox_inches='tight'); plt.close(fig); print('WROTE',OUT)
if __name__=='__main__': main()
