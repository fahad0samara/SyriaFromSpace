from pathlib import Path
import geopandas as gpd, json, math
root=Path('.')
gpkg=root/'outputs/reports/syria_2024_25_cropland_hotspots_Sentinel2_HOT_OCHA.gpkg'
poly=gpd.read_file(gpkg,layer='hotspot_polygons').to_crs(4326)
cent=gpd.read_file(gpkg,layer='cluster_centroids').to_crs(4326)
foot=gpd.read_file(gpkg,layer='nearest_HOT_to_footprint').to_crs(4326)
cent_idx=cent.set_index('cluster_id'); foot_idx=foot.set_index('cluster_id')
features=[]
for _,r in poly.iterrows():
 cid=str(r.cluster_id); c=cent_idx.loc[cid]; f=foot_idx.loc[cid]
 def num(v):
  try:
   x=float(v); return x if math.isfinite(x) else None
  except: return None
 geom=json.loads(gpd.GeoSeries([r.geometry],crs=4326).to_json())['features'][0]['geometry']
 props={'cluster_id':cid,'governorate':str(r.governorate),'cells':int(r.cells),'rain_anomaly_pct':num(r.median_rain_anomaly_pct),'ndvi_anomaly':num(r.median_ndvi_anomaly),'centroid':[num(c.centroid_lon),num(c.centroid_lat)],'approx_area_km2':num(c.cluster_area_km2_approx),'hot_locality_en':str(f.nearest_locality_en),'hot_locality_ar':str(f.nearest_locality_ar),'hot_distance_km':num(f.distance_to_footprint_km),'hot_inside':bool(f.inside_cluster_polygon),'sentinel2_checked':bool(r.sentinel2_checked),'s2_valid_pixels':int(r.s2_valid_pixels) if num(r.s2_valid_pixels) is not None else None,'s2_median_delta':num(r.s2_median_delta),'s2_q25_delta':num(r.s2_q25_delta),'s2_q75_delta':num(r.s2_q75_delta),'s2_pct_below_m002':num(r.s2_pct_below_m002),'s2_spring_median_delta':num(r.s2_spring_median_delta),'s2_spring_pct_below_m002':num(r.s2_spring_pct_below_m002)}
 features.append({'type':'Feature','geometry':geom,'properties':props})
by={}
for f in features:
 p=f['properties']; g=by.setdefault(p['governorate'],{'governorate':p['governorate'],'clusters':0,'cells':0,'rain':[],'ndvi':[],'s2_checked':0,'largest_cluster':0})
 g['clusters']+=1; g['cells']+=p['cells']; g['s2_checked']+=int(p['sentinel2_checked']); g['largest_cluster']=max(g['largest_cluster'],p['cells'])
 if p['rain_anomaly_pct'] is not None:g['rain'].append(p['rain_anomaly_pct'])
 if p['ndvi_anomaly'] is not None:g['ndvi'].append(p['ndvi_anomaly'])
summary=[]
for g in by.values():
 for key,src in [('median_rain_anomaly_pct','rain'),('median_ndvi_anomaly','ndvi')]:
  a=sorted(g.pop(src)); n=len(a); g[key]=(a[n//2] if n%2 else (a[n//2-1]+a[n//2])/2) if n else None
 summary.append(g)
summary.sort(key=lambda x:x['cells'],reverse=True)
out=Path('web/assets/cropland_hotspots_2024_25.geojson'); out.parent.mkdir(parents=True,exist_ok=True)
out.write_text(json.dumps({'type':'FeatureCollection','features':features,'governorates':summary,'metadata':{'season':'2024-25','cluster_count':len(features),'sentinel2_checked':sum(f['properties']['sentinel2_checked'] for f in features),'grid_resolution_degrees':0.05,'hot_source':'HOT/OSM ODbL','sentinel2_comparison':'2024-25 vs 2023-24; only three selected full polygons'}},ensure_ascii=False,separators=(',',':')),encoding='utf-8')
print('DATA_READY',out,'bytes',out.stat().st_size,'clusters',len(features),'governorates',len(summary),'s2',sum(f['properties']['sentinel2_checked'] for f in features))
for x in summary[:5]:print(x['governorate'],x['clusters'],x['cells'],x['s2_checked'])
