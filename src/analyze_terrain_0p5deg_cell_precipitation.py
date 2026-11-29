from pathlib import Path
import numpy as np,pandas as pd
from scipy.stats import spearmanr,pearsonr
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
ROOT=Path(__file__).resolve().parents[1]; R=ROOT/'outputs'/'reports'; F=ROOT/'outputs'/'figures'
metrics=['slope_mean_deg','slope_median_deg','slope_p90_deg','slope_fraction_gt5deg','slope_fraction_gt15deg','slope_fraction_gt30deg','tri_median_m','tri_p90_m','roughness_sd_median_m','roughness_sd_p90_m','elevation_relief_p90_p10_m']
loc=pd.read_csv(R/'chirps_merra2_location_median_by_elevation.csv')[['lon','lat','median_ratio','median_difference_mm']]
season=pd.read_csv(R/'chirps_merra2_wet_season_point_totals.csv')
if len(season)!=1824 or season.season_year.nunique()!=24: raise RuntimeError('Expected complete 76x24 seasonal rainfall panel')
season['ratio_check']=season.chirps_total_mm/season.merra2_total_mm
season['difference_check']=season.chirps_total_mm-season.merra2_total_mm
if not np.allclose(season.ratio,season.ratio_check,rtol=0,atol=1e-12): raise RuntimeError('Seasonal ratio consistency check failed')
all_summaries=[]; seasonal_summaries=[]; block_summaries=[]
rng=np.random.default_rng(20261129)
for product in ['copernicus','nasadem']:
    terrain=pd.read_csv(R/f'terrain_0p5deg_cell_syria_{product}.csv')
    data=terrain.merge(loc,on=['lon','lat'],validate='one_to_one')
    if len(data)!=76 or data.coverage_fraction.min()<.995: raise RuntimeError(f'{product}: incomplete terrain coverage')
    data['block_1deg']=np.floor(data.lon).astype(str)+'_'+np.floor(data.lat).astype(str)
    data['block_2deg']=np.floor(data.lon/2).astype(str)+'_'+np.floor(data.lat/2).astype(str)
    for metric in metrics:
        for response in ['median_ratio','median_difference_mm']:
            rho=spearmanr(data[metric],data[response]).statistic
            pr=pearsonr(data[metric],data[response]).statistic
            all_summaries.append({'dem_product':product,'terrain_metric':metric,'response':response,'n_locations':76,'spearman_rho':rho,'pearson_r':pr,'terrain_median':data[metric].median(),'terrain_q25':data[metric].quantile(.25),'terrain_q75':data[metric].quantile(.75)})
    # Season-by-season spatial correlations, no pseudo-replication across seasons.
    for yr,g in season.groupby('season_year'):
        g=g.merge(terrain[['lon','lat']+metrics],on=['lon','lat'],validate='one_to_one')
        for metric in metrics:
            for response in ['ratio','difference_mm']:
                seasonal_summaries.append({'dem_product':product,'season_year':int(yr),'terrain_metric':metric,'response':response,'n_locations':len(g),'spearman_rho':spearmanr(g[metric],g[response]).statistic})
    # Spatial block bootstrap of location-level long-run median responses.
    for block_col,width in [('block_1deg',1),('block_2deg',2)]:
        groups=[g.index.to_numpy() for _,g in data.groupby(block_col)]
        for metric in ['slope_median_deg','slope_p90_deg','slope_fraction_gt15deg','tri_median_m','tri_p90_m','elevation_relief_p90_p10_m']:
            x=data[metric].to_numpy(); y=data.median_ratio.to_numpy(); obs=spearmanr(x,y).statistic; vals=[]
            for _ in range(5000):
                selected=rng.integers(0,len(groups),size=len(groups)); ix=np.concatenate([groups[j] for j in selected])
                if np.ptp(x[ix])>0 and np.ptp(y[ix])>0: vals.append(spearmanr(x[ix],y[ix]).statistic)
            block_summaries.append({'dem_product':product,'block_width_deg':width,'n_blocks':len(groups),'terrain_metric':metric,'response':'median_ratio','observed_spearman':obs,'bootstrap_median':float(np.median(vals)),'bootstrap_2_5pct':float(np.quantile(vals,.025)),'bootstrap_97_5pct':float(np.quantile(vals,.975)),'bootstrap_positive_share':float(np.mean(np.array(vals)>0)),'n_bootstrap':len(vals),'seed':20261129})
    data.to_csv(R/f'terrain_0p5deg_cell_precipitation_association_{product}.csv',index=False)
