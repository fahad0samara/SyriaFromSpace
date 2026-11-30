from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1];P=ROOT/'outputs/reports/chirps_v3_rnl_daily_events/governorate_spatial_event_trend_concentration.csv';OUT=ROOT/'web/chirps-v3-rnl-spatial-event-trend-concentration.png'
ORDER=['Lattakia','Tartous','Idleb','Hama','Homs','Aleppo','Al-Hasakeh','Ar-Raqqa','Deir-ez-Zor','As-Sweida',"Dar'a",'Quneitra','Damascus','Rural Damascus'];METRICS=['Wet-day frequency','Event count','Mean event duration','Longest dry spell','Top-event share'];CONFIGS=['t0p1_consecutive','t1_consecutive','t5_consecutive','t1_bridge1day']
def main():
 d=pd.read_csv(P);fig,axs=plt.subplots(1,4,figsize=(19,8),sharey=True)
 for ax,cfg in zip(axs,CONFIGS):
  p=d[d.configuration==cfg].pivot(index='governorate',columns='metric_label',values='adjusted_slope_per_decade').reindex(ORDER)[METRICS]
  im=ax.imshow(p.values,aspect='auto',cmap='RdBu_r',interpolation='nearest');ax.set_title(cfg.replace('_',' '),fontsize=9);ax.set_xticks(range(len(METRICS)));ax.set_xticklabels(['Wet days','Events','Mean\nduration','Longest\ndry spell','Top-event\nshare'],rotation=0,fontsize=8)
  for i in range(len(ORDER)):
   for j in range(len(METRICS)): ax.text(j,i,f'{p.iloc[i,j]:+.1f}',ha='center',va='center',fontsize=6)
  ax.set_yticks(range(len(ORDER)));ax.set_yticklabels(ORDER,fontsize=8);ax.axhline(4.5,color='black',lw=1);ax.axhline(8.5,color='black',lw=1)
 fig.suptitle('Spatial concentration of seasonal-rainfall-adjusted event trends by governorate',fontsize=14);fig.text(.5,.015,'OLS slopes per decade; metric ~ year + log(1 + seasonal CHIRPS v3 RNL total). Red/blue sign reflects positive/negative direction.',ha='center',fontsize=8);fig.tight_layout(rect=[0,.05,1,.95]);fig.savefig(OUT,dpi=220,bbox_inches='tight');plt.close(fig);print(OUT)
if __name__=='__main__':main()
