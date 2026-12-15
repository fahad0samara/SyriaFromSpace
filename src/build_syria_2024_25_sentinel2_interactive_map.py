from pathlib import Path
import geopandas as gpd, folium
from folium import FeatureGroup, GeoJson, CircleMarker, PolyLine
from folium.plugins import Fullscreen, MiniMap, MeasureControl
src=Path('outputs/reports/syria_2024_25_cropland_hotspots_Sentinel2_HOT_OCHA.gpkg')
poly=gpd.read_file(src,layer='hotspot_polygons')
cent=gpd.read_file(src,layer='cluster_centroids')
hot=gpd.read_file(src,layer='nearest_HOT_community')
worst=gpd.read_file(src,layer='worst_NDVI_cells')
foot_hot=gpd.read_file(src,layer='nearest_HOT_to_footprint')
foot_ocha=gpd.read_file(src,layer='nearest_OCHA_to_footprint')
m=folium.Map(location=[35.0,38.5],zoom_start=7,tiles='CartoDB positron',control_scale=True,prefer_canvas=True)
Fullscreen(position='topright').add_to(m); MiniMap(toggle_display=True).add_to(m); MeasureControl(position='topleft').add_to(m)
# Each polygon carries rain/NDVI, nearest named locality and (where available) Sentinel-2 fields.
def style(f):
 p=f['properties']; n=p.get('cells') or 0
 return {'fillColor':'#762a83' if p.get('sentinel2_checked') else ('#d73027' if n>=50 else '#fc8d59' if n>=10 else '#fee08b'),'color':'#542788' if p.get('sentinel2_checked') else '#8c2d04','weight':1.4 if p.get('sentinel2_checked') else .65,'fillOpacity':.68 if p.get('sentinel2_checked') else .48}
fields=['cluster_id','governorate','cells','median_rain_anomaly_pct','median_ndvi_anomaly','HOT_2026_nearest_en','HOT_2026_distance_km','sentinel2_checked','s2_median_delta','s2_spring_median_delta','s2_pct_below_m002']
alias=['Cluster ID | معرّف البؤرة','Governorate | المحافظة','Grid cells | عدد الخلايا','Median rainfall anomaly (%) | وسيط شذوذ المطر','Median historical NDVI anomaly | شذوذ NDVI التاريخي','Nearest HOT locality | أقرب تجمع سكاني','HOT distance to centre (km) | المسافة عن المركز (كم)','Sentinel-2 checked | فحص Sentinel-2','S2 median delta (2024-25 vs 2023-24) | فرق وسيط NDVI الموسمي','S2 spring median delta | فرق NDVI الربيعي','S2 pixels below -0.02 (%) | نسبة بكسلات الربيع المنخفضة']
fg=FeatureGroup(name='Connected cropland hotspots (107) - click for details',show=True)
GeoJson(poly.to_json(),name='مضلعات البؤر الزراعية | Hotspot polygons',style_function=style,tooltip=folium.GeoJsonTooltip(fields=['cluster_id','governorate','cells','sentinel2_checked'],aliases=['Cluster | البؤرة','Governorate | المحافظة','Cells | الخلايا','S2 checked | تحقق Sentinel-2'],sticky=True),popup=folium.GeoJsonPopup(fields=fields,aliases=alias,labels=True,localize=True,style='font-size:12px;')).add_to(fg)
fg.add_to(m)
# Centroids with footprint-level nearest settlement match
fc=FeatureGroup(name='Hotspot centres',show=True)
for _,x in cent.iterrows():
 name=x.get('HOT_2026_nearest_en','—'); dist=x.get('HOT_2026_distance_km')
 pop=(f"<b>{x.cluster_id}</b><br>Governorate: {x.governorate}<br>Cells: {int(x.cluster_cells)}<br>Approx. grid area: {x.cluster_area_km2_approx:.0f} km²<br>Median rain anomaly: {x.rain_anomaly_pct:.1f}%<br>Median NDVI anomaly: {x.ndvi_anomaly:.3f}<br>Nearest HOT: {name}<br>HOT centre distance: {dist:.2f} km<br>HOT/OSM (ODbL)")
 CircleMarker([x.centroid_lat,x.centroid_lon],radius=max(4,min(10,3+x.cluster_cells**.25)),color='#222',weight=1,fill=True,fill_color='#f7f7f7',fill_opacity=.9,popup=folium.Popup(pop,max_width=340),tooltip=f'{x.governorate} — {x.cluster_cells} cells').add_to(fc)
fc.add_to(m)
fh=FeatureGroup(name='Nearest HOT populated places (centre match)',show=False)
for _,x in hot.iterrows():
 CircleMarker([x.geometry.y,x.geometry.x],radius=3,color='#087e8b',fill=True,fill_color='#087e8b',fill_opacity=.9,tooltip=str(x.get('HOT_2026_nearest_en','HOT locality')),popup=f"{x.get('HOT_2026_nearest_en','')}<br>{x.get('HOT_2026_nearest_ar','')}<br>HOT / OpenStreetMap — ODbL").add_to(fh)
