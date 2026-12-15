from pathlib import Path
import numpy as np, pandas as pd, rasterio, geopandas as gpd, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from rasterio.warp import transform as transform_coords
ROOT=Path(__file__).resolve().parents[1]
RAST=ROOT/'data/processed/modis_codab_winter'
GRID=ROOT/'data/external/chirps_v3_daily_rnl_syria/grid_cells.csv'
RAIN=ROOT/'outputs/reports/syria_2024_25_cell_rainfall_ndvi_sensitivity.csv'
REPORT=ROOT/'outputs/reports'; FIG=ROOT/'outputs/figures'
OUT=REPORT/'syria_2024_25_cell_observed_ndvi_anomaly.csv'
GOV=REPORT/'syria_2024_25_governorate_rain_ndvi_hotspots.csv'
MAP=FIG/'syria_2024_25_observed_rain_ndvi_hotspots.png'
grid=pd.read_csv(GRID); rain=pd.read_csv(RAIN)
assert len(grid)==7428 and rain.cell_id.nunique()==7428
seasons=[f'{y}-{y+1}' for y in range(2001,2025)]
coords=list(zip(grid.longitude.astype(float),grid.latitude.astype(float)))
vals=np.full((len(seasons),len(grid)),np.nan,dtype='float32')
for si,season in enumerate(seasons):
 for tile in ['h20v5','h21v5']:
  path=RAST/f'NDVI_{season}_{tile}.tif'
  if not path.exists(): raise FileNotFoundError(path)
  with rasterio.open(path) as ds:
   xs,ys=transform_coords('EPSG:4326',ds.crs,[p[0] for p in coords],[p[1] for p in coords])
   samples=np.ma.asarray(list(ds.sample(list(zip(xs,ys)),indexes=1,masked=True))).reshape(-1)
   a=samples.filled(np.nan).astype('float32')
   valid=np.isfinite(a)&(a>=-0.2)&(a<=1.0)
   take=valid&~np.isfinite(vals[si])
   vals[si,take]=a[take]
 print('SAMPLED',season,'valid_cells',int(np.isfinite(vals[si]).sum()),flush=True)
cur_i=seasons.index('2024-2025')
base=vals[:cur_i]
base_med=np.nanmedian(base,axis=0)
cur=vals[cur_i]
anom=cur-base_med
base_n=np.isfinite(base).sum(axis=0)
merged=rain.merge(pd.DataFrame({'cell_id':grid.cell_id,'ndvi_2024_25':cur,'ndvi_baseline_median_23s':base_med,'ndvi_anomaly':anom,'ndvi_baseline_valid_seasons':base_n,'ndvi_current_valid':np.isfinite(cur)}),on='cell_id',how='left')
# Explicit screening thresholds: >=20% rainfall deficit and NDVI decline >=0.02.
rain_def=merged.rainfall_anomaly_pct<=-20
veg_drop=merged.ndvi_anomaly<=-0.02
merged['observed_ndvi_class']=np.select([rain_def&veg_drop,rain_def&~veg_drop,~rain_def&veg_drop],['Rain deficit + observed NDVI decline','Rain deficit without NDVI decline','NDVI decline without >=20% rain deficit'],default='No material decline')
merged['ndvi_anomaly_valid']=np.isfinite(merged.ndvi_anomaly)
merged.loc[~merged.ndvi_anomaly_valid,'observed_ndvi_class']='Insufficient NDVI coverage'
merged.to_csv(OUT,index=False,float_format='%.6f')
adm=gpd.read_file(ROOT/'data/external/hdx_cod_ab_syr/syr_admin1.geojson').to_crs('EPSG:4326')
pts=gpd.GeoDataFrame(merged,geometry=gpd.points_from_xy(merged.longitude,merged.latitude),crs='EPSG:4326')
joined=gpd.sjoin(pts,adm[['adm1_name','geometry']],how='left',predicate='within')
merged['governorate']=joined['adm1_name'].to_numpy()
merged.to_csv(OUT,index=False,float_format='%.6f')
s=merged.groupby('governorate',dropna=False).agg(cells=('cell_id','size'),valid_ndvi_cells=('ndvi_anomaly','count'),median_rain_anomaly_pct=('rainfall_anomaly_pct','median'),median_ndvi_anomaly=('ndvi_anomaly','median'),rain_deficit_ndvi_decline_cells=('observed_ndvi_class',lambda x:(x=='Rain deficit + observed NDVI decline').sum()),rain_deficit_only_cells=('observed_ndvi_class',lambda x:(x=='Rain deficit without NDVI decline').sum()),ndvi_decline_only_cells=('observed_ndvi_class',lambda x:(x=='NDVI decline without >=20% rain deficit').sum())).reset_index()
s['rain_deficit_ndvi_decline_pct']=100*s.rain_deficit_ndvi_decline_cells/s.valid_ndvi_cells.replace(0,np.nan)
s.to_csv(GOV,index=False,float_format='%.4f')
fig,axs=plt.subplots(1,2,figsize=(15,8))
for ax in axs:
 adm.boundary.plot(ax=ax,color='#303030',linewidth=.45,zorder=3)
 ax.set_xlim(35.3,42.7);ax.set_ylim(32.0,37.7);ax.set_aspect('equal');ax.axis('off')
