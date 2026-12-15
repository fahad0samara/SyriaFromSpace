from pathlib import Path
import numpy as np, pandas as pd, geopandas as gpd
from scipy.spatial import cKDTree
R=6371.0088

def xyz(lon,lat):
 lo=np.radians(np.asarray(lon,dtype=float)); la=np.radians(np.asarray(lat,dtype=float))
 return np.column_stack((np.cos(la)*np.cos(lo),np.cos(la)*np.sin(lo),np.sin(la)))
def nearest_index(df,lon,lat):
 tree=cKDTree(xyz(df.lon,df.lat)); chord,idx=tree.query(xyz([lon],[lat]),k=1)
 return df.iloc[int(idx[0])],float(2*np.arcsin(min(1,float(chord[0])/2))*R)
cent=pd.read_csv('outputs/reports/syria_2024_25_cropland_cluster_nearest_localities.csv')
cent=cent[cent.point_role.eq('cluster_centroid')].copy()
o=pd.read_excel('data/external/hdx_syria_populated_places/syr_humanitarian_locations_20200816.xlsx',sheet_name='Location')
o=o[o.location_type.eq('Community')].dropna(subset=['Latitude_y','Longitude_x']).copy()
h=gpd.read_file('data/external/hotosm_syria_populated_places_2026/populated_places.gpkg')
h=h[(h.geometry.geom_type=='Point') & h.name.notna() & h.adm1_name.notna() & h.place.isin(['city','town','village','hamlet'])].copy()
h['lon']=h.geometry.x; h['lat']=h.geometry.y
# group spatial indexes by governorate, preserve source names and tags
og={}; hg={}
for gov,g in o.groupby('admin1Name_en'):
 q=g.rename(columns={'Longitude_x':'lon','Latitude_y':'lat','LocationName_en':'name_en','LocationName_ar':'name_ar','Location_Pcode':'source_id','admin2Name_en':'district_en','admin3Name_en':'subdistrict_en'}).reset_index(drop=True)
 og[gov]=q
for gov,g in h.groupby('adm1_name'):
 hg[gov]=g.reset_index(drop=True)
rows=[]
for _,c in cent.iterrows():
 gov=c.governorate
 if gov not in og or gov not in hg: continue
 op,od=nearest_index(og[gov],c.point_lon,c.point_lat)
 hp,hd=nearest_index(hg[gov],c.point_lon,c.point_lat)
 sep=float(2*np.arcsin(min(1,float(np.linalg.norm(xyz([op.lon],[op.lat])[0]-xyz([hp.lon],[hp.lat])[0]))/2))*R)
 rows.append({'cluster_id':c.cluster_id,'governorate':gov,'cluster_cells':int(c.cluster_cells),'cluster_area_km2_approx':float(c.cluster_area_km2_approx),'centroid_lon':c.point_lon,'centroid_lat':c.point_lat,'OCHA_2019_nearest_en':op.name_en,'OCHA_2019_nearest_ar':op.name_ar,'OCHA_2019_distance_km':od,'OCHA_2019_pcode':op.source_id,'HOT_2026_nearest_en':hp.get('name_en'),'HOT_2026_nearest_ar':hp.get('name_ar'),'HOT_2026_place_type':hp.get('place'),'HOT_2026_osm_id':hp.get('id'),'HOT_2026_distance_km':hd,'nearest_point_separation_km':sep,'same_ascii_name':str(op.name_en).strip().casefold()==str(hp.get('name_en')).strip().casefold(),'same_arabic_name':str(op.name_ar).strip()==str(hp.get('name_ar')).strip(),'same_admin2':str(op.district_en).strip().casefold()==str(hp.get('adm2_name')).strip().casefold(),'rain_anomaly_pct':float(c.rain_anomaly_pct) if 'rain_anomaly_pct' in c else np.nan,'ndvi_anomaly':float(c.ndvi_anomaly) if 'ndvi_anomaly' in c else np.nan})
r=pd.DataFrame(rows)
out=Path('outputs/reports'); r.to_csv(out/'syria_2024_25_cluster_locality_crosscheck_OCHA_HOT.csv',index=False,encoding='utf-8-sig')
# Stats for distance/name/admin consistency
print('HOT_NAMED_POINT_RECORDS',len(h),'OCHA_RECORDS',len(o),'CLUSTERS',len(r))
print('OCHA_HOT_NEAREST_NAMES_EQUAL',int(r.same_ascii_name.sum()),'/',len(r),'ARABIC_EQUAL',int(r.same_arabic_name.sum()),'ADMIN2_EQUAL',int(r.same_admin2.sum()))
print('NEAREST_LOCATION_SEPARATION_MEDIAN_KM',round(r.nearest_point_separation_km.median(),2),'MAX',round(r.nearest_point_separation_km.max(),2))
print('HOT_DISTANCE_MEDIAN',round(r.HOT_2026_distance_km.median(),2),'OCHA_DISTANCE_MEDIAN',round(r.OCHA_2019_distance_km.median(),2))
print('TOP CLUSTERS')
print(r.sort_values('cluster_cells',ascending=False)[['governorate','cluster_id','cluster_cells','OCHA_2019_nearest_en','HOT_2026_nearest_en','HOT_2026_place_type','OCHA_2019_distance_km','HOT_2026_distance_km','same_ascii_name','same_admin2']].head(20).to_string(index=False))
print('OUTPUT',out/'syria_2024_25_cluster_locality_crosscheck_OCHA_HOT.csv')
