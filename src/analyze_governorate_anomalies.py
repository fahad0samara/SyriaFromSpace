from pathlib import Path
import numpy as np, pandas as pd
ROOT=Path(__file__).resolve().parents[1]
REPORT=ROOT/'outputs/reports'; FIG=ROOT/'outputs/figures/monthly_climate_vegetation'
monthly=pd.read_csv(REPORT/'monthly_governorate_metrics.csv')
required={'month','year','month_number','adm1_name','adm1_pcode','ndvi_mean','chirps_mean_mm','modis_valid_pixel_share_pct','chirps_valid_cell_share_pct'}
missing=required-set(monthly.columns)
if missing: raise ValueError(f'Missing fields: {sorted(missing)}')
monthly=monthly[monthly.month_number.isin([10,11,12,1,2,3,4])].copy()
monthly['year']=monthly.year.astype(int); monthly['month_number']=monthly.month_number.astype(int)
monthly['winter_season']=np.where(monthly.month_number>=10,monthly.year,monthly.year-1).astype(int)
monthly['paired_valid']=(monthly.modis_valid_pixel_share_pct>=90)&(monthly.chirps_valid_cell_share_pct>=99)&monthly.ndvi_mean.notna()&monthly.chirps_mean_mm.notna()
# Calendar-month climatology is calculated independently for each governorate and month, using quality-screened observations.
q=monthly[monthly.paired_valid].copy()
clim=q.groupby(['adm1_pcode','adm1_name','month_number'],as_index=False).agg(
    ndvi_climatology=('ndvi_mean','mean'),ndvi_sd=('ndvi_mean','std'),ndvi_n=('ndvi_mean','count'),
    precipitation_climatology_mm=('chirps_mean_mm','mean'),precipitation_sd_mm=('chirps_mean_mm','std'),precipitation_n=('chirps_mean_mm','count'))
q=q.merge(clim,on=['adm1_pcode','adm1_name','month_number'],how='left',validate='many_to_one')
q['ndvi_anomaly']=q.ndvi_mean-q.ndvi_climatology
q['precipitation_anomaly_mm']=q.chirps_mean_mm-q.precipitation_climatology_mm
q['ndvi_zscore']=np.where(q.ndvi_sd>0,q.ndvi_anomaly/q.ndvi_sd,np.nan)
q['precipitation_zscore']=np.where(q.precipitation_sd_mm>0,q.precipitation_anomaly_mm/q.precipitation_sd_mm,np.nan)
# Seasonal summaries are means of monthly anomalies / standardized anomalies, never sums of monthly precipitation.
season=q.groupby(['adm1_pcode','adm1_name','winter_season'],as_index=False).agg(
    valid_months=('month','nunique'),ndvi_anomaly_mean=('ndvi_anomaly','mean'),ndvi_zscore_mean=('ndvi_zscore','mean'),
    precipitation_anomaly_mm_mean=('precipitation_anomaly_mm','mean'),precipitation_zscore_mean=('precipitation_zscore','mean'),
    ndvi_monthly_sd_mean=('ndvi_sd','mean'),precipitation_monthly_sd_mean=('precipitation_sd_mm','mean'))
season['season_label']=season.winter_season.astype(str)+'-'+(season.winter_season+1).astype(str).str[-2:]
# Standardize the season-mean anomalies across qualifying winters within each governorate.
eligible=season[season.valid_months>=6].copy()
season_ref=eligible.groupby(['adm1_pcode','adm1_name'],as_index=False).agg(
    ndvi_season_anomaly_mean=('ndvi_anomaly_mean','mean'),ndvi_season_anomaly_sd=('ndvi_anomaly_mean','std'),
    precipitation_season_anomaly_mean=('precipitation_anomaly_mm_mean','mean'),precipitation_season_anomaly_sd=('precipitation_anomaly_mm_mean','std'))
season=season.merge(season_ref,on=['adm1_pcode','adm1_name'],how='left',validate='many_to_one')
# Correct seasonal standardization: center the seasonal anomaly against the mean of
# qualifying seasons before dividing by the sample standard deviation.
season['ndvi_seasonal_zscore']=np.where(season.ndvi_season_anomaly_sd>0,(season.ndvi_anomaly_mean-season.ndvi_season_anomaly_mean)/season.ndvi_season_anomaly_sd,np.nan)
season['precipitation_seasonal_zscore']=np.where(season.precipitation_season_anomaly_sd>0,(season.precipitation_anomaly_mm_mean-season.precipitation_season_anomaly_mean)/season.precipitation_season_anomaly_sd,np.nan)
season['anomaly_pattern']=np.select([
    (season.ndvi_seasonal_zscore>=1)&(season.precipitation_seasonal_zscore<=-1),
    (season.ndvi_seasonal_zscore<=-1)&(season.precipitation_seasonal_zscore>=1),
    (season.ndvi_seasonal_zscore>=1)&(season.precipitation_seasonal_zscore>=1),
    (season.ndvi_seasonal_zscore<=-1)&(season.precipitation_seasonal_zscore<=-1),
    (season.ndvi_seasonal_zscore.abs()<0.5)&(season.precipitation_seasonal_zscore.abs()<0.5)],
    ['Greener-than-usual / drier-than-usual','Less-green-than-usual / wetter-than-usual','Greener-than-usual / wetter-than-usual','Less-green-than-usual / drier-than-usual','Both near usual'],'Mixed or moderate')