fh.add_to(m)
fl=FeatureGroup(name='HOT localities nearest to hotspot footprints',show=False)
for _,x in foot_hot.iterrows():
 d=x.get('distance_to_footprint_km'); inside=x.get('inside_cluster_polygon')
 nm=x.get('nearest_locality_en','')
 CircleMarker([x.geometry.y,x.geometry.x],radius=4,color='#6a3d9a',fill=True,fill_color='#6a3d9a',fill_opacity=.9,tooltip=f'{nm}: {d:.1f} km to footprint',popup=f"<b>{nm}</b><br>{x.get('nearest_locality_ar','')}<br>Distance to polygon: {d:.2f} km<br>Point inside polygon: {inside}<br>HOT / OSM (ODbL)").add_to(fl)
fl.add_to(m)
fo=FeatureGroup(name='OCHA localities nearest to hotspot footprints',show=False)
for _,x in foot_ocha.iterrows():
 d=x.get('distance_to_footprint_km'); nm=x.get('nearest_locality_en','')
 CircleMarker([x.geometry.y,x.geometry.x],radius=3,color='#e66101',fill=True,fill_color='#e66101',fill_opacity=.85,tooltip=f'OCHA: {nm}',popup=f"<b>{nm}</b><br>{x.get('nearest_locality_ar','')}<br>Distance to polygon: {d:.2f} km<br>OCHA locality cross-check").add_to(fo)
fo.add_to(m)
fw=FeatureGroup(name='Lowest NDVI cell per hotspot',show=False)
for _,x in worst.iterrows():
 CircleMarker([x.geometry.y,x.geometry.x],radius=3,color='#111',fill=True,fill_color='#111',fill_opacity=.9,tooltip=f"{x.cluster_id}: NDVI anomaly {x.ndvi_anomaly:.3f}").add_to(fw)
fw.add_to(m)
# Connect cluster centre to nearest HOT centre-match point
fln=FeatureGroup(name='Links: cluster centre to nearest HOT locality',show=False)
for _,x in hot.iterrows():
 c=cent[cent.cluster_id.eq(x.cluster_id)]
 if len(c):
  y=c.iloc[0]; PolyLine([(y.centroid_lat,y.centroid_lon),(x.geometry.y,x.geometry.x)],color='#087e8b',weight=1,opacity=.4).add_to(fln)
fln.add_to(m)
folium.LayerControl(collapsed=False).add_to(m)
# Bilingual map header and compact interaction guidance
m.get_root().html.add_child(folium.Element('''<div style="position:fixed;top:12px;left:50%;transform:translateX(-50%);z-index:9998;background:rgba(255,255,255,.94);padding:8px 14px;border:1px solid #bbb;border-radius:6px;text-align:center;font:13px/1.5 Arial;box-shadow:0 1px 5px #aaa"><b>رصد البؤر الزراعية في سوريا | Syria Cropland Hotspots</b><br><span style="font-size:11px">2024–2025 · انقر على أي بؤرة لعرض التفاصيل | Click a hotspot for details</span></div>'''))
legend='''<div style="position:fixed;bottom:25px;left:25px;z-index:9999;background:white;padding:10px 12px;border:1px solid #999;border-radius:4px;font-size:12px;line-height:1.55"><b>سوريا | البؤر الزراعية 2024–2025<br>Syria | Cropland hotspots</b><br><span style="color:#762a83">■</span> تحقق Sentinel-2 (3 فقط) | S2 checked (3 only)<br><span style="color:#d73027">■</span> كبيرة (50+ خلية) | Large<br><span style="color:#fc8d59">■</span> متوسطة (10–49) | Medium<br><span style="color:#fee08b">■</span> صغيرة (1–9) | Small<br><small>NDVI يقيس الاخضرار وليس الغلة أو الضرر المؤكد.<br>NDVI measures greenness, not yield or confirmed damage.<br>مقارنة Sentinel-2 بين موسمين فقط ولا تثبت السببية.<br>Sentinel-2 compares two seasons only; no causality established.<br>بيانات HOT/OSM مرخصة وفق ODbL مع الإسناد.<br>HOT/OSM populated places: ODbL attribution.</small></div>'''
m.get_root().html.add_child(folium.Element(legend))
m.fit_bounds([[32.2,35.3],[37.6,42.7]])
out=Path('outputs/maps/syria_2024_25_cropland_hotspots_sentinel2_interactive.html'); out.parent.mkdir(parents=True,exist_ok=True); m.save(str(out))
# lightweight integrity checks on generated HTML and source data
s=out.read_text(encoding='utf-8')
assert len(poly)==107 and len(cent)==107 and len(foot_hot)==107 and len(foot_ocha)==107
assert int(poly.sentinel2_checked.fillna(False).sum())==3
assert s.count('Al-Hasakeh_C017')>=1 and s.count('Aleppo_C002')>=1 and s.count('Hama_C003')>=1
print('MAP_OK',out,'BYTES',out.stat().st_size,'POLYGONS',len(poly),'S2_CHECKED',int(poly.sentinel2_checked.fillna(False).sum()),'CENTROIDS',len(cent),'HOT_FOOTPRINT',len(foot_hot),'OCHA_FOOTPRINT',len(foot_ocha))
