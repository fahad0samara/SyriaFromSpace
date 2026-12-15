from pathlib import Path
import numpy as np, pandas as pd, geopandas as gpd, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data/external/chirps_v3_daily_rnl_syria'
REPORT=ROOT/'outputs/reports'; FIG=ROOT/'outputs/figures'
OUT=REPORT/'syria_2024_25_cell_rainfall_ndvi_sensitivity.csv'
MAP=FIG/'syria_2024_25_cell_rainfall_ndvi_sensitivity.png'
# Seasonal totals from the original daily grid; each season is Oct-Apr only.
dates=pd.read_csv(DATA/'daily_dates.csv',parse_dates=['date'])
grid=pd.read_csv(DATA/'grid_cells.csv')
a=np.load(DATA/'daily_precipitation_mm.npy',mmap_mode='r')
season_key=np.where(dates.date.dt.month>=10,dates.date.dt.year,dates.date.dt.year-1)
seasons=sorted(np.unique(season_key))
seasonal=[]
for sy in seasons:
 idx=np.flatnonzero(season_key==sy)
 if len(idx)!=212: # Oct-Apr expected 212 or 213 depending leap year
  print('NOTE days',sy,len(idx))
 total=np.asarray(a[idx,:],dtype='float64').sum(axis=0)
 seasonal.append(total)
seasonal=np.vstack(seasonal)
season_labels=[f'{y}-{y+1}' for y in seasons]
# ensure current season and 23-season baseline
cur_i=season_labels.index('2024-2025')
base=seasonal[:cur_i,:]
base_med=np.nanmedian(base,axis=0)
cur=seasonal[cur_i,:]
anom=cur-base_med
pct=np.divide(anom,base_med,out=np.full_like(anom,np.nan),where=base_med>0)*100
rain=pd.DataFrame({'cell_id':grid.cell_id,'longitude':grid.longitude,'latitude':grid.latitude,'season_2024_25_mm':cur,'median_previous_23_seasons_mm':base_med,'rainfall_anomaly_mm':anom,'rainfall_anomaly_pct':pct,'baseline_seasons':len(base)})
# Historical per-cell vegetation response to wet-day frequency (not 2024-25 NDVI anomaly).
nd=pd.read_csv(REPORT/'chirps_v3_rnl_daily_events/spatial_cellwise_temporal_ndvi_correlations.csv')
d=rain.merge(nd[['cell_id','seasons','median_valid_modis_pixels','wetday_spearman','wetday_partial_precip_rank','dryspell_spearman']],on='cell_id',how='left')
d['rainfall_deficit_rank_pct']=d.rainfall_anomaly_pct.rank(pct=True,ascending=True)*100
# Descriptive screening class: top quartile of rainfall deficit and positive historical wet-day/NDVI relation.
cut=float(d.rainfall_anomaly_pct.quantile(.25))
d['screening_class']=np.select([(d.rainfall_anomaly_pct<=cut)&(d.wetday_spearman>0),(d.rainfall_anomaly_pct<=cut)&(d.wetday_spearman<=0)],['High rainfall deficit + positive historical wet-day/NDVI association','High rainfall deficit; no positive historical wet-day/NDVI association'],default='Other cells')
# attach governorate using point-in-polygon
adm=gpd.read_file(ROOT/'data/external/hdx_cod_ab_syr/syr_admin1.geojson').to_crs('EPSG:4326')
pts=gpd.GeoDataFrame(d,geometry=gpd.points_from_xy(d.longitude,d.latitude),crs='EPSG:4326')
joined=gpd.sjoin(pts,adm[['adm1_name','geometry']],how='left',predicate='within')
d['governorate']=joined['adm1_name'].to_numpy()
d.to_csv(OUT,index=False,float_format='%.6f')
# Map 1 rainfall anomaly. Map 2 historical NDVI association, with same locations.
fig,axs=plt.subplots(1,2,figsize=(15,8))
for ax in axs:
 adm.boundary.plot(ax=ax,color='#303030',linewidth=.45,zorder=3)
 ax.set_xlim(35.3,42.7); ax.set_ylim(32.0,37.7); ax.set_aspect('equal'); ax.axis('off')
sc=axs[0].scatter(d.longitude,d.latitude,c=d.rainfall_anomaly_pct,cmap='RdYlBu',vmin=-80,vmax=0,s=5,marker='s',linewidths=0,zorder=2)
axs[0].set_title('2024–25 wet-season rainfall anomaly\nvs 23 previous seasons (%)',fontsize=11)
cb=fig.colorbar(sc,ax=axs[0],fraction=.035,pad=.02); cb.set_label('Rainfall anomaly (%)')
sc2=axs[1].scatter(d.longitude,d.latitude,c=d.wetday_spearman,cmap='BrBG',vmin=-.6,vmax=.6,s=5,marker='s',linewidths=0,zorder=2)
axs[1].set_title('Historical cell-level association\nwet-day frequency vs seasonal NDVI (24 seasons)',fontsize=11)
cb2=fig.colorbar(sc2,ax=axs[1],fraction=.035,pad=.02); cb2.set_label('Spearman correlation')
fig.suptitle('Syria | Spatial rainfall deficit and historical vegetation sensitivity',fontsize=15,fontweight='bold')
fig.text(.5,.035,'Screening overlay only: historical correlation is not the observed 2024–25 NDVI anomaly. CHIRPS daily timing is ERA5-disaggregated.',ha='center',fontsize=9)
plt.tight_layout(rect=[0,.06,1,.93]); fig.savefig(MAP,dpi=220,bbox_inches='tight'); plt.close(fig)
# Governorate summary for priority screening.
s=d.groupby('governorate').agg(cells=('cell_id','size'),median_rain_anomaly_pct=('rainfall_anomaly_pct','median'),p25_rain_anomaly_pct=('rainfall_anomaly_pct',lambda x:x.quantile(.25)),high_deficit_positive_ndvi_association_cells=('screening_class',lambda x:(x=='High rainfall deficit + positive historical wet-day/NDVI association').sum()),median_historical_wetday_ndvi_rho=('wetday_spearman','median')).reset_index()
s['high_deficit_positive_ndvi_association_pct']=100*s.high_deficit_positive_ndvi_association_cells/s.cells
s.to_csv(REPORT/'syria_2024_25_governorate_spatial_screening_summary.csv',index=False,float_format='%.4f')
print('SEASONS',len(seasons),season_labels[0],season_labels[-1],'current days',int((season_key==2024).sum()))
print('GRID',len(d),'valid rainfall',int(d.rainfall_anomaly_pct.notna().sum()),'valid NDVI corr',int(d.wetday_spearman.notna().sum()),'rainfall cutoff top quartile',round(cut,2))
print('SCREENING CELLS',d.screening_class.value_counts().to_dict())
print(s.sort_values('median_rain_anomaly_pct').to_string(index=False))
print('MAP',MAP,'BYTES',MAP.stat().st_size)
