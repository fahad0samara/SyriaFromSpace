import pandas as pd,geopandas as gpd,numpy as np
from shapely.geometry import box
from pathlib import Path
D=pd.read_csv('outputs/reports/syria_national_grid_24season_timeseries.csv'); D=D[D.season=='2024-2025'].copy()
A=gpd.read_file('data/external/hdx_cod_ab_syr/syr_admin1.geojson').to_crs(4326)
print('ADMIN_COUNT',len(A),'NAME_FIELD','adm1_name')
print('NAMES_ASCII',[str(x).encode('ascii','replace').decode() for x in A.adm1_name.tolist()])
P=gpd.GeoDataFrame(D,geometry=[box(x-.025,y-.025,x+.025,y+.025) for x,y in zip(D.longitude,D.latitude)],crs=4326)
P['rain_low']=P.rain_pct_vs_23season_median<0
P['ndvi_valid']=P.ndvi_delta_vs_23season_median.notna()
P['ndvi_low']=P.ndvi_delta_vs_23season_median<0
P['joint_low']=P.rain_low&P.ndvi_low
# assign cells to admin by centre point
pts=P.copy(); pts.geometry=[g.centroid for g in P.geometry]
j=gpd.sjoin(pts,A[['adm1_name','geometry']],how='left',predicate='within')
print('POINT ASSIGNED',j.adm1_name.notna().sum(),'duplicates',j.cell_id.duplicated().sum())
# area-weighted coverage by clipping cell polygons to admin boundaries
p6933=P.to_crs(6933); a6933=A[['adm1_name','geometry']].to_crs(6933)
inter=gpd.overlay(p6933,a6933,how='intersection',keep_geom_type=False)
inter['area_km2']=inter.geometry.area/1e6
inter['rain_low']=inter.rain_pct_vs_23season_median<0
inter['ndvi_valid']=inter.ndvi_delta_vs_23season_median.notna()
inter['ndvi_low']=inter.ndvi_delta_vs_23season_median<0
inter['joint_low']=inter.rain_low&inter.ndvi_low
# summary area percentages, counts use centroid assignment
area=inter.groupby('adm1_name').apply(lambda x:pd.Series({'grid_area_km2':x.area_km2.sum(),'rain_deficit_area_km2':x.loc[x.rain_low,'area_km2'].sum(),'ndvi_valid_area_km2':x.loc[x.ndvi_valid,'area_km2'].sum(),'ndvi_decline_area_km2':x.loc[x.ndvi_low,'area_km2'].sum(),'joint_low_area_km2':x.loc[x.joint_low,'area_km2'].sum()}),include_groups=False).reset_index()
for c in ['rain_deficit','ndvi_decline','joint_low']:
 num={'rain_deficit':'rain_deficit_area_km2','ndvi_decline':'ndvi_decline_area_km2','joint_low':'joint_low_area_km2'}[c]; den='ndvi_valid_area_km2' if c=='ndvi_decline' else 'grid_area_km2'; area[c+'_area_pct']=100*area[num]/area[den]
counts=j.groupby('adm1_name').agg(grid_cells=('cell_id','nunique'),rain_cells=('rain_low','sum'),ndvi_valid_cells=('ndvi_delta_vs_23season_median','count'),ndvi_decline_cells=('ndvi_low','sum'),joint_low_cells=('joint_low','sum'),median_rain_anomaly_pct=('rain_pct_vs_23season_median','median'),median_ndvi_delta=('ndvi_delta_vs_23season_median','median')).reset_index()
counts['rain_deficit_cell_pct']=100*counts.rain_cells/counts.grid_cells
counts['ndvi_decline_cell_pct']=100*counts.ndvi_decline_cells/counts.ndvi_valid_cells
counts['joint_low_cell_pct']=100*counts.joint_low_cells/counts.grid_cells
S=counts.merge(area,on='adm1_name',how='left').sort_values('joint_low_area_pct',ascending=False)
S['rank_joint_area']=np.arange(1,len(S)+1)
S.to_csv('outputs/reports/syria_2024_25_national_grid_governorate_summary.csv',index=False)
print(S[['adm1_name','grid_cells','rain_deficit_cell_pct','ndvi_decline_cell_pct','joint_low_cell_pct','joint_low_area_pct','median_rain_anomaly_pct','median_ndvi_delta']].to_string(index=False))