sc=axs[0].scatter(merged.longitude,merged.latitude,c=merged.rainfall_anomaly_pct,cmap='RdYlBu',vmin=-80,vmax=0,s=5,marker='s',linewidths=0,zorder=2)
axs[0].set_title('2024-25 rainfall anomaly vs 23-season median (%)')
fig.colorbar(sc,ax=axs[0],fraction=.035,pad=.02,label='Rainfall anomaly (%)')
classes=['Rain deficit + observed NDVI decline','Rain deficit without NDVI decline','NDVI decline without >=20% rain deficit','No material decline']
colors=['#b2182b','#ef8a62','#2166ac','#bdbdbd']
for cls,col in zip(classes,colors):
 q=merged[merged.observed_ndvi_class==cls]
 axs[1].scatter(q.longitude,q.latitude,c=col,s=5,marker='s',linewidths=0,label=f'{cls} ({len(q):,})',zorder=2)
axs[1].set_title('Observed MODIS NDVI anomaly + rainfall deficit')
axs[1].legend(loc='lower left',fontsize=7,frameon=True,markerscale=2)
fig.suptitle('Syria | Winter 2024-25: rainfall and vegetation response',fontsize=14,fontweight='bold')
fig.text(.5,.025,'MOD13Q1.061 250 m seasonal median; NDVI anomaly = 2024-25 minus 2001-02 to 2023-24 median. Thresholds: rainfall <= -20%; NDVI <= -0.02. CHIRPS daily timing is ERA5-disaggregated.',ha='center',fontsize=8)
plt.tight_layout(rect=[0,.05,1,.94]);fig.savefig(MAP,dpi=220,bbox_inches='tight');plt.close(fig)
print('BASELINE_VALID_SEASONS_MIN_MEDIAN_MAX',int(base_n.min()),float(np.median(base_n)),int(base_n.max()))
print('GRID',len(merged),'NDVI_VALID',int(merged.ndvi_anomaly.notna().sum()),'BASELINE_VALID_MIN',int(base_n.min()),'CURRENT_VALID',int(np.isfinite(cur).sum()))
print('CLASS_COUNTS',merged.observed_ndvi_class.value_counts().to_dict())
print('GOVERNORATES',s.sort_values('rain_deficit_ndvi_decline_cells',ascending=False).to_string(index=False))
print('OUTPUT',OUT,'MAP',MAP,'MAP_BYTES',MAP.stat().st_size)
import json
summary={'grid_cells':len(merged),'valid_ndvi_anomaly_cells':int(merged.ndvi_anomaly.notna().sum()),'missing_ndvi_cells':int(merged.ndvi_anomaly.isna().sum()),'baseline_seasons':23,'baseline_valid_seasons_min':int(base_n.min()),'baseline_valid_seasons_median':float(np.median(base_n)),'current_season':'2024-2025','rainfall_deficit_threshold_pct':-20,'ndvi_decline_threshold':-0.02,'class_counts':{str(k):int(v) for k,v in merged.observed_ndvi_class.value_counts().items()},'map':str(MAP.relative_to(ROOT))}
(REPORT/'syria_2024_25_observed_ndvi_hotspots_summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
