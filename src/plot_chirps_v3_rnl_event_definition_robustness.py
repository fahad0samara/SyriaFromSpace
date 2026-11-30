#!/usr/bin/env python3
"""Plot robustness of adjusted event trends across four event definitions."""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1]
IN=ROOT/'outputs/reports/chirps_v3_rnl_daily_events/seasonal_total_adjusted_event_definition_robustness.csv'
OUT=ROOT/'web/chirps-v3-rnl-event-definition-robustness.png'
METRICS=[('wet_day_frequency_pct_area_weighted_mean','Wet-day frequency','pp/decade'),('event_count_area_weighted_mean','Event count','events/cell/season/decade'),('mean_event_duration_days_area_weighted_mean','Mean event duration','days/decade'),('longest_dry_spell_days_area_weighted_mean','Longest dry spell','days/decade'),('top_event_share_season_pct_area_weighted_mean','Top-event share','pp/decade')]
ORDER=['t0p1_consecutive','t1_consecutive','t5_consecutive','t1_bridge1day']
LABELS=['0.1 mm\nconsecutive','1 mm\nconsecutive','5 mm\nconsecutive','1 mm\n1-day bridge']
def main():
 d=pd.read_csv(IN); gov=d[d.geography_type=='governorate']; nat=d[d.geography_type=='national'].set_index(['configuration','metric'])
 fig,axs=plt.subplots(3,2,figsize=(15,14)); axs=axs.flat
 for ax,(metric,label,unit) in zip(axs,METRICS):
  part=gov[gov.metric==metric]; allvals=[]; med=[]
  for i,cfg in enumerate(ORDER):
   vals=part[part.configuration==cfg].metric_ols_slope_adjusted_for_log_seasonal_precip_per_decade
   lo,mid,hi=vals.min(),vals.median(),vals.max(); allvals += [lo,hi]
   ax.vlines(i,lo,hi,linewidth=2,alpha=.55); ax.scatter(i,mid,marker='o',s=55,label='Governorate median' if i==0 else None)
   n=float(nat.loc[(cfg,metric),'metric_ols_slope_adjusted_for_log_seasonal_precip_per_decade'])
   ax.scatter(i,n,marker='D',s=48,label='National estimate' if i==0 else None)
  ax.axhline(0,linewidth=1); ax.set_xticks(range(4)); ax.set_xticklabels(LABELS); ax.set_ylabel(unit); ax.set_title(label,loc='left'); ax.grid(axis='y',alpha=.25)
  ax.text(.02,.97,'Vertical range: min–max of 14 governorates',transform=ax.transAxes,va='top',fontsize=8)
 axs[5].axis('off'); axs[0].legend(fontsize=8,loc='best')
 fig.suptitle('Seasonal-total-adjusted event trends: definition sensitivity',fontsize=15)
 fig.text(.5,.015,'24 seasons (2001–02 to 2024–25). OLS: metric ~ season midpoint + log(1 + seasonal CHIRPS v3 RNL total). Descriptive slopes only.',ha='center',fontsize=8)
 fig.tight_layout(rect=[0,.035,1,.96]); fig.savefig(OUT,dpi=220,bbox_inches='tight'); plt.close(fig); print('WROTE',OUT)
if __name__=='__main__': main()
