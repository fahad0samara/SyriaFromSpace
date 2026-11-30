from pathlib import Path
import pandas as pd, geopandas as gpd
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1]
INP=ROOT/'outputs/reports/chirps_v3_rnl_daily_events/seasonal_total_adjusted_event_definition_robustness.csv'
OUT=ROOT/'outputs/reports/chirps_v3_rnl_daily_events'
D=pd.read_csv(INP); D=D[D.geography_type=='governorate']
metrics={'count':'event_count_area_weighted_mean','dry':'longest_dry_spell_days_area_weighted_mean','share':'top_event_share_season_pct_area_weighted_mean','freq':'wet_day_frequency_pct_area_weighted_mean','duration':'mean_event_duration_days_area_weighted_mean'}
rows=[]
for gov,g in D.groupby('geography'):
 r={'governorate':gov}
 for k,m in metrics.items():
  x=g[g.metric==m].set_index('configuration').metric_ols_slope_adjusted_for_log_seasonal_precip_per_decade
  vals=x.values;pos=int((vals>0).sum());neg=int((vals<0).sum());r[k+'_positive_definitions']=pos;r[k+'_negative_definitions']=neg;r[k+'_median_slope']=float(x.median());r[k+'_direction_consistency']=max(pos,neg)/len(vals)
 r['pattern_class']=('Consistent concentration + dry-spell lengthening' if r['count_negative_definitions']>=3 and r['share_positive_definitions']>=3 and r['dry_positive_definitions']>=3 else ('Consistent concentration (dry-spell mixed)' if r['count_negative_definitions']>=3 and r['share_positive_definitions']>=3 else ('Event-count decline only' if r['count_negative_definitions']>=3 else ('Opposing event-count pattern' if r['count_positive_definitions']>=3 else 'Mixed / definition-sensitive'))))
 r['class_rule']='Direction criterion: >=3 of 4 event definitions; no significance claim.'
 rows.append(r)
S=pd.DataFrame(rows).sort_values('governorate');S.to_csv(OUT/'governorate_event_pattern_classes.csv',index=False)
# Long metrics for a summary heatmap; sign votes per definition.
long=[]
for _,r in S.iterrows():
 for k in metrics:
  long.append({'governorate':r.governorate,'metric':k,'direction':('+' if r[k+'_positive_definitions']>=3 else ('-' if r[k+'_negative_definitions']>=3 else 'mixed')),'median_adjusted_slope':r[k+'_median_slope'],'definitions_positive':r[k+'_positive_definitions'],'definitions_negative':r[k+'_negative_definitions']})
T=pd.DataFrame(long);T.to_csv(OUT/'governorate_event_pattern_metric_directions.csv',index=False)
G=gpd.read_file(ROOT/'data/external/hdx_cod_ab_syr/syr_admin1.geojson');G=G.merge(S,left_on='adm1_name',right_on='governorate',how='left')
classes=list(S.pattern_class.unique()); cmap=plt.get_cmap('Set2',len(classes)); colors={c:cmap(i) for i,c in enumerate(classes)}
fig,ax=plt.subplots(figsize=(11,9));G['plot_color']=G.pattern_class.map(colors);G.plot(ax=ax,color=G.plot_color,edgecolor='#333',linewidth=.5)
for _,p in G.iterrows():
 pt=p.geometry.representative_point();ax.text(pt.x,pt.y,p.adm1_name if 'adm1_name' in G.columns else p.governorate,fontsize=6.5,ha='center',va='center')
ax.axis('off');ax.set_title('Governorate rainfall-event trend-pattern classes',fontsize=15,pad=12)
handles=[plt.Line2D([0],[0],marker='s',linestyle='',color=colors[c],label=c) for c in classes];ax.legend(handles=handles,loc='lower left',fontsize=8,frameon=True)
fig.text(.5,.015,'24 seasons; precipitation-adjusted slopes; pattern classes require directional agreement in >=3/4 definitions. Exploratory, not significance or validation.',ha='center',fontsize=8);fig.tight_layout(rect=[0,.05,1,.95]);fig.savefig(ROOT/'web/chirps-v3-rnl-governorate-event-pattern-classes.png',dpi=220,bbox_inches='tight');plt.close(fig)
print(S[['governorate','pattern_class','count_negative_definitions','share_positive_definitions','dry_positive_definitions']].to_string(index=False));print('map saved')

