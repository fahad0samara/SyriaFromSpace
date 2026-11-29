from pathlib import Path
import numpy as np,pandas as pd
from scipy.stats import spearmanr,pearsonr
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
ROOT=Path(__file__).resolve().parents[1]; R=ROOT/'outputs'/'reports'; F=ROOT/'outputs'/'figures'
scenarios=['w025_r250','w050_r100','w050_r250','w050_r500','w075_r250']
metrics=['slope_mean_deg','slope_median_deg','slope_p90_deg','slope_fraction_gt5deg','slope_fraction_gt15deg','tri_median_m','tri_p90_m','roughness_sd_median_m','roughness_sd_p90_m','elevation_relief_p90_p10_m']
season=pd.read_csv(R/'chirps_merra2_wet_season_point_totals.csv')
if len(season)!=76*24 or season.season_year.nunique()!=24: raise RuntimeError('Expected 76 locations x 24 seasons')
season['ratio_check']=season.chirps_total_mm/season.merra2_total_mm
if not np.allclose(season.ratio,season.ratio_check,rtol=0,atol=1e-12): raise RuntimeError('Seasonal ratio integrity check failed')
location=(season.groupby(['lon','lat']).agg(median_seasonal_ratio=('ratio','median'),median_difference_mm=('difference_mm','median'),median_chirps_total_mm=('chirps_total_mm','median'),median_merra2_total_mm=('merra2_total_mm','median')).reset_index())
location['ratio_of_medians']=location.median_chirps_total_mm/location.median_merra2_total_mm
location.to_csv(R/'terrain_scale_precipitation_location_responses.csv',index=False)
summary=[]; seasonal_rows=[]; block_rows=[]; all_frames=[]
rng=np.random.default_rng(20261129)
for product in ['copernicus','nasadem']:
 for scenario in scenarios:
  path=R/f'terrain_scale_{scenario}_{product}.csv'
  if not path.exists(): raise FileNotFoundError(path)
  terrain=pd.read_csv(path)
  if len(terrain)!=76 or terrain[['lon','lat']].duplicated().any(): raise RuntimeError(f'{path.name}: invalid site coverage')
  if terrain.coverage_fraction.min()<.98: raise RuntimeError(f'{path.name}: coverage below 98%')
  data=terrain.merge(location,on=['lon','lat'],validate='one_to_one')
  if len(data)!=76: raise RuntimeError('Spatial join lost sites')
  data['block_1deg']=np.floor(data.lon).astype(str)+'_'+np.floor(data.lat).astype(str)
  all_frames.append(data)
  for metric in metrics:
   for response in ['median_seasonal_ratio','ratio_of_medians','median_difference_mm']:
    summary.append({'dem_product':product,'scenario':scenario,'window_width_deg':float(terrain.window_width_deg.iloc[0]),'resolution_m':int(terrain.target_resolution_m.iloc[0]),'terrain_metric':metric,'response':response,'n_locations':76,'spearman_rho':spearmanr(data[metric],data[response]).statistic,'pearson_r':pearsonr(data[metric],data[response]).statistic,'median_terrain':data[metric].median(),'min_coverage':data.coverage_fraction.min(),'median_coverage':data.coverage_fraction.median()})
  # Seasonal spatial associations, preserving the 76-location sample per season.
  for yr,g in season.groupby('season_year'):
   g=g.merge(terrain[['lon','lat']+metrics],on=['lon','lat'],validate='one_to_one')
   for metric in ['slope_median_deg','slope_p90_deg','tri_median_m','roughness_sd_median_m']:
    seasonal_rows.append({'dem_product':product,'scenario':scenario,'season_year':int(yr),'terrain_metric':metric,'n_locations':len(g),'spearman_ratio':spearmanr(g[metric],g.ratio).statistic,'spearman_difference':spearmanr(g[metric],g.difference_mm).statistic})
  # Spatial block bootstrap: resample 1-degree spatial blocks, not individual point-seasons.
  groups=[g.index.to_numpy() for _,g in data.groupby('block_1deg')]
  for metric in ['slope_median_deg','slope_p90_deg','tri_median_m','roughness_sd_median_m']:
   x=data[metric].to_numpy()
   for response in ['median_seasonal_ratio','ratio_of_medians']:
    y=data[response].to_numpy(); vals=[]
    for _ in range(2000):
     selected=rng.integers(0,len(groups),size=len(groups)); ix=np.concatenate([groups[j] for j in selected])
     if np.ptp(x[ix])>0 and np.ptp(y[ix])>0: vals.append(spearmanr(x[ix],y[ix]).statistic)
    block_rows.append({'dem_product':product,'scenario':scenario,'terrain_metric':metric,'response':response,'n_blocks':len(groups),'observed_spearman':spearmanr(x,y).statistic,'bootstrap_median':float(np.median(vals)),'bootstrap_2_5pct':float(np.quantile(vals,.025)),'bootstrap_97_5pct':float(np.quantile(vals,.975)),'bootstrap_positive_share':float(np.mean(np.asarray(vals)>0)),'n_bootstrap':len(vals),'seed':20261129})
