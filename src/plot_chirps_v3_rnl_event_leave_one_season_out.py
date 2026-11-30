#!/usr/bin/env python3
"""Visualize leave-one-season-out stability of adjusted event trend slopes."""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1]
IN=ROOT/'outputs/reports/chirps_v3_rnl_daily_events/seasonal_total_adjusted_event_leave_one_season_out_summary.csv'
OUT=ROOT/'web/chirps-v3-rnl-event-leave-one-season-out.png'
CONFIGS=['t0p1_consecutive','t1_consecutive','t5_consecutive','t1_bridge1day']
LABELS=['0.1 mm','1 mm','5 mm','1 mm + bridge']
METRICS=['Wet-day frequency','Event count','Mean event duration','Longest dry spell','Top-event share']
def main():
 d=pd.read_csv(IN); fig,axs=plt.subplots(2,3,figsize=(16,10)); axs=axs.flat
 for ax,metric in zip(axs,METRICS):
  g=d[(d.metric_label==metric)&(d.geography_type=='national')].set_index('configuration')
  for i,c in enumerate(CONFIGS):
   r=g.loc[c]; ax.vlines(i,r.loo_min_slope_per_decade,r.loo_max_slope_per_decade,linewidth=4,alpha=.55)
   ax.scatter(i,r.full_slope_per_decade,s=55,marker='D',zorder=3)
  ax.axhline(0,linewidth=1); ax.set_xticks(range(4));ax.set_xticklabels(LABELS,rotation=12);ax.set_title(metric,loc='left');ax.grid(axis='y',alpha=.25);ax.set_ylabel('Adjusted OLS slope / decade')
  ax.text(.02,.97,'Range: 24 leave-one-season-out fits; diamond: full 24-season fit',transform=ax.transAxes,va='top',fontsize=8)
 ax=axs[5];g=d[(d.metric_label=='Top-event share')&(d.geography_type=='governorate')].groupby('configuration').full_sign_stable_all_24.sum().reindex(CONFIGS)
 ax.bar(range(4),g.values);ax.set_xticks(range(4));ax.set_xticklabels(LABELS,rotation=12);ax.set_ylim(0,14);ax.set_yticks(range(0,15,2));ax.set_ylabel('Governorates sign-stable in all 24 omissions');ax.set_title('Top-event share: sign stability',loc='left');ax.grid(axis='y',alpha=.25)
 fig.suptitle('Leave-one-season-out sensitivity of rainfall-event trend slopes',fontsize=15)
 fig.text(.5,.015,'24 October–April seasons (2001–02 to 2024–25). Models: metric ~ year + log(1 + seasonal CHIRPS v3 RNL total).',ha='center',fontsize=8)
 fig.tight_layout(rect=[0,.04,1,.96]);fig.savefig(OUT,dpi=220,bbox_inches='tight');plt.close(fig);print('WROTE',OUT)
if __name__=='__main__':main()
