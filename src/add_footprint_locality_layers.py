from pathlib import Path
import pandas as pd, geopandas as gpd
p=Path('outputs/reports/syria_2024_25_cropland_hotspots_HOT_OCHA_crosscheck.gpkg')
comp=pd.read_csv('outputs/reports/syria_2024_25_cluster_footprint_nearest_localities_comparison.csv')
existing={layer:gpd.read_file(p,layer=layer) for layer in ['hotspot_polygons','cluster_centroids','nearest_HOT_community','worst_NDVI_cells']}
for src,suffix in [('HOT_2026','HOT'),('OCHA_2019','OCHA')]:
 d=comp[['cluster_id','governorate','cluster_cells','nearest_name_en_'+src,'nearest_name_ar_'+src,'distance_to_cluster_footprint_km_'+src,'point_inside_cluster_polygon_'+src,'locality_lon_'+src,'locality_lat_'+src]].copy()
 d.columns=['cluster_id','governorate','cluster_cells','nearest_locality_en','nearest_locality_ar','distance_to_footprint_km','inside_cluster_polygon','longitude','latitude']
 g=gpd.GeoDataFrame(d,geometry=gpd.points_from_xy(d.longitude,d.latitude),crs='EPSG:4326')
 existing['nearest_'+suffix+'_to_footprint']=g
p.unlink()
for layer,g in existing.items(): g.to_file(p,layer=layer,driver='GPKG',index=False)
# update the Arabic report with the more informative polygon-based distance results
rp=Path('outputs/reports/Syria_2024_25_Locality_Crosscheck_OCHA_HOT_AR.md')
s=rp.read_text(encoding='utf-8')
section='''\n## مطابقة إضافية مع حدود البؤرة نفسها\n\nلتجنب الاعتماد على مركز البؤرة وحده، حسبت أيضاً أقرب موقع مسمى إلى مضلع البؤرة الزراعية. إذا وقع موقع داخل المضلع فالمسافة إلى البؤرة تساوي صفراً، ويُختار من المواقع الواقعة داخله أقربها إلى مركز المضلع؛ وإذا لم يقع أي موقع داخله، تُحسب أقصر مسافة إلى حدوده.\n\n- HOT: 83 من 107 بؤر تحتوي نقطة تجمع مسماة داخل المضلع، و95 من 107 تبعد أقرب نقطة لها 5 كم أو أقل.\n- OCHA: 85 من 107 تحتوي نقطة داخل المضلع، و96 من 107 تبعد أقرب نقطة لها 5 كم أو أقل.\n- هذا اختبار تقاطع مكاني مع خلايا شبكة البؤرة، وليس إثباتاً أن كامل القرية أو الحقول المحيطة بها متأثرة.\n- جدول المقارنة: `syria_2024_25_cluster_footprint_nearest_localities_comparison.csv`.\n- التفاصيل حسب المصدر: `syria_2024_25_cluster_footprint_nearest_localities.csv`.\n'''
if '## مطابقة إضافية مع حدود البؤرة نفسها' not in s: s += section
rp.write_text(s,encoding='utf-8')
print('GPKG_LAYERS',__import__('pyogrio').list_layers(p).tolist())
