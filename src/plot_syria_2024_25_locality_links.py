from pathlib import Path
import geopandas as gpd
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

root=Path('.')
admin=gpd.read_file('data/external/hdx_cod_ab_syr/syr_admin1.geojson')
clusters=gpd.read_file('outputs/reports/syria_2024_25_cropland_hotspot_clusters.gpkg')
match=pd.read_csv('outputs/reports/syria_2024_25_cropland_cluster_nearest_localities.csv')
cent=match[match.point_role.eq('cluster_centroid')].copy()
worst=match[match.point_role.eq('worst_ndvi_cell')].copy()
fig,axs=plt.subplots(1,2,figsize=(16,9),constrained_layout=True)
for ax,gov in zip(axs,['Al-Hasakeh','Aleppo']):
    boundary=admin[admin.adm1_name.eq(gov)]
    cg=clusters[clusters.governorate.eq(gov)]
    cm=cent[cent.governorate.eq(gov)].sort_values('cluster_cells',ascending=False)
    wm=worst[worst.governorate.eq(gov)]
    boundary.boundary.plot(ax=ax,color='#303846',linewidth=1.15,zorder=1)
    if len(cg): cg.plot(ax=ax,color='#f2a65a',edgecolor='#a34f20',linewidth=.45,alpha=.72,zorder=2)
    # nearest locality locations and connecting segments
    for _,r in cm.iterrows():
        ax.plot([r.point_lon,r.locality_lon],[r.point_lat,r.locality_lat],color='#5c677d',linewidth=.65,alpha=.65,zorder=3)
    ax.scatter(cm.locality_lon,cm.locality_lat,s=15,marker='^',color='#247ba0',edgecolor='white',linewidth=.35,zorder=4)
    ax.scatter(cm.point_lon,cm.point_lat,s=19,marker='o',color='#c1121f',edgecolor='white',linewidth=.35,zorder=5)
    ax.scatter(wm.point_lon,wm.point_lat,s=9,marker='x',color='#202020',linewidth=.7,zorder=6)
    # Label the 8 largest clusters only to keep the map legible.
    for _,r in cm.head(8).iterrows():
        ax.annotate(f"{r.nearest_locality_en} ({r.distance_km:.1f} km)",(r.point_lon,r.point_lat),xytext=(4,4),textcoords='offset points',fontsize=7,color='#17202a',zorder=7)
    minx,miny,maxx,maxy=boundary.total_bounds
    padx=(maxx-minx)*.045; pady=(maxy-miny)*.045
    ax.set_xlim(minx-padx,maxx+padx); ax.set_ylim(miny-pady,maxy+pady)
    ax.set_title(f'{gov}: {int(cm.cluster_cells.sum())} hotspot cells / {len(cm)} clusters',fontsize=12,weight='bold')
    ax.set_xlabel('Longitude'); ax.set_ylabel('Latitude'); ax.grid(alpha=.18,linewidth=.4)
legend=[Line2D([0],[0],marker='o',color='w',markerfacecolor='#c1121f',markersize=7,label='Hotspot cluster centre'),Line2D([0],[0],marker='x',color='#202020',linestyle='None',markersize=6,label='Worst NDVI cell'),Line2D([0],[0],marker='^',color='w',markerfacecolor='#247ba0',markersize=7,label='Nearest Community locality'),Line2D([0],[0],color='#5c677d',linewidth=.8,label='Straight-line link')]
fig.legend(handles=legend,loc='lower center',ncol=4,frameon=False,bbox_to_anchor=(.5,-.025))
fig.suptitle('Syria 2024–25 Cropland Hotspots and Nearest OCHA Communities',fontsize=15,weight='bold')
fig.text(.5,.015,'Nearest place is a geographic reference, not evidence that the locality itself was affected. OCHA locations last updated 2019.',ha='center',fontsize=9)
path='outputs/figures/syria_2024_25_hasakeh_aleppo_locality_links.png'
fig.savefig(path,dpi=220,bbox_inches='tight'); plt.close(fig)
print('MAP_CREATED',path)
