import os, json
import geopandas as gpd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

base='outputs/reports/syria_2024_25_cropland_hotspots_HOT_OCHA_crosscheck.gpkg'
clusters=gpd.read_file(base,layer='hotspot_polygons')
sett=gpd.read_file(base,layer='nearest_HOT_to_footprint')
admin=gpd.read_file('data/external/hdx_cod_ab_syr/syr_admin1.geojson')
if admin.crs is None: admin=admin.set_crs(4326)
clusters=clusters.to_crs(4326); sett=sett.to_crs(4326); admin=admin.to_crs(4326)
# map in local projected CRS for visual geometry, keep source unchanged
crs='EPSG:32637'
c=clusters.to_crs(crs); a=admin.to_crs(crs); s=sett.to_crs(crs)
fig,ax=plt.subplots(figsize=(12,13))
a.boundary.plot(ax=ax,color='#59636e',linewidth=.65,zorder=1)
c.plot(ax=ax,column='median_ndvi_anomaly',cmap='YlOrRd',vmin=-.12,vmax=0.0,linewidth=.18,edgecolor='#5b2d16',alpha=.88,legend=False,zorder=3)
# Highlight three Sentinel-2 validation footprints
ids=['Al-Hasakeh_C017','Aleppo_C002','Hama_C003']
hi=c[c.cluster_id.isin(ids)]
hi.boundary.plot(ax=ax,color='#111111',linewidth=1.5,zorder=5)
ss=s[s.cluster_id.isin(ids)]
ss.plot(ax=ax,color='#1261a0',markersize=30,edgecolor='white',linewidth=.6,zorder=6)
labels={'Al-Hasakeh_C017':'Al-Hasakeh C017\nUmm `Adam','Aleppo_C002':'Aleppo C002\nDeir Qaq','Hama_C003':'Hama C003\nBeweida'}
for _,r in ss.iterrows():
 x,y=r.geometry.x,r.geometry.y
 ax.annotate(labels.get(r.cluster_id,r.cluster_id),(x,y),xytext=(8,7),textcoords='offset points',fontsize=8,color='#111111',bbox=dict(boxstyle='round,pad=.25',fc='white',ec='#555555',alpha=.92),zorder=8)
# colorbar
sm=plt.cm.ScalarMappable(cmap='YlOrRd',norm=plt.Normalize(-.12,0)); sm.set_array([])
cb=fig.colorbar(sm,ax=ax,fraction=.035,pad=.02,shrink=.72); cb.set_label('Median NDVI anomaly (2024–25 vs 23-season baseline)',fontsize=9)
legend=[Patch(facecolor='#f2a15c',edgecolor='#5b2d16',label='Connected agricultural hotspot (107 total)'),Line2D([0],[0],color='#111111',lw=1.6,label='Sentinel-2 checked footprint (3)'),Line2D([0],[0],marker='o',color='w',markerfacecolor='#1261a0',markeredgecolor='white',markersize=8,label='Nearest HOT populated place')]
ax.legend(handles=legend,loc='lower left',frameon=True,fontsize=8)
ax.set_title('Syria | 2024–25 connected cropland rainfall–NDVI hotspots\nThree largest footprints checked independently with Sentinel-2 L2A',fontsize=13,pad=14)
ax.set_xlabel(''); ax.set_ylabel(''); ax.set_axis_off()
ax.set_xlim(a.total_bounds[0]-25000,a.total_bounds[2]+25000); ax.set_ylim(a.total_bounds[1]-25000,a.total_bounds[3]+25000)
fig.text(.02,.015,'Hotspots: CHIRPS v3 + MODIS NDVI + WorldCover 2021 | Localities: HOT/OSM (ODbL)\nSentinel-2 check compares two seasons only; NDVI change is not crop-yield loss or causal proof.',fontsize=8,color='#333333')
out='outputs/figures/syria_2024_25_national_cropland_hotspots_sentinel2_validated.png'
os.makedirs(os.path.dirname(out),exist_ok=True); fig.savefig(out,dpi=220,bbox_inches='tight'); plt.close(fig)
print('MAP',os.path.abspath(out))
for cid in ids:
 r=clusters[clusters.cluster_id==cid].iloc[0]; q=sett[sett.cluster_id==cid].iloc[0]
 print(json.dumps({'cluster':cid,'cells':int(r.cells),'rain_anomaly_pct':float(r.median_rain_anomaly_pct),'ndvi_anomaly_baseline':float(r.median_ndvi_anomaly),'nearest_HOT':str(q.nearest_locality_en),'distance_to_footprint_km':float(q.distance_to_footprint_km),'inside':bool(q.inside_cluster_polygon)},ensure_ascii=True))
