from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
import geopandas as gpd
from matplotlib.colors import Normalize

ROOT=Path(__file__).resolve().parents[1]
REPORT=ROOT/'outputs/reports'; FIG=ROOT/'outputs/figures/monthly_climate_vegetation'
FIG.mkdir(parents=True,exist_ok=True)
d=pd.read_csv(REPORT/'monthly_governorate_metrics.csv')
d['date']=pd.to_datetime(d['month']+'-01')
d=d[d['month_number'].isin([10,11,12,1,2,3,4])].copy()
d['winter_season']=np.where(d.month_number>=10,d.year,d.year-1)
# Paired QA filter is applied consistently to both variables.
q=d[(d.modis_valid_pixel_share_pct>=90)&(d.chirps_valid_cell_share_pct>=99)].copy()
season=q.groupby(['adm1_pcode','adm1_name','winter_season'],as_index=False).agg(
    valid_months=('month','nunique'),ndvi_winter_mean=('ndvi_mean','mean'),
    precipitation_monthly_mean_mm=('chirps_mean_mm','mean'))
season['season_label']=season.winter_season.astype(str)+'-'+(season.winter_season+1).astype(str).str[-2:]
season.to_csv(REPORT/'monthly_governorate_winter_seasons.csv',index=False)
# Use only seasons with at least 6 of 7 paired months for comparable climatology/trends.
complete=season[season.valid_months>=6].copy()
summary=complete.groupby(['adm1_pcode','adm1_name'],as_index=False).agg(
    qualifying_seasons=('winter_season','nunique'),mean_winter_ndvi=('ndvi_winter_mean','mean'),
    mean_monthly_precipitation_mm=('precipitation_monthly_mean_mm','mean'))
slopes=[]
for (code,name),g in complete.groupby(['adm1_pcode','adm1_name']):
    g=g.sort_values('winter_season')
    slopes.append({'adm1_pcode':code,'adm1_name':name,'ndvi_slope_per_decade':float(np.polyfit(g.winter_season,g.ndvi_winter_mean,1)[0]*10) if len(g)>=3 else np.nan,
                   'precip_monthly_slope_mm_per_decade':float(np.polyfit(g.winter_season,g.precipitation_monthly_mean_mm,1)[0]*10) if len(g)>=3 else np.nan,
                   'trend_seasons':len(g)})
summary=summary.merge(pd.DataFrame(slopes),on=['adm1_pcode','adm1_name'])
summary.to_csv(REPORT/'monthly_governorate_winter_summary.csv',index=False)
# COD-AB boundaries and explicit join by stable ADM1 p-code.
bound=gpd.read_file(ROOT/'data/external/hdx_cod_ab_syr/syr_admin1.geojson')
joined=bound.merge(summary.drop(columns=['adm1_name']),on='adm1_pcode',how='left',validate='one_to_one')
if joined.mean_winter_ndvi.isna().any(): raise ValueError('Missing governorate join(s) in NDVI map')
plt.rcParams.update({'font.size':9,'axes.titlesize':12,'figure.titlesize':15})
for field,title,cbar,out,cmap in [
 ('mean_winter_ndvi','Mean winter NDVI (Oct-Apr), 2001-02 to 2024-25','Mean NDVI','map_mean_winter_ndvi.png','YlGn'),
 ('mean_monthly_precipitation_mm','Mean monthly precipitation during winter (mm/month)','mm/month','map_mean_winter_precipitation.png','Blues')]:
    fig,ax=plt.subplots(figsize=(8,8))
    joined.plot(column=field,ax=ax,cmap=cmap,legend=True,edgecolor='#3b4650',linewidth=.55,
                legend_kwds={'label':cbar,'shrink':.68,'orientation':'horizontal','pad':.03},missing_kwds={'color':'lightgrey'})
    for _,r in joined.iterrows():
        pt=r.geometry.representative_point(); ax.annotate(r.adm1_name,xy=(pt.x,pt.y),ha='center',va='center',fontsize=6.5,color='#17212b')
    ax.set_title(title,pad=12); ax.set_axis_off(); fig.tight_layout()
    fig.savefig(FIG/out,dpi=240,bbox_inches='tight'); plt.close(fig)
# Lag association heatmap.
lag=pd.read_csv(REPORT/'monthly_governorate_lag_summary.csv').sort_values('adm1_name')
arr=lag[['r_same_month','r_lag1','r_lag2']].to_numpy()
fig,ax=plt.subplots(figsize=(8,6.5)); im=ax.imshow(arr,aspect='auto',cmap='RdYlBu_r',vmin=-1,vmax=1)
ax.set_xticks(range(3),['Same month','1-month lag','2-month lag'])
ax.set_yticks(range(len(lag)),lag.adm1_name)
for i in range(arr.shape[0]):
 for j in range(arr.shape[1]): ax.text(j,i,f'{arr[i,j]:.2f}',ha='center',va='center',fontsize=8)
