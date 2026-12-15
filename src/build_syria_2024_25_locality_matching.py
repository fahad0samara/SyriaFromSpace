from pathlib import Path
import numpy as np
import pandas as pd
import geopandas as gpd
from scipy.spatial import cKDTree

ROOT=Path('.')
source=ROOT/'data/external/hdx_syria_populated_places/syr_humanitarian_locations_20200816.xlsx'
out=ROOT/'outputs/reports'; figs=ROOT/'outputs/figures'
out.mkdir(parents=True,exist_ok=True); figs.mkdir(parents=True,exist_ok=True)
places=pd.read_excel(source,sheet_name='Location')
places=places[places['location_type'].eq('Community')].copy()
places=places.dropna(subset=['Latitude_y','Longitude_x'])
places=places.rename(columns={'LocationName_en':'nearest_locality_en','LocationName_ar':'nearest_locality_ar','Location_Pcode':'nearest_locality_pcode','admin1Name_en':'locality_governorate_en','admin1Name_ar':'locality_governorate_ar','admin2Name_en':'locality_district_en','admin2Name_ar':'locality_district_ar','admin3Name_en':'locality_subdistrict_en','admin3Name_ar':'locality_subdistrict_ar','Latitude_y':'place_lat','Longitude_x':'place_lon','LastUpdateDate':'place_last_update'})

def xyz(lon,lat):
    lo=np.radians(np.asarray(lon,dtype=float)); la=np.radians(np.asarray(lat,dtype=float))
    return np.column_stack((np.cos(la)*np.cos(lo),np.cos(la)*np.sin(lo),np.sin(la)))
places=places.reset_index(drop=True)
# Build one spatial index per governorate; prevents matching across governorate boundaries.
trees={}
for gov,g in places.groupby('locality_governorate_en'):
    trees[gov]=(cKDTree(xyz(g.place_lon,g.place_lat)),g.reset_index(drop=True))

def nearest(lon,lat,gov):
    tree,g=trees[gov]
    chord,idx=tree.query(xyz([lon],[lat]),k=1)
    row=g.iloc[int(idx[0])]
    km=float(2*np.arcsin(min(1.0,float(chord[0])/2))*6371.0088)
    return row,km

clusters=pd.read_csv(out/'syria_2024_25_cropland_contiguous_clusters.csv')
cells=pd.read_csv(out/'syria_2024_25_cropland_cluster_cells.csv')
records=[]
for _,c in clusters.iterrows():
    subset=cells[cells.cluster_id.eq(c.cluster_id)]
    if subset.empty: continue
    worst=subset.sort_values(['ndvi_anomaly','rainfall_anomaly_pct'],ascending=[True,True]).iloc[0]
    for kind,lon,lat in [('cluster_centroid',c.centroid_lon,c.centroid_lat),('worst_ndvi_cell',worst.longitude,worst.latitude)]:
        p,dist=nearest(lon,lat,c.governorate)
        records.append({'cluster_id':c.cluster_id,'governorate':c.governorate,'cluster_cells':int(c.cells),'cluster_area_km2_approx':float(c.area_km2_approx),'point_role':kind,'point_lon':float(lon),'point_lat':float(lat),'nearest_locality_en':p.nearest_locality_en,'nearest_locality_ar':p.nearest_locality_ar,'nearest_locality_pcode':p.nearest_locality_pcode,'nearest_district_en':p.locality_district_en,'nearest_district_ar':p.locality_district_ar,'nearest_subdistrict_en':p.locality_subdistrict_en,'nearest_subdistrict_ar':p.locality_subdistrict_ar,'locality_lon':float(p.place_lon),'locality_lat':float(p.place_lat),'distance_km':dist,'rain_anomaly_pct':float(worst.rainfall_anomaly_pct),'ndvi_anomaly':float(worst.ndvi_anomaly),'place_last_update':str(p.place_last_update),'source_location_type':'Community','match_scope':'same_governorate'})
res=pd.DataFrame(records)
res.to_csv(out/'syria_2024_25_cropland_cluster_nearest_localities.csv',index=False,encoding='utf-8-sig')
# Spatial outputs: two point layers, keeping both representative points distinct.
gdfs=[]
for role in ['cluster_centroid','worst_ndvi_cell']:
    d=res[res.point_role.eq(role)].copy()
    g=gpd.GeoDataFrame(d,geometry=gpd.points_from_xy(d.point_lon,d.point_lat),crs='EPSG:4326')
    gdfs.append((role,g))
