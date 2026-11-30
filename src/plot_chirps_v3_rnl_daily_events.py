#!/usr/bin/env python3
"""Plot validated CHIRPS v3 RNL daily-event summaries."""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.stats import theilslopes

ROOT=Path(__file__).resolve().parents[1]
REPORTS=ROOT/'outputs/reports/chirps_v3_rnl_daily_events'
WEB=ROOT/'web'


def main():
    n=pd.read_csv(REPORTS/'national_season_event_metrics.csv').sort_values('season')
    g=pd.read_csv(REPORTS/'governorate_season_event_metrics.csv')
    primary=n[n.configuration=='t1_consecutive'].sort_values('season').reset_index(drop=True)
    bridge=n[n.configuration=='t1_bridge1day'].sort_values('season').reset_index(drop=True)
    x=np.arange(len(primary))
    labels=primary.season.tolist()
    fig,axes=plt.subplots(3,1,figsize=(13,12),sharex=True)
    specs=[
        ('wet_day_frequency_pct_area_weighted_mean','Wet-day frequency (%)','t1'),
        ('event_count_area_weighted_mean','Events per grid cell per wet season','t1'),
        ('longest_dry_spell_days_area_weighted_mean','Longest dry spell (days)','t1'),
    ]
    for ax,(col,title,_) in zip(axes,specs):
        y=primary[col].to_numpy(dtype=float)
        ax.plot(x,y,marker='o',linewidth=1.8,label='Consecutive wet days (>=1 mm/day)')
        slope,intercept,*_=theilslopes(y,x)
        ax.plot(x,intercept+slope*x,linestyle='--',linewidth=1.4,label=f'Theil-Sen descriptive slope: {slope*10:+.2f}/decade')
        if col=='event_count_area_weighted_mean':
            ax.plot(x,bridge[col].to_numpy(dtype=float),marker='.',linewidth=1.3,alpha=.8,label='One-day-gap bridge sensitivity')
        ax.set_ylabel(title)
        ax.grid(True,alpha=.25)
        ax.legend(loc='best',fontsize=8)
    axes[-1].set_xticks(x[::2]); axes[-1].set_xticklabels([labels[i] for i in x[::2]],rotation=35,ha='right')
    fig.suptitle('Daily CHIRPS v3 RNL event characteristics across 24 Syrian wet seasons',fontsize=15,y=.995)
    fig.text(.5,.005,'Area-weighted means across 7,428 Syria grid-cell centres; daily timing is ERA5-disaggregated RNL, not independent daily gauge observations.',ha='center',fontsize=8)
    fig.tight_layout(rect=[0,.025,1,.98])
    fig.savefig(WEB/'chirps-v3-rnl-daily-event-trends.png',dpi=220,bbox_inches='tight'); plt.close(fig)

    gov=g[g.configuration=='t1_consecutive'].groupby('governorate').agg(
        wet=('wet_day_frequency_pct_area_weighted_mean','median'),
        dry=('longest_dry_spell_days_area_weighted_mean','median'),
        duration=('mean_event_duration_days_area_weighted_mean','median')
    ).sort_values('wet')
    fig,axes=plt.subplots(1,2,figsize=(14,8))
    axes[0].barh(gov.index,gov.wet); axes[0].set_xlabel('Median area-weighted wet-day frequency (%)'); axes[0].set_title('Wet-day frequency')
    axes[1].barh(gov.index,gov.dry); axes[1].set_xlabel('Median area-weighted longest dry spell (days)'); axes[1].set_title('Longest dry spell')
    for ax in axes: ax.grid(axis='x',alpha=.25)
    fig.suptitle('Governorate profiles, 24 seasons; wet-day threshold >=1 mm/day',fontsize=14)
    fig.text(.5,.01,'Medians across 24 seasonal governorate summaries; OCHA/HDX ADM1 point-in-polygon assignment; descriptive, not independent samples.',ha='center',fontsize=8)
    fig.tight_layout(rect=[0,.035,1,.95])
    fig.savefig(WEB/'chirps-v3-rnl-governorate-event-profile.png',dpi=220,bbox_inches='tight'); plt.close(fig)

    cfgs=['t0p1_consecutive','t1_consecutive','t1_bridge1day','t5_consecutive']
    order=['>=0.1 mm/day','>=1 mm/day','>=1 mm/day + 1-day bridge','>=5 mm/day']
    stats=[]
    for cfg in cfgs:
        d=n[n.configuration==cfg]
        stats.append([
            d.wet_day_frequency_pct_area_weighted_mean.median(),
            d.event_count_area_weighted_mean.median(),
            d.mean_event_duration_days_area_weighted_mean.median(),
        ])
    arr=np.asarray(stats)
    fig,axes=plt.subplots(1,3,figsize=(14,5))
    titles=['Wet-day frequency (%)','Events per cell / season','Mean event duration (days)']
    for j,ax in enumerate(axes):
        ax.bar(np.arange(len(order)),arr[:,j]); ax.set_title(titles[j]); ax.set_xticks(np.arange(len(order))); ax.set_xticklabels(order,rotation=35,ha='right',fontsize=8); ax.grid(axis='y',alpha=.25)
    fig.suptitle('Sensitivity of daily event metrics to wet-day threshold and gap definition',fontsize=14)
    fig.text(.5,.01,'Bar heights are medians across 24 season-level national area-weighted means. The bridge changes event grouping, not wet-day counts.',ha='center',fontsize=8)
    fig.tight_layout(rect=[0,.06,1,.93])
    fig.savefig(WEB/'chirps-v3-rnl-threshold-sensitivity.png',dpi=220,bbox_inches='tight'); plt.close(fig)

    gov.to_csv(REPORTS/'governorate_event_profile_medians.csv')
    print('WROTE',*[str(WEB/x) for x in ['chirps-v3-rnl-daily-event-trends.png','chirps-v3-rnl-governorate-event-profile.png','chirps-v3-rnl-threshold-sensitivity.png']],sep='\n')

if __name__=='__main__': main()