ax.set_title('Rainfall–NDVI Pearson correlation by governorate and lag')
fig.colorbar(im,ax=ax,label='Pearson r',shrink=.8); fig.tight_layout()
fig.savefig(FIG/'rainfall_ndvi_lag_heatmap.png',dpi=240,bbox_inches='tight'); plt.close(fig)
# Small-multiple time series of seasonal NDVI; each line remains governorate-specific.
fig,axs=plt.subplots(4,4,figsize=(13,10),sharex=True,sharey=True)
for ax,((code,name),g) in zip(axs.flat,complete.groupby(['adm1_pcode','adm1_name'])):
 g=g.sort_values('winter_season'); ax.plot(g.winter_season,g.ndvi_winter_mean,linewidth=1.1,marker='o',markersize=2.2)
 ax.set_title(name,fontsize=9); ax.grid(alpha=.2); ax.tick_params(labelsize=7)
for ax in axs.flat[len(complete.groupby(['adm1_pcode','adm1_name'])):]: ax.axis('off')
fig.suptitle('Governorate winter NDVI trajectories (seasons with ≥6 valid paired months)',y=.995)
fig.supxlabel('Winter season start year'); fig.supylabel('Mean NDVI')
fig.tight_layout(); fig.savefig(FIG/'governorate_winter_ndvi_timeseries.png',dpi=220,bbox_inches='tight'); plt.close(fig)
# Reproducibility and interpretive caveats.
notes='''# Monthly climate–vegetation analysis (Syria)\n\n## Data and period\nMonthly CHIRPS v3 precipitation (mm/month) and MODIS Terra MOD13Q1.061 NDVI were summarized for 14 COD-AB ADM1 governorates from October 2001 through April 2025 (168 months). Winter seasons are October–April. MODIS monthly NDVI is a weighted average of QA-valid 16-day composites, not a reconstruction of daily NDVI. STAC end timestamps are converted to half-open intervals by adding one second; alternate processing versions for the same tile/acquisition start are deduplicated by retaining the latest-created item. Where adjacent composite intervals overlap, the shared interval is split at its midpoint so no calendar instant contributes more than once. CHIRPS governorate means use cosine(latitude) cell-area weights on the EPSG:4326 grid.\n\n## Quality control\nPaired analyses retain monthly records with MODIS valid-pixel share ≥90% and CHIRPS valid-cell share ≥99%. Seasonal summaries require at least 6 of 7 winter months after this paired filter. The raw monthly table is retained separately and includes all 2,352 governorate-month records; it is not itself a fully quality-filtered analysis table.\n\n## Outputs\n- `monthly_governorate_winter_seasons.csv`: governorate × winter season values and valid-month counts.\n- `monthly_governorate_winter_summary.csv`: climatological summaries and descriptive linear slopes.\n- `map_mean_winter_ndvi.png` and `map_mean_winter_precipitation.png`: COD-AB ADM1 maps.\n- `rainfall_ndvi_lag_heatmap.png`: within-winter Pearson correlations at 0, 1 and 2 month rainfall lags.\n- `governorate_winter_ndvi_timeseries.png`: governorate seasonal NDVI trajectories.\n- `modis_monthly_temporal_weight_audit.csv` and its JSON summary: post-rebuild QA of all 336 MODIS monthly temporal-weight rasters.\n\n## Interpretation and limitations\nThese are descriptive remote-sensing summaries, not a calibrated hydrological model. Correlations do not establish causation. Lag correlations are calculated within each winter season and do not bridge the April–October dry-season gap. Seasonal trends are unadjusted descriptive linear slopes, without significance testing or causal attribution. COD-AB boundaries are an analytical reference, not legal boundaries. CHIRPS is gridded precipitation, not station observations; MODIS NDVI is a vegetation proxy, not direct biomass or crop yield. Sparse valid MODIS coverage can reduce seasonal sample counts in some governorates; consult the valid-month field before comparing them.\n'''
(ROOT/'docs').mkdir(exist_ok=True)
(ROOT/'docs/MONTHLY_CLIMATE_VEGETATION.md').write_text(notes,encoding='utf-8')
print('SEASON_ROWS',len(season),'QUALIFYING_ROWS',len(complete),'GOVERNORATES',summary.adm1_pcode.nunique())
print(summary.round(4).to_string(index=False))
print('FIGURES',*[str(p.relative_to(ROOT)) for p in sorted(FIG.glob('*.png'))],sep='\n')