season.loc[season.valid_months<6,['ndvi_anomaly_mean','ndvi_zscore_mean','precipitation_anomaly_mm_mean','precipitation_zscore_mean','ndvi_seasonal_zscore','precipitation_seasonal_zscore','anomaly_pattern']]=[np.nan,np.nan,np.nan,np.nan,np.nan,np.nan,'Insufficient paired months']
season.to_csv(REPORT/'governorate_winter_anomalies.csv',index=False,float_format='%.6f')
complete=season[season.valid_months>=6].copy()
summary=complete.groupby(['adm1_pcode','adm1_name'],as_index=False).agg(
    qualifying_seasons=('winter_season','count'),
    extreme_divergence_seasons=('anomaly_pattern',lambda x:int(x.isin(['Greener-than-usual / drier-than-usual','Less-green-than-usual / wetter-than-usual']).sum())),
    lowest_ndvi_anomaly_season=('ndvi_seasonal_zscore',lambda x:complete.loc[x.idxmin(),'season_label']),
    lowest_ndvi_seasonal_zscore=('ndvi_seasonal_zscore','min'),
    highest_ndvi_anomaly_season=('ndvi_seasonal_zscore',lambda x:complete.loc[x.idxmax(),'season_label']),
    highest_ndvi_seasonal_zscore=('ndvi_seasonal_zscore','max'),
    driest_anomaly_season=('precipitation_seasonal_zscore',lambda x:complete.loc[x.idxmin(),'season_label']),
    driest_precipitation_seasonal_zscore=('precipitation_seasonal_zscore','min'),
    wettest_anomaly_season=('precipitation_seasonal_zscore',lambda x:complete.loc[x.idxmax(),'season_label']),
    wettest_precipitation_seasonal_zscore=('precipitation_seasonal_zscore','max'))
summary.to_csv(REPORT/'governorate_anomaly_summary.csv',index=False,float_format='%.6f')
# Monthly anomaly table preserves each valid monthly observation and its calendar-month reference.
monthly_out=q[['month','year','month_number','winter_season','adm1_name','adm1_pcode','ndvi_mean','ndvi_climatology','ndvi_anomaly','ndvi_zscore','chirps_mean_mm','precipitation_climatology_mm','precipitation_anomaly_mm','precipitation_zscore','modis_valid_pixel_share_pct','chirps_valid_cell_share_pct','ndvi_n','precipitation_n']]
monthly_out.to_csv(REPORT/'governorate_monthly_anomalies.csv',index=False,float_format='%.6f')
# Diagnostics: expected seasonal coverage, finite z-scores, no p-values/causal inference.
assert len(season)==336 and complete.shape[0]>0 and monthly_out.shape[0]>0
assert season.loc[season.valid_months>=6,'ndvi_seasonal_zscore'].notna().all()
assert season.loc[season.valid_months>=6,'precipitation_seasonal_zscore'].notna().all()
assert monthly_out.groupby(['adm1_pcode','month_number']).size().max()<=24
# Visual summaries: seasonal NDVI anomaly heatmap and latest-season COD-AB maps.
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import geopandas as gpd
FIG.mkdir(parents=True,exist_ok=True)
order=sorted(complete.adm1_name.unique())
pivot=complete.pivot(index='adm1_name',columns='season_label',values='ndvi_seasonal_zscore').reindex(order)
fig,ax=plt.subplots(figsize=(15,7))
im=ax.imshow(pivot.to_numpy(),aspect='auto',cmap='RdYlGn',vmin=-2,vmax=2)
ax.set_yticks(range(len(pivot.index)),pivot.index)
ax.set_xticks(range(len(pivot.columns)),pivot.columns,rotation=60,ha='right')
ax.set_title('Winter NDVI anomaly by governorate (seasonal standardized anomaly)')
ax.set_xlabel('Winter season');ax.set_ylabel('Governorate')
fig.colorbar(im,ax=ax,label='Seasonal NDVI anomaly (z-score)',shrink=.8)
fig.tight_layout();fig.savefig(FIG/'governorate_winter_anomaly_heatmap.png',dpi=220,bbox_inches='tight');plt.close(fig)
latest=int(complete.winter_season.max())
latest_data=complete[complete.winter_season==latest].copy()
bound=gpd.read_file(ROOT/'data/external/hdx_cod_ab_syr/syr_admin1.geojson')
joined=bound.merge(latest_data,on='adm1_pcode',how='left',validate='one_to_one')
for field,title,cbar,out,cmap,vmin,vmax in [
 ('ndvi_seasonal_zscore',f'Winter NDVI anomaly ({latest}-{str(latest+1)[-2:]})','Seasonal NDVI z-score','latest_winter_ndvi_anomaly.png','RdYlGn',-2,2),
 ('precipitation_seasonal_zscore',f'Winter precipitation anomaly ({latest}-{str(latest+1)[-2:]})','Seasonal precipitation z-score','latest_winter_precipitation_anomaly.png','BrBG',-2,2)]:
 fig,ax=plt.subplots(figsize=(8,8));joined.plot(column=field,ax=ax,cmap=cmap,vmin=vmin,vmax=vmax,legend=True,edgecolor='#3b4650',linewidth=.55,legend_kwds={'label':cbar,'shrink':.7,'orientation':'horizontal','pad':.03},missing_kwds={'color':'lightgrey','label':'Insufficient paired months'})
 for _,r in joined.iterrows():
  if r.geometry is not None:
   pt=r.geometry.representative_point();ax.annotate(r.adm1_name_x,xy=(pt.x,pt.y),ha='center',va='center',fontsize=6)
 ax.set_title(title);ax.set_axis_off();fig.tight_layout();fig.savefig(FIG/out,dpi=240,bbox_inches='tight');plt.close(fig)
