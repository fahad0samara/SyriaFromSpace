from pathlib import Path
import pandas as pd, geopandas as gpd, folium
from folium import FeatureGroup, GeoJson, CircleMarker, PolyLine
from folium.plugins import Fullscreen, MiniMap, MeasureControl
r=pd.read_csv('outputs/reports/syria_2024_25_cluster_locality_crosscheck_OCHA_HOT.csv')
poly=gpd.read_file('outputs/reports/syria_2024_25_cropland_hotspots_HOT_OCHA_crosscheck.gpkg',layer='hotspot_polygons')
hot=gpd.read_file('outputs/reports/syria_2024_25_cropland_hotspots_HOT_OCHA_crosscheck.gpkg',layer='nearest_HOT_community')
worst=gpd.read_file('outputs/reports/syria_2024_25_cropland_hotspots_HOT_OCHA_crosscheck.gpkg',layer='worst_NDVI_cells')
foot_hot=gpd.read_file('outputs/reports/syria_2024_25_cropland_hotspots_HOT_OCHA_crosscheck.gpkg',layer='nearest_HOT_to_footprint')
foot_ocha=gpd.read_file('outputs/reports/syria_2024_25_cropland_hotspots_HOT_OCHA_crosscheck.gpkg',layer='nearest_OCHA_to_footprint')
m=folium.Map(location=[35.0,38.5],zoom_start=7,tiles='CartoDB positron',control_scale=True,prefer_canvas=True)
Fullscreen(position='topright').add_to(m); MiniMap(toggle_display=True).add_to(m); MeasureControl(position='topleft').add_to(m)
# Graduated hotspot polygons
fgp=FeatureGroup(name='Connected cropland hotspots',show=True)
mx=max(poly.cells.max(),1)
def style(feat):
 n=feat['properties'].get('cells',0); t=min(1,n/mx)
 return {'fillColor':'#d73027' if n>=50 else ('#fc8d59' if n>=10 else '#fee08b'),'color':'#8c2d04','weight':1 if n>=50 else .55,'fillOpacity':.58 if n>=10 else .4}
GeoJson(poly.to_json(),name='Hotspot polygons',style_function=style,tooltip=folium.GeoJsonTooltip(fields=['cluster_id','governorate','cells','HOT_2026_nearest_en','HOT_2026_distance_km','nearest_point_separation_km'],aliases=['Cluster','Governorate','Cells','Nearest HOT locality','Distance (km)','OCHA-HOT separation (km)'],localize=True,sticky=True)).add_to(fgp); fgp.add_to(m)
fgc=FeatureGroup(name='Hotspot centres',show=True)
for _,x in r.iterrows():
 color='#b2182b' if x.cluster_cells>=50 else '#ef8a62'
 popup=f"<b>{x.cluster_id}</b><br>Governorate: {x.governorate}<br>Cells: {x.cluster_cells}<br>Nearest HOT: {x.HOT_2026_nearest_en} ({x.HOT_2026_place_type})<br>HOT distance: {x.HOT_2026_distance_km:.2f} km<br>OCHA 2019: {x.OCHA_2019_nearest_en} ({x.OCHA_2019_distance_km:.2f} km)<br>Nearest source points separation: {x.nearest_point_separation_km:.2f} km<br>Admin2 agrees: {x.same_admin2}"
 CircleMarker([x.centroid_lat,x.centroid_lon],radius=max(4,min(9,3+x.cluster_cells**.25)),color=color,fill=True,fill_color=color,fill_opacity=.9,popup=folium.Popup(popup,max_width=320),tooltip=f"{x.governorate}: {x.cluster_cells} cells").add_to(fgc)
fgc.add_to(m)
fgh=FeatureGroup(name='Nearest HOT locality points',show=True)
for _,x in hot.iterrows():
 popup=f"<b>{x.HOT_2026_nearest_en}</b><br>{x.HOT_2026_nearest_ar}<br>Type: {x.HOT_2026_place_type}<br>OSM ID: {x.HOT_2026_osm_id}<br>Nearest hotspot centre: {x.HOT_2026_distance_km:.2f} km<br>Source: HOT / OpenStreetMap (ODbL)"
 CircleMarker([x.geometry.y,x.geometry.x],radius=3,color='#087e8b',fill=True,fill_color='#087e8b',fill_opacity=.9,popup=folium.Popup(popup,max_width=280),tooltip=x.HOT_2026_nearest_en).add_to(fgh)
