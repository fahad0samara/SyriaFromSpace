import pandas as pd, numpy as np
from scipy.ndimage import label
from pathlib import Path
import geopandas as gpd
from shapely.geometry import box
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

root=Path('.')
infile=root/'outputs/reports/syria_2024_25_cell_rain_ndvi_worldcover.csv'
out=root/'outputs/reports'; figs=root/'outputs/figures'
df=pd.read_csv(infile)
# Select observed joint agricultural stress; thresholds match the existing screening definition.
df['is_crop_hotspot']=(df.landcover_group.eq('Cropland') & df.ndvi_anomaly_valid.astype(bool) & df.rainfall_anomaly_pct.le(-20) & df.observed_ndvi_class.eq('Rain deficit + observed NDVI decline'))
# Infer the native regular grid spacing from cell centres.
ux=np.sort(df.longitude.unique()); uy=np.sort(df.latitude.unique())
dx=np.diff(ux); dy=np.diff(uy)
stepx=float(np.median(dx[dx>1e-6])); stepy=float(np.median(dy[dy>1e-6]))
# Grid-index lookup; label 8-neighbour connected cells independently within each governorate.
connect=np.ones((3,3),dtype=int)
records=[]; cell_rows=[]; geoms=[]
for gov,g in df[df.is_crop_hotspot].groupby('governorate'):
    xs=np.sort(g.longitude.unique()); ys=np.sort(g.latitude.unique())
    xi={round(v,6):i for i,v in enumerate(xs)}; yi={round(v,6):i for i,v in enumerate(ys)}
    arr=np.zeros((len(ys),len(xs)),dtype=np.uint8)
    for r in g.itertuples(): arr[yi[round(r.latitude,6)],xi[round(r.longitude,6)]]=1
    lab,n=label(arr,structure=connect)
    gg=g.copy(); gg['cluster_id']=[int(lab[yi[round(r.latitude,6)],xi[round(r.longitude,6)]]) for r in gg.itertuples()]
    for cid,c in gg.groupby('cluster_id'):
        cluster_key=f'{gov.replace(" ","_")}_C{cid:03d}'
        ncell=len(c)
        records.append({'cluster_id':cluster_key,'governorate':gov,'cells':ncell,'area_km2_approx':round(ncell*float(111.32*stepy)*float(111.32*stepx)*np.cos(np.deg2rad(c.latitude.mean())),1),'centroid_lon':c.longitude.mean(),'centroid_lat':c.latitude.mean(),'median_rain_anomaly_pct':c.rainfall_anomaly_pct.median(),'median_ndvi_anomaly':c.ndvi_anomaly.median(),'mean_rain_anomaly_pct':c.rainfall_anomaly_pct.mean(),'mean_ndvi_anomaly':c.ndvi_anomaly.mean(),'min_rain_anomaly_pct':c.rainfall_anomaly_pct.min(),'min_ndvi_anomaly':c.ndvi_anomaly.min()})
        for r in c.itertuples():
            cell_rows.append({'cluster_id':cluster_key,'governorate':gov,'cell_id':r.cell_id,'longitude':r.longitude,'latitude':r.latitude,'rainfall_anomaly_pct':r.rainfall_anomaly_pct,'ndvi_anomaly':r.ndvi_anomaly})
            geoms.append(box(r.longitude-stepx/2,r.latitude-stepy/2,r.longitude+stepx/2,r.latitude+stepy/2))
clusters=pd.DataFrame(records).sort_values(['cells','median_ndvi_anomaly'],ascending=[False,True])
clusters.insert(0,'size_rank',range(1,len(clusters)+1))
cells=pd.DataFrame(cell_rows)
# Governorate summary based on contiguous cluster counts and affected share of valid cropland cells.
validcrop=df[df.landcover_group.eq('Cropland') & df.ndvi_anomaly_valid.astype(bool)]
hot=validcrop[validcrop.is_crop_hotspot]
sumrows=[]
for gov,g in validcrop.groupby('governorate'):
    h=hot[hot.governorate.eq(gov)]
    c=clusters[clusters.governorate.eq(gov)]
    sumrows.append({'governorate':gov,'valid_cropland_cells':len(g),'hotspot_cells':len(h),'hotspot_pct':100*len(h)/len(g) if len(g) else np.nan,'cluster_count':len(c),'largest_cluster_cells':int(c.cells.max()) if len(c) else 0,'clusters_ge_5_cells':int((c.cells>=5).sum()),'median_rain_anomaly_pct_hotspots':h.rainfall_anomaly_pct.median() if len(h) else np.nan,'median_ndvi_anomaly_hotspots':h.ndvi_anomaly.median() if len(h) else np.nan})