print('LATEST_SEASON',latest,'LATEST_COVERAGE',len(latest_data))
notes='''# Governorate climate-vegetation anomalies

## Method
Monthly MODIS NDVI and CHIRPS precipitation observations are screened using MODIS valid-pixel share >=90% and CHIRPS valid-cell share >=99%. For each governorate and calendar month separately, the reference climatology is the arithmetic mean across all quality-screened years available in October-April 2001-2025. Monthly anomalies are observed minus that calendar-month mean. Monthly standardized anomalies divide the anomaly by the sample standard deviation for the same governorate and calendar month.

Winter-season values are arithmetic means of monthly anomalies across paired valid months. A season is eligible only when at least 6 of 7 October-April months pass the paired quality screen. The seasonal-mean anomaly is then centered by subtracting the mean seasonal anomaly across qualifying winters for that governorate, and divided by the sample standard deviation across those same qualifying winters. Precipitation anomalies are expressed as mm/month and are not seasonal totals.

## Divergence labels
A label of greener-than-usual/drier-than-usual requires the standardized seasonal-mean NDVI anomaly >= +1 and precipitation anomaly <= -1; the reverse requires <= -1 and >= +1. These are screening thresholds, not significance tests. Other seasons are labelled as co-directional, near-usual, or mixed/moderate.

## Outputs
- `governorate_monthly_anomalies.csv`: monthly anomalies and calendar-month reference climatology for each paired-valid observation.
- `governorate_winter_anomalies.csv`: 336 governorate-season records with valid-month counts and seasonal anomalies.
- `governorate_anomaly_summary.csv`: governorate-level summary of qualifying seasons and extreme divergence counts.
- `governorate_winter_anomaly_heatmap.png`: standardized NDVI seasonal anomalies by governorate and winter.
- `latest_winter_ndvi_anomaly.png` and `latest_winter_precipitation_anomaly.png`: COD-AB maps for the latest eligible winter.

## Limitations
The monthly climatology uses the full study period, not an independent fixed climate-normal period; trends within the period therefore influence the reference mean and standard deviation. Seasonal z-scores are centered within each governorate using qualifying winters and are descriptive; they may be sensitive to skewed precipitation distributions, changing variance, and the chosen reference period. They are not formal test statistics. Satellite NDVI is a vegetation proxy, and CHIRPS is gridded precipitation rather than gauge observations. The analysis does not establish that rainfall caused vegetation anomalies.
'''
(ROOT/'docs/GOVERNORATE_ANOMALIES.md').write_text(notes,encoding='utf-8')
print('MONTHLY_VALID',len(monthly_out),'SEASON_RECORDS',len(season),'QUALIFYING',len(complete),'GOVERNORATES',summary.adm1_pcode.nunique())
print('PATTERNS',complete.anomaly_pattern.value_counts().to_dict())
print('SUMMARY')
print(summary.round(3).to_string(index=False))

