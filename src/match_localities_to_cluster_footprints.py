from pathlib import Path
import pandas as pd, geopandas as gpd
from shapely.ops import nearest_points
# Polygon-based locality proximity: distance to cluster footprint, not its centroid.
poly=gpd.read_file('outputs/reports/syria_2024_25_cropland_hotspots_HOT_OCHA_crosscheck.gpkg',layer='hotspot_polygons')
hot=gpd.read_file('data/external/hotosm_syria_populated_places_2026/populated_places.gpkg')
hot=hot[(hot.geometry.geom_type=='Point') & hot.name.notna() & hot.adm1_name.notna() & hot.place.isin(['city','town','village','hamlet'])].copy()
o=pd.read_excel('data/external/hdx_syria_populated_places/syr_humanitarian_locations_20200816.xlsx',sheet_name='Location')
o=o[o.location_type.eq('Community')].dropna(subset=['Latitude_y','Longitude_x']).copy()
o=gpd.GeoDataFrame(o,geometry=gpd.points_from_xy(o.Longitude_x,o.Latitude_y),crs='EPSG:4326')
# EPSG:6933 for consistent approximate metre distances; preserve original WGS84 coordinates.
poly_m=poly.to_crs('EPSG:6933'); hot_m=hot.to_crs('EPSG:6933'); o_m=o.to_crs('EPSG:6933')
rows=[]
for _,p in poly_m.iterrows():
 gov=p.governorate
 for label,pts,namecol,arcol,idcol,typecol in [
  ('HOT_2026',hot_m[hot_m.adm1_name.eq(gov)],'name_en','name_ar','id','place'),
  ('OCHA_2019',o_m[o_m.admin1Name_en.eq(gov)],'LocationName_en','LocationName_ar','Location_Pcode','location_type')]:
  if pts.empty: continue
  inside_mask=pts.geometry.intersects(p.geometry)
  if inside_mask.any():
   candidates=pts[inside_mask]
   distances=candidates.geometry.distance(p.geometry.centroid)
   idx=distances.idxmin(); q=candidates.loc[idx]; dist=0.0; inside=True
  else:
   distances=pts.geometry.distance(p.geometry)
   idx=distances.idxmin(); q=pts.loc[idx]; dist=float(distances.loc[idx]/1000); inside=False
  name_en=q.get(namecol)
  if pd.isna(name_en) and label=='HOT_2026': name_en=q.get('name_latin')
  if pd.isna(name_en): name_en=q.get('name')
  name_ar=q.get(arcol)
  if pd.isna(name_ar): name_ar=q.get('name')
  rows.append({'cluster_id':p.cluster_id,'governorate':gov,'cluster_cells':int(p.cells),'source':label,'nearest_name_en':name_en,'nearest_name_ar':name_ar,'source_place_id':q.get(idcol),'place_type':q.get(typecol),'distance_to_cluster_footprint_km':dist,'point_inside_cluster_polygon':inside,'locality_lon':gpd.GeoSeries([q.geometry],crs='EPSG:6933').to_crs('EPSG:4326').iloc[0].x,'locality_lat':gpd.GeoSeries([q.geometry],crs='EPSG:6933').to_crs('EPSG:4326').iloc[0].y,'cluster_area_km2_approx':float(p.geometry.area/1e6)})
r=pd.DataFrame(rows)
out=Path('outputs/reports'); r.to_csv(out/'syria_2024_25_cluster_footprint_nearest_localities.csv',index=False,encoding='utf-8-sig')
# Combined source summary: HOT vs OCHA nearest to each footprint
wide=r.pivot(index=['cluster_id','governorate','cluster_cells','cluster_area_km2_approx'],columns='source',values=['nearest_name_en','nearest_name_ar','distance_to_cluster_footprint_km','point_inside_cluster_polygon','locality_lon','locality_lat']).reset_index()
wide.columns=['_'.join([str(z) for z in col if str(z)!='']) if isinstance(col,tuple) else col for col in wide.columns]
wide.to_csv(out/'syria_2024_25_cluster_footprint_nearest_localities_comparison.csv',index=False,encoding='utf-8-sig')
print('CLUSTERS',poly.cluster_id.nunique(),'ROWS',len(r))
for src in ['HOT_2026','OCHA_2019']:
 d=r[r.source.eq(src)]
 print(src,'inside',int(d.point_inside_cluster_polygon.sum()),'of',len(d),'median_km',round(d.distance_to_cluster_footprint_km.median(),3),'max_km',round(d.distance_to_cluster_footprint_km.max(),2),'within5km',int((d.distance_to_cluster_footprint_km<=5).sum()))
print('TOP CLUSTER FOOTPRINT MATCHES')
print(r[r.source.eq('HOT_2026')].sort_values('cluster_cells',ascending=False)[['governorate','cluster_id','cluster_cells','nearest_name_en','place_type','distance_to_cluster_footprint_km','point_inside_cluster_polygon']].head(20).to_string(index=False))
print('OUTPUT',out/'syria_2024_25_cluster_footprint_nearest_localities_comparison.csv')
