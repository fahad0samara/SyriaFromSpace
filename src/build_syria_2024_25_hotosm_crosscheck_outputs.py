from pathlib import Path
import pandas as pd, geopandas as gpd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
out=Path('outputs/reports'); figs=Path('outputs/figures')
r=pd.read_csv(out/'syria_2024_25_cluster_locality_crosscheck_OCHA_HOT.csv')
base=gpd.read_file(out/'syria_2024_25_cropland_hotspot_clusters.gpkg')
admin=gpd.read_file('data/external/hdx_cod_ab_syr/syr_admin1.geojson')
cells=pd.read_csv(out/'syria_2024_25_cropland_cluster_cells.csv')
# Enrich cluster polygons and create point layers from cross-check.
base=base.merge(r[['cluster_id','OCHA_2019_nearest_en','HOT_2026_nearest_en','HOT_2026_nearest_ar','HOT_2026_place_type','HOT_2026_osm_id','HOT_2026_distance_km','nearest_point_separation_km','same_admin2']],on='cluster_id',how='left')
cent=gpd.GeoDataFrame(r.copy(),geometry=gpd.points_from_xy(r.centroid_lon,r.centroid_lat),crs='EPSG:4326')
hotpts=gpd.GeoDataFrame(r.copy(),geometry=gpd.points_from_xy(r.centroid_lon,r.centroid_lat),crs='EPSG:4326')
# Recover HOT matched place coordinates by matching OSM IDs.
hot=gpd.read_file('data/external/hotosm_syria_populated_places_2026/populated_places.gpkg')
hot=hot[(hot.geometry.geom_type=='Point') & hot.id.isin(r.HOT_2026_osm_id)].drop_duplicates('id').set_index('id')
hotpts['matched_lon']=[hot.loc[i].geometry.x if i in hot.index else np.nan for i in hotpts.HOT_2026_osm_id]
hotpts['matched_lat']=[hot.loc[i].geometry.y if i in hot.index else np.nan for i in hotpts.HOT_2026_osm_id]
hotpts=gpd.GeoDataFrame(hotpts.drop(columns='geometry'),geometry=gpd.points_from_xy(hotpts.matched_lon,hotpts.matched_lat),crs='EPSG:4326')
worst=pd.read_csv(out/'syria_2024_25_cropland_cluster_nearest_localities.csv')
worst=worst[worst.point_role.eq('worst_ndvi_cell')]
worstg=gpd.GeoDataFrame(worst,geometry=gpd.points_from_xy(worst.point_lon,worst.point_lat),crs='EPSG:4326')
gpkg=out/'syria_2024_25_cropland_hotspots_HOT_OCHA_crosscheck.gpkg'
if gpkg.exists(): gpkg.unlink()
for layer,g in [('hotspot_polygons',base),('cluster_centroids',cent),('nearest_HOT_community',hotpts),('worst_NDVI_cells',worstg)]: g.to_file(gpkg,layer=layer,driver='GPKG',index=False)
# Flag records for manual inspection; separate long distances and inter-source mismatch.
flags=r[(r.HOT_2026_distance_km>10)|(r.nearest_point_separation_km>10)|(~r.same_admin2)].copy()
flags.to_csv(out/'syria_2024_25_locality_matches_manual_review.csv',index=False,encoding='utf-8-sig')
# National map, 107 clusters and HOT nearest populated place links.
fig,ax=plt.subplots(figsize=(12,13),constrained_layout=True)
admin.boundary.plot(ax=ax,color='#4b5563',linewidth=.75,zorder=1)
base.plot(ax=ax,column='cells',cmap='YlOrRd',legend=True,alpha=.72,edgecolor='#8b3a24',linewidth=.25,legend_kwds={'label':'Hotspot cells per connected cluster','shrink':.55},zorder=2)
ax.scatter(cent.centroid_lon,cent.centroid_lat,s=8,c='#222222',marker='o',linewidths=0,zorder=3)
ax.scatter(hotpts.matched_lon,hotpts.matched_lat,s=8,c='#087e8b',marker='^',linewidths=0,zorder=4)
for _,x in hotpts.iterrows():
 if pd.notna(x.matched_lon) and pd.notna(x.matched_lat): ax.plot([x.centroid_lon,x.matched_lon],[x.centroid_lat,x.matched_lat],color='#087e8b',linewidth=.35,alpha=.32,zorder=3)