fgh.add_to(m)
fgl=FeatureGroup(name='Links: hotspot centre to nearest locality',show=False)
for _,x in hot.iterrows():
 # HOT feature geometry stores matched locality; line from cluster centroid to the matched HOT point.
 c=r[r.cluster_id.eq(x.cluster_id)].iloc[0]
 PolyLine([(c.centroid_lat,c.centroid_lon),(x.geometry.y,x.geometry.x)],color='#087e8b',weight=1,opacity=.42).add_to(fgl)
fgl.add_to(m)
fgw=FeatureGroup(name='Worst NDVI cell in each cluster',show=False)
for _,x in worst.iterrows():
 CircleMarker([x.geometry.y,x.geometry.x],radius=3,color='#222222',fill=True,fill_color='#222222',fill_opacity=.9,tooltip=f"{x.cluster_id}: NDVI {x.ndvi_anomaly:.3f}").add_to(fgw)
fgw.add_to(m)
fgf=FeatureGroup(name='Nearest HOT locality to hotspot footprint',show=False)
for _,x in foot_hot.iterrows():
 popup=f"<b>{x.nearest_locality_en}</b><br>{x.nearest_locality_ar}<br>Distance to hotspot polygon: {x.distance_to_footprint_km:.2f} km<br>Point inside hotspot polygon: {x.inside_cluster_polygon}"
 CircleMarker([x.geometry.y,x.geometry.x],radius=4,color='#6a3d9a',fill=True,fill_color='#6a3d9a',fill_opacity=.9,popup=folium.Popup(popup,max_width=280),tooltip=f"{x.nearest_locality_en}: {x.distance_to_footprint_km:.1f} km to footprint").add_to(fgf)
fgf.add_to(m)
fgo=FeatureGroup(name='Nearest OCHA locality to hotspot footprint',show=False)
for _,x in foot_ocha.iterrows():
 popup=f"<b>{x.nearest_locality_en}</b><br>{x.nearest_locality_ar}<br>Distance to hotspot polygon: {x.distance_to_footprint_km:.2f} km<br>Point inside hotspot polygon: {x.inside_cluster_polygon}"
 CircleMarker([x.geometry.y,x.geometry.x],radius=3,color='#e66101',fill=True,fill_color='#e66101',fill_opacity=.85,popup=folium.Popup(popup,max_width=280),tooltip=f"OCHA: {x.nearest_locality_en}").add_to(fgo)
fgo.add_to(m)
folium.LayerControl(collapsed=False).add_to(m)
legend='''<div style="position:fixed;bottom:28px;left:28px;z-index:9999;background:white;padding:10px 12px;border:1px solid #999;border-radius:4px;font-size:12px;line-height:1.6"><b>Syria 2024–25</b><br><span style="color:#d73027">&#9632;</span> Large hotspot (50+ cells)<br><span style="color:#fc8d59">&#9632;</span> Medium hotspot (10–49)<br><span style="color:#fee08b">&#9632;</span> Small hotspot (1–9)<br><span style="color:#b2182b">&#9679;</span> Cluster centre<br><span style="color:#087e8b">&#9679;</span> Nearest HOT locality<br><small>Nearest place ≠ confirmed damage.<br>HOT/OSM data: ODbL attribution.</small></div>'''
m.get_root().html.add_child(folium.Element(legend))
m.fit_bounds([[32.2,35.3],[37.6,42.7]])
path=Path('outputs/maps'); path.mkdir(parents=True,exist_ok=True)
out=path/'syria_2024_25_cropland_hotspots_localities_interactive.html'
m.save(str(out))
print('INTERACTIVE_MAP',out,'BYTES',out.stat().st_size,'CLUSTERS',len(r),'HOT_POINTS',len(hot),'POLYGONS',len(poly))
