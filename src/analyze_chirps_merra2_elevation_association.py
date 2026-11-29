from pathlib import Path
import re
import numpy as np
import pandas as pd
import rasterio
from scipy.stats import spearmanr, theilslopes
import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt

ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'outputs'/'reports'; F=ROOT/'outputs'/'figures'
elev=pd.read_csv(R/'three_product_sample_copdem_glo30_elevation.csv')
season=pd.read_csv(R/'chirps_merra2_wet_season_point_totals.csv')
if len(elev)!=76 or len(season)!=1824 or season.season_year.nunique()!=24:
    raise ValueError('Unexpected input dimensions')
if elev.copdem_glo30_dsm_elevation_m.isna().any(): raise ValueError('Missing elevations')

# Cross-check new cloud reads against retained local Copernicus tiles wherever overlap exists.
local={}
for path in (ROOT/'data/external/copernicus_dem_glo30_extremes').rglob('*.tif'):
    m=re.search(r'_N(\d{2})_00_E(\d{3})_00_DEM',path.name)
    if m: local[(int(m.group(1)),int(m.group(2)))]=path
checks=[]
for p in elev.itertuples(index=False):
    lat_key=int(np.ceil(p.lat)-1); lon_key=int(np.floor(p.lon))
    path=local.get((lat_key,lon_key))
    if path:
        with rasterio.open(path) as ds:
            v=float(list(ds.sample([(p.lon,p.lat)]))[0][0])
        checks.append({'lon':p.lon,'lat':p.lat,'cloud_dsm_m':p.copdem_glo30_dsm_elevation_m,'local_dsm_m':v,'absolute_difference_m':abs(v-p.copdem_glo30_dsm_elevation_m),'local_tile':path.name})
check=pd.DataFrame(checks)
check.to_csv(R/'three_product_sample_copdem_local_overlap_check.csv',index=False)
if len(check) and check.absolute_difference_m.max()>0.05:
    raise ValueError('Cloud/local DEM overlap mismatch exceeds 5 cm')

x=season.merge(elev[['lon','lat','copdem_glo30_dsm_elevation_m']],on=['lon','lat'],validate='many_to_one')
loc=(x.groupby(['lon','lat','copdem_glo30_dsm_elevation_m'],as_index=False)
     .agg(n_seasons=('season_year','nunique'),median_ratio=('ratio','median'),mean_ratio=('ratio','mean'),
          median_difference_mm=('difference_mm','median'),mean_difference_mm=('difference_mm','mean'),
          median_chirps_mm=('chirps_total_mm','median'),median_merra2_mm=('merra2_total_mm','median')))
loc['elevation_quartile']=pd.qcut(loc.copdem_glo30_dsm_elevation_m,4,labels=['Q1_lowest','Q2','Q3','Q4_highest'])
loc.to_csv(R/'chirps_merra2_location_median_by_elevation.csv',index=False)

rho_ratio=spearmanr(loc.copdem_glo30_dsm_elevation_m,loc.median_ratio)
rho_diff=spearmanr(loc.copdem_glo30_dsm_elevation_m,loc.median_difference_mm)
max_idx=loc.copdem_glo30_dsm_elevation_m.idxmax()
loc_without_highest=loc.drop(index=max_idx)
rho_ratio_without_highest=spearmanr(loc_without_highest.copdem_glo30_dsm_elevation_m,loc_without_highest.median_ratio)
rho_diff_without_highest=spearmanr(loc_without_highest.copdem_glo30_dsm_elevation_m,loc_without_highest.median_difference_mm)
theil_ratio=theilslopes(loc.median_ratio,loc.copdem_glo30_dsm_elevation_m)
theil_diff=theilslopes(loc.median_difference_mm,loc.copdem_glo30_dsm_elevation_m)

quart=(loc.groupby('elevation_quartile',observed=True).agg(n_locations=('lon','size'),elevation_min_m=('copdem_glo30_dsm_elevation_m','min'),
 elevation_median_m=('copdem_glo30_dsm_elevation_m','median'),elevation_max_m=('copdem_glo30_dsm_elevation_m','max'),
 median_ratio=('median_ratio','median'),median_difference_mm=('median_difference_mm','median'),
 median_chirps_wetseason_mm=('median_chirps_mm','median'),median_merra2_wetseason_mm=('median_merra2_mm','median')).reset_index())
quart.to_csv(R/'chirps_merra2_elevation_quartile_summary.csv',index=False)

seasonal=[]
for yr,g in x.groupby('season_year'):
    a=spearmanr(g.copdem_glo30_dsm_elevation_m,g.ratio)
    b=spearmanr(g.copdem_glo30_dsm_elevation_m,g.difference_mm)
    seasonal.append({'season_year':int(yr),'n_locations':len(g),'spearman_elevation_ratio':a.statistic,
      'spearman_elevation_difference_mm':b.statistic,'median_ratio':g.ratio.median(),'median_difference_mm':g.difference_mm.median()})
seasonal=pd.DataFrame(seasonal)
seasonal.to_csv(R/'chirps_merra2_elevation_seasonal_association.csv',index=False)