# draw lines for the largest 20 clusters only
for _,x in r.iterrows():
 ax.plot([x.centroid_lon,x.centroid_lon if pd.isna(x.HOT_2026_distance_km) else x.centroid_lon],[x.centroid_lat,x.centroid_lat],alpha=0)
# Label largest clusters with closest HOT locality
for _,x in r.sort_values('cluster_cells',ascending=False).head(14).iterrows():
 ax.annotate(f"{x.governorate}: {x.HOT_2026_nearest_en}",(x.centroid_lon,x.centroid_lat),xytext=(4,3),textcoords='offset points',fontsize=6.5,color='#17202a')
ax.set_xlim(35.4,42.6); ax.set_ylim(32.0,37.6); ax.set_aspect('equal',adjustable='box')
ax.set_title('Syria 2024–25: Cropland Rainfall–NDVI Hotspots and Nearest HOT Localities',fontsize=13,weight='bold')
ax.set_xlabel('Longitude'); ax.set_ylabel('Latitude'); ax.grid(alpha=.15,linewidth=.35)
fig.text(.5,.005,'HOT populated-place points (OSM-derived, HDX snapshot 2026-12-03). Nearest locality is a reference, not evidence of local damage. ODbL.',ha='center',fontsize=8)
fig.savefig(figs/'syria_2024_25_national_cropland_hotspots_HOT_localities.png',dpi=220,bbox_inches='tight'); plt.close(fig)
# Updated Hasakeh/Aleppo comparison map with HOT names
fig,axs=plt.subplots(1,2,figsize=(16,9),constrained_layout=True)
for ax,gov in zip(axs,['Al-Hasakeh','Aleppo']):
 b=admin[admin.adm1_name.eq(gov)]; p=base[base.governorate.eq(gov)]; q=r[r.governorate.eq(gov)].sort_values('cluster_cells',ascending=False)
 b.boundary.plot(ax=ax,color='#303846',linewidth=1,zorder=1)
 p.plot(ax=ax,color='#f2a65a',edgecolor='#a34f20',linewidth=.4,alpha=.72,zorder=2)
 for _,x in q.iterrows():
  if x.HOT_2026_osm_id in hot.index: ax.plot([x.centroid_lon,hot.loc[x.HOT_2026_osm_id].geometry.x],[x.centroid_lat,hot.loc[x.HOT_2026_osm_id].geometry.y],color='#087e8b',linewidth=.55,alpha=.45,zorder=3)
 ax.scatter(q.centroid_lon,q.centroid_lat,s=20,color='#c1121f',edgecolor='white',linewidth=.3,zorder=4)
 ax.scatter(q.apply(lambda x: hot.loc[x.HOT_2026_osm_id].geometry.x,axis=1),q.apply(lambda x: hot.loc[x.HOT_2026_osm_id].geometry.y,axis=1),s=16,marker='^',color='#087e8b',edgecolor='white',linewidth=.3,zorder=5)
 for _,x in q.head(10).iterrows(): ax.annotate(f"{x.HOT_2026_nearest_en} ({x.HOT_2026_distance_km:.1f} km)",(x.centroid_lon,x.centroid_lat),xytext=(4,4),textcoords='offset points',fontsize=7)
 mnx,mny,mxx,mxy=b.total_bounds; dx=(mxx-mnx)*.04; dy=(mxy-mny)*.04
 ax.set_xlim(mnx-dx,mxx+dx); ax.set_ylim(mny-dy,mxy+dy); ax.set_title(f'{gov}: {int(q.cluster_cells.sum())} hotspot cells',weight='bold'); ax.set_xlabel('Longitude'); ax.set_ylabel('Latitude'); ax.grid(alpha=.15)