summary=pd.DataFrame(all_summaries); summary.to_csv(R/'terrain_0p5deg_cell_precipitation_association_summary.csv',index=False)
seasonal=pd.DataFrame(seasonal_summaries); seasonal.to_csv(R/'terrain_0p5deg_cell_seasonal_associations.csv',index=False)
seasonal_summary=(seasonal.groupby(['dem_product','terrain_metric','response']).agg(n_seasons=('season_year','nunique'),median_spearman=('spearman_rho','median'),min_spearman=('spearman_rho','min'),max_spearman=('spearman_rho','max'),positive_seasons=('spearman_rho',lambda x:int((x>0).sum())),negative_seasons=('spearman_rho',lambda x:int((x<0).sum())),abs_rho_ge_0_3_seasons=('spearman_rho',lambda x:int((x.abs()>=.3).sum()))).reset_index())
seasonal_summary.to_csv(R/'terrain_0p5deg_cell_seasonal_association_summary.csv',index=False)
blocks=pd.DataFrame(block_summaries); blocks.to_csv(R/'terrain_0p5deg_cell_spatial_block_bootstrap.csv',index=False)
# Cross-product terrain metric rank agreement on the 76 matched cells.
cp=pd.read_csv(R/'terrain_0p5deg_cell_syria_copernicus.csv'); na=pd.read_csv(R/'terrain_0p5deg_cell_syria_nasadem.csv')
pair=cp.merge(na,on=['lon','lat'],suffixes=('_copdem','_nasadem'),validate='one_to_one'); pair.to_csv(R/'terrain_0p5deg_cell_cross_dem_agreement.csv',index=False)
agree=[]
for m in metrics:
    a=pair[f'{m}_copdem']; b=pair[f'{m}_nasadem']
    agree.append({'terrain_metric':m,'n_cells':len(pair),'spearman_copdem_nasadem':spearmanr(a,b).statistic,'pearson_copdem_nasadem':pearsonr(a,b).statistic,'median_absolute_difference':np.median(np.abs(a-b))})
agree=pd.DataFrame(agree); agree.to_csv(R/'terrain_0p5deg_cell_cross_dem_agreement_summary.csv',index=False)
# Figures: matched scale, no claim of causality.
for metric,xlabel,name in [('slope_median_deg','Median slope within 0.5° Syria cell (degrees)','slope'),('slope_p90_deg','90th percentile slope within 0.5° Syria cell (degrees)','slope_p90'),('tri_median_m','Median 3×3 Riley TRI on 250m DEM (m)','tri')]:
    fig,ax=plt.subplots(figsize=(8,5.5))
    for prod,label in [('copernicus','Copernicus DEM GLO-30'),('nasadem','NASADEM')]:
        d=pd.read_csv(R/f'terrain_0p5deg_cell_precipitation_association_{prod}.csv')
        ax.scatter(d[metric],d.median_ratio,s=34,alpha=.72,label=label)
    ax.axhline(1,linestyle='--',linewidth=1); ax.set_xlabel(xlabel); ax.set_ylabel('24-season median CHIRPS / MERRA-2 ratio')
    ax.set_title(f'Cell-scale terrain and precipitation-product ratio (76 sites): {name}')
    ax.legend(frameon=False); ax.grid(alpha=.2); fig.tight_layout(); fig.savefig(F/f'terrain_0p5deg_cell_{name}_vs_precip_ratio.png',dpi=300); plt.close(fig)
# Seasonal correlations for median cell slope.
fig,ax=plt.subplots(figsize=(9,5.5))
for prod,label in [('copernicus','Copernicus DEM GLO-30'),('nasadem','NASADEM')]:
    d=seasonal[(seasonal.dem_product==prod)&(seasonal.terrain_metric=='slope_median_deg')&(seasonal.response=='ratio')]
    ax.plot(d.season_year,d.spearman_rho,marker='o',label=label)
ax.axhline(0,color='black',linewidth=.8); ax.axhline(.3,color='grey',linestyle='--',linewidth=.7); ax.axhline(-.3,color='grey',linestyle='--',linewidth=.7)
ax.set_xlabel('Wet-season ending year'); ax.set_ylabel('Spearman correlation across 76 cells')
ax.set_title('Seasonal association: cell-median slope vs CHIRPS/MERRA-2 ratio'); ax.legend(frameon=False); ax.grid(alpha=.2); fig.tight_layout(); fig.savefig(F/'terrain_0p5deg_cell_slope_seasonal_association.png',dpi=300); plt.close(fig)
print('ASSOCIATIONS (selected)\n',summary[summary.terrain_metric.isin(['slope_median_deg','slope_p90_deg','slope_fraction_gt15deg','tri_median_m','tri_p90_m','elevation_relief_p90_p10_m'])].to_string(index=False))
print('SEASONAL SLOPE\n',seasonal_summary[(seasonal_summary.terrain_metric=='slope_median_deg')&(seasonal_summary.response=='ratio')].to_string(index=False))
print('BLOCK BOOTSTRAP\n',blocks[blocks.terrain_metric.isin(['slope_median_deg','tri_median_m'])].to_string(index=False))
print('DEM AGREEMENT\n',agree.to_string(index=False))