summary=pd.DataFrame([{'n_locations':len(loc),'n_point_seasons':len(x),'n_seasons':x.season_year.nunique(),
 'elevation_min_m':elev.copdem_glo30_dsm_elevation_m.min(),'elevation_median_m':elev.copdem_glo30_dsm_elevation_m.median(),'elevation_max_m':elev.copdem_glo30_dsm_elevation_m.max(),
 'spearman_elevation_vs_location_median_ratio':rho_ratio.statistic,'spearman_elevation_vs_location_median_difference_mm':rho_diff.statistic,
 'theil_sen_ratio_change_per_100m':theil_ratio.slope*100,'theil_sen_difference_change_mm_per_100m':theil_diff.slope*100,
 'highest_elevation_point_lon':float(loc.loc[max_idx,'lon']),'highest_elevation_point_lat':float(loc.loc[max_idx,'lat']),
 'spearman_elevation_vs_median_ratio_excluding_highest_point':rho_ratio_without_highest.statistic,
 'spearman_elevation_vs_median_difference_excluding_highest_point':rho_diff_without_highest.statistic,
 'median_seasonal_spearman_elevation_ratio':seasonal.spearman_elevation_ratio.median(),
 'seasonal_rho_positive_count':int((seasonal.spearman_elevation_ratio>0).sum()),'seasonal_rho_negative_count':int((seasonal.spearman_elevation_ratio<0).sum()),
 'local_dem_overlap_points':len(check),'local_dem_overlap_max_abs_difference_m':check.absolute_difference_m.max() if len(check) else np.nan,
 'interpretation':'Exploratory spatial association only; 76 regular-grid locations, repeated seasons are not independent, DSM is not bare-earth terrain, no causal or ground-validation claim.'}])
summary.to_csv(R/'chirps_merra2_elevation_association_summary.csv',index=False)

fig,ax=plt.subplots(figsize=(9,5.8))
for name,g in loc.groupby('elevation_quartile',observed=True):
    ax.scatter(g.copdem_glo30_dsm_elevation_m,g.median_ratio,label=f'{name} (n={len(g)})',s=40,alpha=.8)
ax.axhline(1,linestyle='--',linewidth=1); ax.set_xlabel('Copernicus DEM GLO-30 DSM elevation (m)')
ax.set_ylabel('Median wet-season CHIRPS / MERRA-2 ratio (24 seasons)')
ax.set_title('Wet-season precipitation ratio across the 76-location sample')
ax.legend(frameon=False); ax.grid(alpha=.2); fig.tight_layout(); fig.savefig(F/'chirps_merra2_elevation_ratio_by_location.png',dpi=300); plt.close(fig)

fig,ax=plt.subplots(figsize=(9,5.4))
ax.plot(seasonal.season_year,seasonal.spearman_elevation_ratio,marker='o',label='Elevation vs CHIRPS/MERRA-2 ratio')
ax.plot(seasonal.season_year,seasonal.spearman_elevation_difference_mm,marker='s',label='Elevation vs difference (mm)')
ax.axhline(0,color='black',linewidth=.8); ax.set_xlabel('Wet-season ending year'); ax.set_ylabel('Spearman correlation across 76 locations')
ax.set_title('Seasonal variation in elevation–product-difference association')
ax.legend(frameon=False); ax.grid(alpha=.2);
fig.tight_layout(); fig.savefig(F/'chirps_merra2_elevation_seasonal_association.png',dpi=300); plt.close(fig)

# Spatial context: elevation sampled at the 76 fixed comparison locations.
import geopandas as gpd
admin=gpd.read_file(ROOT/'data/external/hdx_cod_ab_syr/syr_admin1.geojson')
if admin.crs is None: raise ValueError('Admin-1 boundary CRS is missing')
admin=admin.to_crs('EPSG:4326')
fig,ax=plt.subplots(figsize=(9,8))
admin.boundary.plot(ax=ax,color='#555555',linewidth=.55,alpha=.75)
sc=ax.scatter(elev.lon,elev.lat,c=elev.copdem_glo30_dsm_elevation_m,cmap='terrain',s=48,edgecolor='black',linewidth=.35,zorder=3)
cb=fig.colorbar(sc,ax=ax,shrink=.78); cb.set_label('Copernicus DEM GLO-30 DSM elevation (m)')
ax.set_xlim(35.3,42.8); ax.set_ylim(32.0,37.6); ax.set_aspect('equal',adjustable='box')
ax.set_xlabel('Longitude (°E)'); ax.set_ylabel('Latitude (°N)')
ax.set_title('Elevation at the 76 common CHIRPS–MERRA-2 sample locations')
ax.grid(alpha=.15); fig.tight_layout(); fig.savefig(F/'copdem_glo30_common_sample_elevation_map.png',dpi=300); plt.close(fig)

print('SUMMARY\n',summary.to_string(index=False))
print('HIGHEST POINTS\n',loc.nlargest(5,'copdem_glo30_dsm_elevation_m')[['lon','lat','copdem_glo30_dsm_elevation_m','median_ratio','median_difference_mm']].to_string(index=False))
print('WITHOUT HIGHEST POINT rho ratio/difference',rho_ratio_without_highest.statistic,rho_diff_without_highest.statistic)
print('QUARTILES\n',quart.to_string(index=False))
print('SEASONAL RHO median/min/max',seasonal.spearman_elevation_ratio.median(),seasonal.spearman_elevation_ratio.min(),seasonal.spearman_elevation_ratio.max(),'positive',int((seasonal.spearman_elevation_ratio>0).sum()))
print('LOCAL OVERLAP\n',check.to_string(index=False))