fig.suptitle('Hasakeh and Aleppo: Hotspot Clusters with HOT Populated Places',fontsize=14,weight='bold')
fig.text(.5,.01,'HOT snapshot 2026-12-03 (ODbL). Nearest locality is geographic proximity only, not a damage attribution.',ha='center',fontsize=8)
fig.savefig(figs/'syria_2024_25_hasakeh_aleppo_HOT_localities.png',dpi=220,bbox_inches='tight'); plt.close(fig)
# Report
lines=['# تدقيق أسماء أقرب التجمعات: OCHA مقابل HOT/OSM','',f'- عدد سجلات HOT في GeoPackage: 30,264 (نقاط ومضلعات وطرق/عناصر أخرى).',f'- نقاط HOT المسماة ذات تصنيف مدينة/بلدة/قرية/نجع: {8379}.',f'- البؤر التي جرت مقارنتها: {len(r)}.',f'- تطابق المنطقة الإدارية الثانية: {int(r.same_admin2.sum())}/{len(r)}.',f'- تطابق الاسم اللاتيني حرفياً: {int(r.same_ascii_name.sum())}/{len(r)} (الاختلاف في الكتابة اللاتينية لا يعني بالضرورة اختلاف المكان).',f'- وسيط المسافة بين أقرب موقع OCHA وأقرب موقع HOT: {r.nearest_point_separation_km.median():.2f} كم؛ أقصى مسافة: {r.nearest_point_separation_km.max():.2f} كم.',f'- وسيط المسافة من مركز البؤرة إلى أقرب موقع HOT: {r.HOT_2026_distance_km.median():.2f} كم.',f'- سجلات تحتاج مراجعة يدوية بسبب مسافة HOT أكبر من 10 كم أو اختلاف موقع المطابقة بأكثر من 10 كم أو اختلاف المنطقة: {len(flags)}.', '', '## ملاحظات منهجية','', '- HOT/OSM أحدث زمنياً، لكنه ليس تعداداً رسمياً ولا يضمن اكتمال جميع القرى أو تحديث أسمائها.', '- استخدمت فقط عناصر Point المسماة والموسومة city/town/village/hamlet، ولم أخلط معها 21,103 مضلعاً سكنياً أو طرقاً وعناصر أخرى.', '- تطابق الإدارة الثانية بين أقرب مواقع المصدرين مؤشر اتساق إداري، وليس إثباتاً أن الاسمين يشيران إلى الموقع نفسه.', '- عند اختلاف الإحداثيات، لا نختار تلقائياً الأحدث باعتباره الصحيح؛ تحفظ المصادر منفصلة وتُعلّم الحالات للمراجعة.', '- أقرب تجمع إلى مركز البؤرة ليس بالضرورة التجمع الذي تقع داخله جميع خلايا البؤرة، ولا يعني أن القرية متضررة.', '', '## التراخيص','', '- OCHA populated places: CC BY 3.0 IGO.', '- HOT/OSM: Open Database License (ODbL). بيانات HOT محفوظة منفصلة؛ أي إعادة نشر لقاعدة مشتقة منها تتطلب مراعاة شروط ODbL والإسناد.', '', '## الملفات','', '- `syria_2024_25_cluster_locality_crosscheck_OCHA_HOT.csv` مقارنة المصادر لكل بؤرة.', '- `syria_2024_25_locality_matches_manual_review.csv` الحالات التي تستدعي مراجعة.', '- `syria_2024_25_cropland_hotspots_HOT_OCHA_crosscheck.gpkg` طبقات البؤر والمراكز ونقاط المواقع والخلايا الأشد.', '- `syria_2024_25_national_cropland_hotspots_HOT_localities.png` الخريطة الوطنية.', '- `syria_2024_25_hasakeh_aleppo_HOT_localities.png` خريطة الحسكة وحلب.', '']
Path('outputs/reports/Syria_2024_25_Locality_Crosscheck_OCHA_HOT_AR.md').write_text('\n'.join(lines),encoding='utf-8')
print('FLAGGED',len(flags),'GPKG',gpkg,'MAPS_CREATED')
print('FILES_OK',all(Path(x).exists() for x in [gpkg,figs/'syria_2024_25_national_cropland_hotspots_HOT_localities.png',figs/'syria_2024_25_hasakeh_aleppo_HOT_localities.png',out/'Syria_2024_25_Locality_Crosscheck_OCHA_HOT_AR.md']))