summary=pd.DataFrame(summary); summary.to_csv(R/'terrain_scale_sensitivity_associations.csv',index=False)
seasonal=pd.DataFrame(seasonal_rows); seasonal.to_csv(R/'terrain_scale_sensitivity_seasonal.csv',index=False)
blocks=pd.DataFrame(block_rows); blocks.to_csv(R/'terrain_scale_sensitivity_spatial_block_bootstrap.csv',index=False)
# Across-scenario rank stability for each DEM and terrain metric.
frames=pd.concat(all_frames,ignore_index=True); stability=[]
for product in ['copernicus','nasadem']:
 for metric in ['slope_median_deg','slope_p90_deg','tri_median_m','roughness_sd_median_m']:
  ref=frames[(frames.dem_product==product)&(frames.scenario=='w050_r250')].sort_values(['lat','lon'])
  for scenario in scenarios:
   other=frames[(frames.dem_product==product)&(frames.scenario==scenario)].sort_values(['lat','lon'])
   stability.append({'dem_product':product,'reference_scenario':'w050_r250','scenario':scenario,'terrain_metric':metric,'spearman_vs_reference':spearmanr(ref[metric],other[metric]).statistic,'median_absolute_difference':float(np.median(np.abs(ref[metric].to_numpy()-other[metric].to_numpy())))})
pd.DataFrame(stability).to_csv(R/'terrain_scale_sensitivity_rank_stability.csv',index=False)
# Compact visual summary: terrain-to-ratio rank association across scales.
for metric,label in [('slope_median_deg','Median slope'),('slope_p90_deg','90th-percentile slope'),('tri_median_m','Median TRI')]:
 fig,ax=plt.subplots(figsize=(9,5.5))
 for product,legend in [('copernicus','Copernicus DEM GLO-30'),('nasadem','NASADEM')]:
  d=summary[(summary.dem_product==product)&(summary.terrain_metric==metric)&(summary.response=='median_seasonal_ratio')]
  ax.plot(d.scenario,d.spearman_rho,marker='o',label=legend)
 ax.axhline(0,color='black',linewidth=.8); ax.set_ylim(-1,1); ax.set_ylabel('Spearman ρ across 76 locations'); ax.set_xlabel('Window / target-grid scenario'); ax.set_title(f'Scale sensitivity: {label} vs median seasonal CHIRPS/MERRA-2 ratio'); ax.grid(alpha=.2); ax.legend(frameon=False); fig.tight_layout(); fig.savefig(F/f'terrain_scale_sensitivity_{metric}.png',dpi=300); plt.close(fig)
print('ASSOCIATION SUMMARY (slope median and TRI):')
print(summary[(summary.terrain_metric.isin(['slope_median_deg','tri_median_m']))&(summary.response.isin(['median_seasonal_ratio','ratio_of_medians']))][['dem_product','scenario','terrain_metric','response','spearman_rho','pearson_r','min_coverage']].to_string(index=False))
print('BLOCK INTERVALS:')
print(blocks[(blocks.terrain_metric=='slope_median_deg')].to_string(index=False))
print('SEASONAL SLOPE SUMMARY:')
print(seasonal[seasonal.terrain_metric=='slope_median_deg'].groupby(['dem_product','scenario']).spearman_ratio.agg(['median','min','max']).to_string())
