import pandas as pd, geopandas as gpd, numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from pathlib import Path
from shapely.geometry import box
root=Path('.'); rep=root/'outputs/reports'; figdir=root/'outputs/figures'
cl=pd.read_csv(rep/'syria_2024_25_cropland_contiguous_clusters.csv')
cells=pd.read_csv(rep/'syria_2024_25_cropland_cluster_cells.csv')
allcells=pd.read_csv(rep/'syria_2024_25_cell_rain_ndvi_worldcover.csv')
bounds=gpd.read_file(root/'data/external/hdx_cod_ab_syr/syr_admin1.geojson')
print('BOUNDARY_COLS',bounds.columns.tolist())
# Build cell polygons on the native 0.05-degree grid.
polys=[box(r.longitude-.025,r.latitude-.025,r.longitude+.025,r.latitude+.025) for r in cells.itertuples()]
gdf=gpd.GeoDataFrame(cells.copy(),geometry=polys,crs='EPSG:4326')
# Per-cluster spatial footprint diagnostics.
rows=[]
for cid,g in cells.groupby('cluster_id'):
    xspan=g.longitude.max()-g.longitude.min()+.05; yspan=g.latitude.max()-g.latitude.min()+.05
    rows.append({'cluster_id':cid,'governorate':g.governorate.iloc[0],'cells':len(g),'west_lon':g.longitude.min()-.025,'east_lon':g.longitude.max()+.025,'south_lat':g.latitude.min()-.025,'north_lat':g.latitude.max()+.025,'bbox_width_km_approx':xspan*111.32*np.cos(np.deg2rad(g.latitude.mean())),'bbox_height_km_approx':yspan*111.32,'median_rain_anomaly_pct':g.rainfall_anomaly_pct.median(),'median_ndvi_anomaly':g.ndvi_anomaly.median()})
foot=pd.DataFrame(rows).merge(cl[['cluster_id','size_rank','area_km2_approx']],on='cluster_id',how='left')
foot=foot.sort_values('cells',ascending=False)
foot.to_csv(rep/'syria_2024_25_cropland_cluster_footprints.csv',index=False)
# Focused maps: all valid cropland cells faint, joint hotspots coloured by cluster ID.
fig,axs=plt.subplots(1,2,figsize=(15,9))
for ax,gov,title in zip(axs,['Al-Hasakeh','Aleppo'],['Al-Hasakeh | agricultural hotspots','Aleppo | agricultural hotspots']):
    b=bounds[bounds.iloc[:,0].astype(str).str.contains(gov,case=False,regex=False)]
    if len(b)==0:
        # Try matching any attribute values.
        b=bounds[bounds.astype(str).apply(lambda col: col.str.contains(gov,case=False,regex=False)).any(axis=1)]
    if len(b): b.boundary.plot(ax=ax,color='#303030',linewidth=1.1,zorder=3)
    gg=gdf[gdf.governorate.eq(gov)]
    if len(gg):
        gg.plot(ax=ax,column='rainfall_anomaly_pct',cmap='YlOrRd',edgecolor='white',linewidth=.12,legend=True,legend_kwds={'label':'Rainfall anomaly (%)','shrink':.55},zorder=2)
        top=cl[(cl.governorate.eq(gov)) & (cl.cells.ge(20))]
        for r in top.itertuples():
            ax.scatter(r.centroid_lon,r.centroid_lat,s=25+min(r.cells,500)/4,facecolors='none',edgecolors='#111111',linewidths=1.2,zorder=5)
            ax.annotate(f'{r.cluster_id.split("_")[-1]} ({r.cells})',(r.centroid_lon,r.centroid_lat),xytext=(4,4),textcoords='offset points',fontsize=8,zorder=6)
        ax.set_xlim(gg.total_bounds[0]-.2,gg.total_bounds[2]+.2); ax.set_ylim(gg.total_bounds[1]-.2,gg.total_bounds[3]+.2)
    ax.set_title(title,fontsize=13); ax.set_xlabel('Longitude'); ax.set_ylabel('Latitude'); ax.grid(alpha=.18); ax.set_aspect('equal')
fig.suptitle('Syria | Cropland rainfall deficit + observed NDVI decline | 2024–2025',fontsize=15)
fig.tight_layout()
fig.savefig(figdir/'syria_2024_25_hasakeh_aleppo_cropland_hotspots_detail.png',dpi=220,bbox_inches='tight'); plt.close(fig)
# Write focused regional brief.
with open(rep/'Syria_2024_25_Hasakeh_Aleppo_Detail_AR.md','w',encoding='utf-8') as f:
    f.write('# تفصيل البؤر الزراعية: الحسكة وحلب | 2024–2025\n\n')
    f.write('## الحسكة\n\n')
    for r in cl[cl.governorate.eq('Al-Hasakeh')].head(5).itertuples(): f.write(f'- {r.cluster_id}: {r.cells} خلية؛ شذوذ المطر الوسيط {r.median_rain_anomaly_pct:.1f}%؛ شذوذ NDVI الوسيط {r.median_ndvi_anomaly:.3f}.\n')
    f.write('\n## حلب\n\n')
    for r in cl[cl.governorate.eq('Aleppo')].head(5).itertuples(): f.write(f'- {r.cluster_id}: {r.cells} خلية؛ شذوذ المطر الوسيط {r.median_rain_anomaly_pct:.1f}%؛ شذوذ NDVI الوسيط {r.median_ndvi_anomaly:.3f}.\n')
    f.write('\n## تفسير مكاني\n\nالبؤرة المتصلة قد تكون طويلة أو متعرجة؛ لذلك لا تعني مساحة مستطيل الإحاطة مساحة متأثرة. خريطة التفصيل تعرض خلايا الشبكة نفسها، وتسميات الدوائر لأكبر المجموعات فقط. الإحداثيات حدود شبكية تقريبية وليست حدود حقول.\n')
print('TOP_FOOTPRINTS')
print(foot.head(10).to_string(index=False))
print('MAP', (figdir/'syria_2024_25_hasakeh_aleppo_cropland_hotspots_detail.png').stat().st_size)
