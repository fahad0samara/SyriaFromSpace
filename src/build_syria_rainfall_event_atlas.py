from pathlib import Path
import pandas as pd, geopandas as gpd
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'outputs/reports/chirps_v3_rnl_daily_events'; WEB=ROOT/'web'
classes=pd.read_csv(R/'governorate_event_pattern_classes.csv')
directions=pd.read_csv(R/'governorate_event_pattern_metric_directions.csv')
nat=pd.read_csv(R/'national_season_event_metrics.csv');nat=nat[nat.configuration.eq('t1_consecutive')].sort_values('season')
macro=pd.read_csv(R/'macroregion_event_concentration_trajectories.csv')
geo=gpd.read_file(ROOT/'data/external/hdx_cod_ab_syr/syr_admin1.geojson').merge(classes,left_on='adm1_name',right_on='governorate',how='left')
# coherent class palette; map
class_order=['Consistent concentration + dry-spell lengthening','Consistent concentration (dry-spell mixed)','Event-count decline only','Opposing event-count pattern','Mixed / definition-sensitive']
palette=plt.get_cmap('Set2',5); colors={c:palette(i) for i,c in enumerate(class_order)}
fig,ax=plt.subplots(figsize=(11,9));geo.plot(ax=ax,color=geo.pattern_class.map(colors),edgecolor='#26352f',linewidth=.55)
for _,row in geo.iterrows():
 p=row.geometry.representative_point();ax.text(p.x,p.y,row.adm1_name,fontsize=6.2,ha='center',va='center',color='#18241f')
ax.set_title('Syria | Governorate rainfall-event pattern classes',fontsize=17,pad=14);ax.axis('off')
handles=[plt.Line2D([0],[0],marker='s',linestyle='',markersize=9,color=colors[c],label=c) for c in class_order if c in set(classes.pattern_class)]
ax.legend(handles=handles,loc='lower left',fontsize=8,frameon=True,framealpha=.95)
fig.text(.5,.025,'Directional agreement in >=3 of 4 event definitions | 24 wet seasons | exploratory, not significance or impact classes',ha='center',fontsize=8)
fig.tight_layout(rect=[0,.05,1,1]);fig.savefig(WEB/'syria-rainfall-event-atlas-map.png',dpi=240,bbox_inches='tight');plt.close(fig)
# 3-page report
pdf=WEB/'Syria_Rainfall_Event_Regime_Atlas_2001-2025.pdf'
with PdfPages(pdf) as book:
 fig=plt.figure(figsize=(11.7,8.3));fig.patch.set_facecolor('#f4f6ef');fig.text(.08,.84,'SYRIA FROM SPACE',fontsize=12,weight='bold',color='#365b48');fig.text(.08,.72,'Rainfall Event\nRegime Atlas',fontsize=34,weight='bold',color='#193b2e');fig.text(.08,.58,'Daily CHIRPS v3 RNL-derived event characteristics | 2001-02 to 2024-25',fontsize=13,color='#45584e');fig.text(.08,.42,'14 governorates  |  24 wet seasons  |  4 event definitions  |  5,094 daily dates',fontsize=12);fig.text(.08,.27,'This atlas summarises event frequency, dry-spell duration and rainfall concentration. It maps directional patterns that persist across alternative event definitions; it does not identify causes, impacts or validated hazard levels.',fontsize=11,wrap=True);fig.text(.08,.12,'Analytical boundaries: OCHA/HDX COD-AB Syria ADM1. All findings descriptive.',fontsize=9,color='#58685e');book.savefig(fig,bbox_inches='tight');plt.close(fig)
 fig,axs=plt.subplots(1,2,figsize=(11.7,8.3));geo.plot(ax=axs[0],color=geo.pattern_class.map(colors),edgecolor='white',linewidth=.6);axs[0].set_title('Governorate pattern classes',weight='bold');axs[0].axis('off');axs[0].legend(handles=handles,loc='lower left',fontsize=6.5,frameon=True)
 # metric direction heatmap with five indicators
 order=sorted(classes.governorate.tolist());metrics=['count','dry','share','freq','duration'];labels=['Event count','Longest dry spell','Top-event share','Wet-day frequency','Mean event duration'];pivot=directions.pivot(index='governorate',columns='metric',values='direction').reindex(index=order,columns=metrics);vals=pivot.replace({'+':1,'-':-1,'mixed':0}).astype(float).values
 axs[1].imshow(vals,aspect='auto',vmin=-1,vmax=1,cmap='RdYlGn');axs[1].set_yticks(range(len(order)),order,fontsize=7);axs[1].set_xticks(range(5),labels,rotation=35,ha='right',fontsize=7);axs[1].set_title('Direction stable in >=3/4 definitions',weight='bold')
 for i in range(len(order)):
  for j in range(5): axs[1].text(j,i,pivot.iloc[i,j],ha='center',va='center',fontsize=8)
 fig.suptitle('Spatial pattern and cross-definition consistency',fontsize=15,weight='bold');fig.text(.5,.02,'+ increasing slope  |  - decreasing slope  |  mixed = no 3-of-4 directional majority',ha='center',fontsize=8);fig.tight_layout(rect=[0,.05,1,.95]);book.savefig(fig,bbox_inches='tight');plt.close(fig)
 fig,axs=plt.subplots(2,1,figsize=(11.7,8.3));years=[int(str(s)[:4]) for s in nat.season]
 axs[0].plot(years,nat.event_count_area_weighted_mean,marker='o',label='Event count / cell / season');axs[0].set_ylabel('Events');axs[0].grid(alpha=.25);axs[0].legend()
 axs[1].plot(years,nat.longest_dry_spell_days_area_weighted_mean,marker='o',label='Longest dry spell (days)');axs[1].plot(years,nat.top_event_share_season_pct_area_weighted_mean,marker='s',label='Top-event share (%)');axs[1].set_ylabel('Days / percent');axs[1].set_xlabel('Wet-season start year');axs[1].grid(alpha=.25);axs[1].legend()
 fig.suptitle('National seasonal trajectories | primary >=1 mm/day definition',fontsize=15,weight='bold');fig.text(.5,.015,'24 seasons; descriptive area-weighted means. Daily RNL timing is ERA5-driven disaggregation of pentadal CHIRPS totals.',ha='center',fontsize=8);fig.tight_layout(rect=[0,.04,1,.95]);book.savefig(fig,bbox_inches='tight');plt.close(fig)
print('PDF',pdf.stat().st_size,'MAP',(WEB/'syria-rainfall-event-atlas-map.png').stat().st_size)
print(classes.pattern_class.value_counts().to_string())
