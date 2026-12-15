import pandas as pd, geopandas as gpd, numpy as np, json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=Path('outputs/reports'); F=Path('outputs/figures'); W=Path('web'); A=W/'assets'
d=pd.read_csv(R/'syria_national_grid_24season_timeseries.csv')
a=gpd.read_file('data/external/hdx_cod_ab_syr/syr_admin1.geojson').to_crs(4326)
u=d.drop_duplicates('cell_id')
p=gpd.GeoDataFrame(u[['cell_id','longitude','latitude']],geometry=gpd.points_from_xy(u.longitude,u.latitude),crs=4326)
j=gpd.sjoin(p,a[['adm1_name','adm1_name1','geometry']],how='left',predicate='within')
assert len(j)==7428 and j.cell_id.nunique()==7428 and j.adm1_name.notna().all()
d=d.merge(j[['cell_id','adm1_name','adm1_name1']],on='cell_id',validate='many_to_one')
d['rv']=d.rain_pct_vs_23season_median<0
d['nv']=d.ndvi_delta_vs_23season_median.notna()
d['nlow']=d.nv&(d.ndvi_delta_vs_23season_median<0)
d['joint']=d.rv&d.nlow
out=[]
for (en,ar,se),g in d.groupby(['adm1_name','adm1_name1','season'],sort=False):
 v=g[g.nv]
 out.append(dict(governorate_en=en,governorate_ar=ar,season=se,grid_cells=len(g),ndvi_valid_cells=len(v),median_rain_anomaly_pct=g.rain_pct_vs_23season_median.median(),rain_below_baseline_pct=100*g.rv.mean(),median_winter_ndvi_delta=v.ndvi_delta_vs_23season_median.median(),ndvi_below_baseline_pct=100*(v.ndvi_delta_vs_23season_median<0).mean(),joint_below_baseline_pct=100*g.joint.mean(),median_seasonal_rain_mm=g.rain_mm.median()))
t=pd.DataFrame(out).sort_values(['governorate_en','season'])
t.to_csv(R/'syria_governorate_24season_timeseries.csv',index=False,encoding='utf-8-sig')
last=t[t.season=='2024-2025'].sort_values('joint_below_baseline_pct',ascending=False)
last.to_csv(R/'syria_governorate_24season_summary.csv',index=False,encoding='utf-8-sig')
seasons=sorted(t.season.unique()); names=sorted(t.governorate_en.unique())
for key,title,ylab,file in [('median_rain_anomaly_pct','Seasonal rainfall anomaly','Rain anomaly (%)','syria_governorate_rainfall_24season.png'),('median_winter_ndvi_delta','Winter NDVI delta','NDVI difference','syria_governorate_ndvi_24season.png')]:
 fig,axs=plt.subplots(4,4,figsize=(17,13),sharex=True)
 for ax,n in zip(axs.flat,names):
  g=t[t.governorate_en==n]; ax.plot(range(24),g[key],marker='o',ms=2,lw=1.2); ax.axhline(0,color='black',lw=.6); ax.set_title(f"{n} (n={int(g.grid_cells.iloc[-1])})",fontsize=9); ax.grid(alpha=.2); ax.set_xticks([0,5,10,15,20,23]); ax.set_xticklabels(['01-02','06-07','11-12','16-17','21-22','24-25'],fontsize=7)
 for ax in axs.flat[len(names):]: ax.axis('off')
 fig.suptitle(title); fig.tight_layout(); fig.savefig(F/file,dpi=160,bbox_inches='tight'); plt.close(fig)
latest=a.merge(last,left_on='adm1_name',right_on='governorate_en',how='left')
latest.to_file(A/'syria_governorate_temporal_latest.geojson',driver='GeoJSON')
payload={'seasons':seasons,'governorates':[]}
for en,ar in d[['adm1_name','adm1_name1']].drop_duplicates().itertuples(index=False,name=None):
 g=t[t.governorate_en==en]
 payload['governorates'].append({'en':en,'ar':ar,'n':int(g.grid_cells.iloc[-1]),'series':g[['season','median_rain_anomaly_pct','median_winter_ndvi_delta','rain_below_baseline_pct','ndvi_below_baseline_pct','joint_below_baseline_pct']].replace({np.nan:None}).to_dict('records')})
(A/'syria_governorate_temporal_series.json').write_text(json.dumps(payload,ensure_ascii=False),encoding='utf-8')
lines=['# التحليل الزمني للمطر والغطاء النباتي حسب المحافظات','', '- 24 موسماً من 2001–2002 إلى 2024–2025.','- 7,428 خلية موزعة مرة واحدة على 14 محافظة.','- خط الأساس لكل خلية هو وسيط المواسم الـ23 السابقة.','- تجميع المحافظة حسب مراكز الخلايا، وليس متوسطاً موزوناً بالمساحة.','','## موسم 2024–2025','', '| المحافظة | الخلايا | وسيط شذوذ المطر | مطر دون الأساس | وسيط NDVI delta | المؤشران منخفضان |','|---|---:|---:|---:|---:|---:|']
for r in last.itertuples(): lines.append(f'| {r.governorate_en} | {r.grid_cells} | {r.median_rain_anomaly_pct:.1f}% | {r.rain_below_baseline_pct:.1f}% | {r.median_winter_ndvi_delta:.3f} | {r.joint_below_baseline_pct:.1f}% |')
lines+=['','## حدود التفسير','- دمشق خمس خلايا فقط؛ لا تقارن نسبتها بالمحافظات الكبيرة. القنيطرة 65 خلية، وتحتاج حذراً.','- CHIRPS daily RNL يوزع المجاميع الخماسية زمنياً باستخدام ERA5؛ نعتمد المجاميع الموسمية.','- NDVI مؤشر اخضرار وليس غلة محصول. التزامن لا يثبت السببية أو الضرر الميداني.']
(R/'Syria_Governorate_Temporal_Analysis_AR.md').write_text('\n'.join(lines),encoding='utf-8')
