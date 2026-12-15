from pathlib import Path
import pandas as pd, numpy as np, json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import geopandas as gpd
ROOT=Path('.')
R=ROOT/'outputs/reports'; F=ROOT/'outputs/figures'; F.mkdir(parents=True,exist_ok=True)
# Rainfall anomaly: 2024-25 against the preceding 23 wet seasons
rain=pd.read_csv(R/'chirps_v3_rnl_governorate_wetseason_anomaly_2024_25_vs_23season_median.csv')
# Strict-QA MODIS LST: compare 2024-25 with median of complete preceding seasons
lst=pd.read_csv(R/'modis_lst_governorate_winter_summary.csv')
lst['season_start_year']=pd.to_numeric(lst['season_start_year'])
base=lst[(lst.season_start_year<2024)&(lst.season_data_status=='COMPLETE')]
cur=lst[lst.winter_season=='2024-25'].copy()
metrics=['day_lst_strict_mean_c','night_lst_strict_mean_c','day_night_strict_difference_c']
for m in metrics:
 med=base.groupby('adm1_name')[m].median().rename(m+'_median_prev_complete')
 n=base.groupby('adm1_name')[m].count().rename(m+'_n_prev_complete')
 cur=cur.merge(med,on='adm1_name',how='left').merge(n,on='adm1_name',how='left')
 cur[m+'_anomaly_c']=cur[m]-cur[m+'_median_prev_complete']
# NDVI stratified by land cover: cropland and grassland are primary response strata
nd=pd.read_csv(R/'landcover_seasonal_ndvi_by_governorate.csv')
nd['season_start']=nd.season.str[:4].astype(int)
nd_cur=nd[nd.season=='2024-2025'].copy()
nd_base=nd[(nd.season_start<2024)&(nd.valid_pixel_count>=100)&(nd.interpretation=='Descriptive seasonal NDVI')]
nd_cur=nd_cur[nd_cur.landcover_class.isin(['Cropland','Grassland'])].copy()
for cls in ['Cropland','Grassland']:
 b=nd_base[nd_base.landcover_class==cls].groupby('adm1_name').agg(**{f'{cls.lower()}_ndvi_median_prev':('mean_ndvi','median'),f'{cls.lower()}_n_prev':('mean_ndvi','count')}).reset_index()
 c=nd_cur[nd_cur.landcover_class==cls][['adm1_name','mean_ndvi','valid_pixel_count']].rename(columns={'mean_ndvi':f'{cls.lower()}_ndvi_2024_25','valid_pixel_count':f'{cls.lower()}_valid_pixels_2024_25'})
 cur=cur.merge(c,on='adm1_name',how='left').merge(b,on='adm1_name',how='left')
 cur[f'{cls.lower()}_ndvi_anomaly']=cur[f'{cls.lower()}_ndvi_2024_25']-cur[f'{cls.lower()}_ndvi_median_prev']
# Combine into one transparent, governorate-level table
out=rain.merge(cur,on=['adm1_name'] if 'adm1_name' in rain.columns else [],how='left') if 'adm1_name' in rain.columns else rain.merge(cur,left_on='governorate',right_on='adm1_name',how='left')
cols=['governorate','pcode','season_2024_25_mm','median_2001_02_to_2023_24_mm','anomaly_pct','day_lst_strict_mean_c','day_lst_strict_mean_c_median_prev_complete','day_lst_strict_mean_c_anomaly_c','day_strict_valid_dates','day_lst_availability_pct','night_lst_strict_mean_c','night_lst_strict_mean_c_median_prev_complete','night_lst_strict_mean_c_anomaly_c','night_strict_valid_dates','night_lst_availability_pct','cropland_ndvi_2024_25','cropland_ndvi_median_prev','cropland_ndvi_anomaly','cropland_valid_pixels_2024_25','cropland_n_prev','grassland_ndvi_2024_25','grassland_ndvi_median_prev','grassland_ndvi_anomaly','grassland_valid_pixels_2024_25','grassland_n_prev']
out=out[[c for c in cols if c in out.columns]].copy()
out.to_csv(R/'syria_2024_25_rain_ndvi_lst_governorate_linkage.csv',index=False)
# concise machine-readable audit metadata
meta={'period':'wet season 2024-2025 (Oct 2024-Apr 2025)','rainfall_baseline':'median 2001-02 through 2023-24 (CHIRPS v3 RNL daily-derived seasonal totals)','lst_baseline':'governorate median of complete MOD11A2 strict-QA seasons before 2024-25; incomplete winters excluded','ndvi_baseline':'governorate and land-cover-class median of seasons before 2024-25; class-season rows with >=100 valid pixels only','ndvi_classes':['Cropland','Grassland'],'governorates':int(len(out)),'lst_previous_complete_n_range':[int(base.groupby('adm1_name').size().min()),int(base.groupby('adm1_name').size().max())],'limitations':['Governorate averages conceal within-governorate differences','LST is land-surface skin temperature, not 2-m air temperature','MODIS clear-sky and strict-QA sampling can vary by date and governorate','NDVI values are land-cover stratified seasonal summaries; not a direct crop-yield measure','CHIRPS daily timing is disaggregated from pentadal totals using ERA5; seasonal totals are the more defensible rainfall signal','Associations are descriptive and do not establish causality']}
(R/'syria_2024_25_rain_ndvi_lst_linkage_metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf-8')
# two-panel spatial summary map
geo=gpd.read_file(ROOT/'data/external/hdx_cod_ab_syr/syr_admin1.geojson')
geo=geo.merge(out,left_on='adm1_name',right_on='governorate',how='left')
fig,axs=plt.subplots(1,2,figsize=(14,8))
geo.plot(column='anomaly_pct',ax=axs[0],legend=True,cmap='RdYlBu',vmin=-60,vmax=0,edgecolor='#333333',linewidth=.45,missing_kwds={'color':'lightgrey'})
axs[0].set_title('Wet-season rainfall anomaly\n2024–25 vs previous 23-season median',fontsize=12)
geo.plot(column='cropland_ndvi_anomaly',ax=axs[1],legend=True,cmap='BrBG',vmin=-0.20,vmax=0.20,edgecolor='#333333',linewidth=.45,missing_kwds={'color':'lightgrey'})
axs[1].set_title('Cropland NDVI anomaly\n2024–25 vs previous-season median',fontsize=12)
for ax in axs: ax.set_axis_off()
fig.suptitle('Syria | Rainfall deficit and vegetation response by governorate',fontsize=16,fontweight='bold')
fig.text(.5,.035,'NDVI stratified to cropland; strict-QA MODIS LST anomalies are provided in the companion table. Descriptive comparison, not causal attribution.',ha='center',fontsize=9)
plt.tight_layout(rect=[0,.06,1,.94]); fig.savefig(F/'syria_2024_25_rainfall_cropland_ndvi_linkage.png',dpi=220,bbox_inches='tight'); plt.close(fig)
print('OUTPUT CSV',R/'syria_2024_25_rain_ndvi_lst_governorate_linkage.csv')
print('OUTPUT MAP',F/'syria_2024_25_rainfall_cropland_ndvi_linkage.png')
print(out[['governorate','anomaly_pct','day_lst_strict_mean_c_anomaly_c','night_lst_strict_mean_c_anomaly_c','cropland_ndvi_anomaly','grassland_ndvi_anomaly']].sort_values('anomaly_pct').to_string(index=False))