govsum=pd.DataFrame(sumrows).sort_values('hotspot_pct',ascending=False)
clusters.to_csv(out/'syria_2024_25_cropland_contiguous_clusters.csv',index=False)
cells.to_csv(out/'syria_2024_25_cropland_cluster_cells.csv',index=False)
govsum.to_csv(out/'syria_2024_25_governorate_cropland_cluster_summary.csv',index=False)
# Export dissolved grid-cell polygons for GIS use.
if len(geoms):
    poly=gpd.GeoDataFrame(cells.copy(),geometry=geoms,crs='EPSG:4326')
    dissolved=poly.dissolve(by=['cluster_id','governorate'],as_index=False,aggfunc={'cell_id':'count','rainfall_anomaly_pct':'median','ndvi_anomaly':'median'})
    dissolved=dissolved.rename(columns={'cell_id':'cells','rainfall_anomaly_pct':'median_rain_anomaly_pct','ndvi_anomaly':'median_ndvi_anomaly'})
    gpkg=out/'syria_2024_25_cropland_hotspot_clusters.gpkg'
    if gpkg.exists(): gpkg.unlink()
    dissolved.to_file(gpkg,layer='cropland_hotspot_clusters',driver='GPKG')
# Overview map with actual cluster cell footprints and governorate boundaries.
bounds=gpd.read_file(root/'data/external/hdx_cod_ab_syr/syr_admin1.geojson')
fig,ax=plt.subplots(figsize=(11,10))
bounds.boundary.plot(ax=ax,color='#555555',linewidth=.65)
if len(geoms):
    poly.plot(ax=ax,column='rainfall_anomaly_pct',cmap='YlOrRd',legend=True,markersize=1,legend_kwds={'label':'Rainfall anomaly (%)','shrink':.65})
ax.set_title('Syria | Cropland stress clusters, 2024–2025',fontsize=15)
ax.set_xlabel('Longitude'); ax.set_ylabel('Latitude'); ax.set_aspect('equal')
ax.grid(alpha=.15); fig.tight_layout()
fig.savefig(figs/'syria_2024_25_cropland_contiguous_hotspots.png',dpi=220,bbox_inches='tight'); plt.close(fig)
# Concise Arabic report with methodology limits.
with open(out/'Syria_2024_25_Cropland_Clusters_AR.md','w',encoding='utf-8') as f:
    f.write('# البؤر الزراعية المتجاورة في سوريا | موسم 2024–2025\n\n')
    f.write(f'- خلايا البؤر الزراعية المشتركة: **{len(cells):,}**.\n- عدد البؤر المتجاورة: **{len(clusters):,}**.\n- تعريف البؤرة: خلايا متجاورة اتصالاً من 8 اتجاهات داخل المحافظة نفسها، وكل خلية تحقق عجز مطر ≤ −20% وانحراف NDVI ≤ −0.02.\n- حجم الشبكة التقريبي: {stepx:.3f}° طولاً × {stepy:.3f}° عرضاً؛ المساحات تقديرية.\n\n')
    f.write('## أكبر البؤر\n\n| الترتيب | المحافظة | الخلايا | شذوذ المطر الوسيط | شذوذ NDVI الوسيط |\n|---:|---|---:|---:|---:|\n')
    for r in clusters.head(15).itertuples(): f.write(f'| {r.size_rank} | {r.governorate} | {r.cells} | {r.median_rain_anomaly_pct:.1f}% | {r.median_ndvi_anomaly:.3f} |\n')
    f.write('\n## تنبيهات تفسيرية\n\n- التجاور مبني على مراكز خلايا CHIRPS الشبكية، وليس حدود حقول أو قطع زراعية مرصودة.\n- فئة Cropland مأخوذة من WorldCover 2021 عند مركز الخلية، ولا تمثل خريطة زراعية محدثة لعام 2024–2025.\n- NDVI anomaly ليس قياساً مباشراً لإنتاج المحاصيل أو خسارتها، ولا يثبت أن نقص المطر هو السبب الوحيد.\n- المساحة تقريبية من أبعاد الشبكة الجغرافية، وليست قياساً مساحياً دقيقاً.\n')
print('GRID_DEGREES',stepx,stepy)
print('HOTSPOT_CELLS',len(cells),'CLUSTERS',len(clusters),'GPKG',len(geoms))
print('\nTOP_CLUSTERS')
print(clusters.head(12).to_string(index=False))
print('\nGOV_SUMMARY')
print(govsum.to_string(index=False))
