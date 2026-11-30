#!/usr/bin/env python3
"""Plot governorate-scale temporal slopes for daily CHIRPS v3 RNL event metrics."""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1]
REPORTS=ROOT/'outputs/reports/chirps_v3_rnl_daily_events'
WEB=ROOT/'web'
METRICS={
 'wet_day_frequency_pct_area_weighted_mean':('Wet-day frequency','pp/decade'),
 'event_count_area_weighted_mean':('Event count','events/cell/season/decade'),
 'mean_event_duration_days_area_weighted_mean':('Mean event duration','days/decade'),
 'longest_dry_spell_days_area_weighted_mean':('Longest dry spell','days/decade'),
 'top_event_share_season_pct_area_weighted_mean':('Top-event share','pp/decade'),
}
def main():
 d=pd.read_csv(REPORTS/'governorate_temporal_event_trends.csv')
 g=d[d.geography_type=='governorate'].copy()
 order=g[g.metric==next(iter(METRICS))].sort_values('median_24_seasons',ascending=False).geography.tolist()
 fig,axes=plt.subplots(len(METRICS),1,figsize=(14,15),sharex=True)
 for ax,(metric,(label,unit)) in zip(axes,METRICS.items()):
  p=g[g.metric==metric].set_index('geography').loc[order]
  vals=p.theil_sen_slope_per_decade
  ax.barh(range(len(order)),vals)
  ax.axvline(0,linewidth=1)
  ax.set_yticks(range(len(order))); ax.set_yticklabels(order if ax is axes[0] else [])
  ax.invert_yaxis(); ax.set_ylabel(label,rotation=0,labelpad=92,va='center',ha='right')
  ax.grid(axis='x',alpha=.25)
  for i,v in enumerate(vals): ax.text(v+(0.04 if v>=0 else -0.04),i,f'{v:+.2f}',va='center',ha='left' if v>=0 else 'right',fontsize=7)
  ax.set_title(f'{label} ({unit})',loc='left',fontsize=10)
 fig.suptitle('Governorate trends in CHIRPS v3 RNL daily-event metrics, 2001–2025',fontsize=15,y=.995)
 fig.text(.5,.005,'Theil–Sen slopes per decade from 24 wet seasons; >=1 mm/day consecutive wet-day definition. Descriptive only; daily timing is ERA5-disaggregated.',ha='center',fontsize=8)
 fig.tight_layout(rect=[.17,.025,1,.98],h_pad=1.1)
 out=WEB/'chirps-v3-rnl-governorate-temporal-trends.png'
 fig.savefig(out,dpi=220,bbox_inches='tight'); plt.close(fig)
 print('WROTE',out)
if __name__=='__main__': main()