gpkg=out/'syria_2024_25_cropland_nearest_localities.gpkg'
if gpkg.exists(): gpkg.unlink()
for i,(layer,g) in enumerate(gdfs): g.to_file(gpkg,layer=layer,driver='GPKG',index=False)
# Governorate summary for quick priority review.
summary=(res[res.point_role.eq('cluster_centroid')].groupby('governorate').agg(clusters=('cluster_id','count'),cells=('cluster_cells','sum'),median_nearest_km=('distance_km','median'),max_nearest_km=('distance_km','max')).reset_index().sort_values('cells',ascending=False))
summary.to_csv(out/'syria_2024_25_governorate_nearest_localities_summary.csv',index=False,encoding='utf-8-sig')
# Quality and provenance report
lines=['# ربط البؤر الزراعية بأقرب التجمعات السكانية','',f'- عدد البؤر المتصلة: {clusters.cluster_id.nunique()}',f'- نقاط التمثيل المنشأة: {len(res)} (مركز كل بؤرة + أشد خلية NDVI داخلها)',f'- مواقع Community المرجعية بعد فحص الإحداثيات: {len(places)}',f'- نطاق المطابقة: أقرب موقع داخل المحافظة نفسها لتجنب القفز إلى محافظة مجاورة.',f'- تاريخ بيانات المواقع: آخر تحديث مسجل في الملف 21/03/2019؛ يلزم التعامل معها كمرجع تاريخي.', '- المسافة هي خط مستقيم جغرافي وليست مسافة طريق.', '- أقرب تجمع لا يعني أن التجمع متضرر أو أن كامل البؤرة تقع ضمن حدوده.', '- أشد خلية اختيرت بأدنى شذوذ NDVI داخل البؤرة؛ لا تمثل قياساً ميدانياً للإنتاجية.', '', '## أكبر البؤر حسب عدد الخلايا مع أقرب تجمع إلى المركز','']
for _,r in res[res.point_role.eq('cluster_centroid')].sort_values('cluster_cells',ascending=False).head(15).iterrows():
    lines.append(f"- {r.governorate} / {r.cluster_id}: {r.cluster_cells} خلية؛ أقرب تجمع: {r.nearest_locality_en} ({r.nearest_locality_ar})، {r.distance_km:.1f} كم؛ أقرب ناحية: {r.nearest_subdistrict_en}.")
lines += ['', '## المصدر والترخيص','', 'OCHA Syria, Syrian Arab Republic: Populated Places / Humanitarian Locations (HDX), الملف SYR_humanitarian_loc_20200816.xlsx. ترخيص المصدر وفق سجل HDX: CC BY 3.0 IGO. تُذكر الجهة والمصدر وتاريخ تحديث البيانات عند إعادة الاستخدام.', '']
(out/'Syria_2024_25_Cropland_Locality_Matching_AR.md').write_text('\n'.join(lines),encoding='utf-8')
print('COMMUNITY_POINTS',len(places),'CLUSTERS',clusters.cluster_id.nunique(),'MATCHED_POINTS',len(res),'DISTANCE_MEDIAN_KM',round(res[res.point_role.eq('cluster_centroid')].distance_km.median(),2),'DISTANCE_MAX_KM',round(res[res.point_role.eq('cluster_centroid')].distance_km.max(),2))
print('\nTOP 15 CENTROIDS')
print(res[res.point_role.eq('cluster_centroid')].sort_values('cluster_cells',ascending=False)[['governorate','cluster_id','cluster_cells','nearest_locality_en','nearest_locality_ar','distance_km','nearest_subdistrict_en']].head(15).to_string(index=False))
print('\nDISTANCE BANDS')
print(pd.cut(res[res.point_role.eq('cluster_centroid')].distance_km,[0,5,10,20,50,100,10000],right=True).value_counts().sort_index().to_string())
print('\nOUTPUTS',out/'syria_2024_25_cropland_cluster_nearest_localities.csv',gpkg,out/'Syria_2024_25_Cropland_Locality_Matching_AR.md')
