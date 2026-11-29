from pathlib import Path
import numpy as np,pandas as pd
from scipy.stats import spearmanr,pearsonr,mannwhitneyu
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
R=Path('outputs/reports'); F=Path('outputs/figures')
cp=pd.read_csv(R/'three_product_sample_copernicus_terrain_metrics.csv')
na=pd.read_csv(R/'three_product_sample_nasadem_terrain_metrics.csv')
loc=pd.read_csv(R/'chirps_merra2_location_median_by_elevation.csv')
month=pd.read_csv(R/'chirps_nasa_power_merra2_point_month_comparison.csv')
cop_elev=pd.read_csv(R/'three_product_sample_copdem_glo30_elevation.csv')[['lon','lat','copdem_glo30_dsm_elevation_m']]
nas_elev=pd.read_csv(R/'three_product_sample_nasadem_elevation.csv')[['lon','lat','nasadem_elevation_m']]
base=cp.merge(na,on=['lon','lat'],suffixes=('_copdem','_nasadem'),validate='one_to_one').merge(loc[['lon','lat','median_ratio','median_difference_mm','n_seasons']],on=['lon','lat'],validate='one_to_one').merge(cop_elev,on=['lon','lat'],validate='one_to_one').merge(nas_elev,on=['lon','lat'],validate='one_to_one')
if len(base)!=76: raise RuntimeError('76-site join failed')
# seasonal sums, Oct-Apr, season year named by ending year
month['year']=month.month.str[:4].astype(int); month['mon']=month.month.str[5:7].astype(int)
month=month[month.mon.isin([10,11,12,1,2,3,4])].copy()
month['season_year']=month.year+month.mon.isin([10,11,12]).astype(int)
season=(month.groupby(['lon','lat','season_year'],as_index=False).agg(chirps_season_mm=('chirps_mm','sum'),merra2_season_mm=('power_precip_mm','sum'),n_months=('month','nunique')))
season['ratio']=season.chirps_season_mm/season.merra2_season_mm
season['difference_mm']=season.chirps_season_mm-season.merra2_season_mm
if len(season)!=76*24 or not (season.n_months==7).all(): raise RuntimeError(f'Incomplete seasonal panel: {len(season)}')
season=season.merge(base[['lon','lat','slope_horn_3x3_deg_copdem','tri_riley_3x3_m_copdem','local_roughness_sd_3x3_m_copdem','tpi_3x3_m_copdem','slope_horn_3x3_deg_nasadem','tri_riley_3x3_m_nasadem','local_roughness_sd_3x3_m_nasadem','tpi_3x3_m_nasadem','copdem_glo30_dsm_elevation_m','nasadem_elevation_m','median_ratio','median_difference_mm']],on=['lon','lat'],validate='many_to_one')
season.to_csv(R/'chirps_merra2_point_season_terrain_panel.csv',index=False)
metrics=['slope_horn_3x3_deg','tri_riley_3x3_m','local_roughness_sd_3x3_m','tpi_3x3_m']
rows=[]
for metric in metrics:
 for product in ['copdem','nasadem']:
  x=base[f'{metric}_{product}']; y=base.median_ratio
  rho=spearmanr(x,y); pr=pearsonr(x,y)
  yd=base.median_difference_mm; rd=spearmanr(x,yd)
  rows.append({'terrain_metric':metric,'dem_product':product,'n_locations':76,'median_metric':x.median(),'q25_metric':x.quantile(.25),'q75_metric':x.quantile(.75),'spearman_vs_location_median_chirps_merra2_ratio':rho.statistic,'pearson_vs_location_median_ratio':pr.statistic,'spearman_vs_location_median_difference_mm':rd.statistic})
summary=pd.DataFrame(rows); summary.to_csv(R/'chirps_merra2_terrain_association_summary.csv',index=False)
# paired terrain product agreement
pairrows=[]
for metric in metrics:
 a=base[f'{metric}_copdem']; b=base[f'{metric}_nasadem']
 pairrows.append({'terrain_metric':metric,'n_locations':76,'spearman_copdem_nasadem':spearmanr(a,b).statistic,'pearson_copdem_nasadem':pearsonr(a,b).statistic,'median_absolute_difference':np.median(np.abs(a-b)),'median_copdem':a.median(),'median_nasadem':b.median(),'quartile_exact_agreement':float((pd.qcut(a.rank(method="first"),4,labels=False)==pd.qcut(b.rank(method="first"),4,labels=False)).mean())})
pair=pd.DataFrame(pairrows); pair.to_csv(R/'copdem_nasadem_terrain_metrics_agreement.csv',index=False)
# seasonal across-site association
srows=[]
for sy,g in season.groupby('season_year'):
 row={'season_year':int(sy),'n_locations':len(g),'median_ratio':g.ratio.median(),'median_difference_mm':g.difference_mm.median()}
 for metric in metrics:
  for product in ['copdem','nasadem']:
   row[f'spearman_{metric}_{product}_vs_ratio']=spearmanr(g[f'{metric}_{product}'],g.ratio).statistic
   row[f'spearman_{metric}_{product}_vs_difference']=spearmanr(g[f'{metric}_{product}'],g.difference_mm).statistic
 srows.append(row)
seasonal=pd.DataFrame(srows); seasonal.to_csv(R/'chirps_merra2_terrain_seasonal_associations.csv',index=False)
# summarize seasonal correlations and direction counts
sr=[]
for col in [c for c in seasonal.columns if c.startswith('spearman_')]:
 vals=seasonal[col]
 sr.append({'association':col,'n_seasons':len(vals),'median_spearman':vals.median(),'min_spearman':vals.min(),'max_spearman':vals.max(),'positive_seasons':int((vals>0).sum()),'negative_seasons':int((vals<0).sum()),'abs_ge_0_3_seasons':int((vals.abs()>=.3).sum())})
season_sum=pd.DataFrame(sr); season_sum.to_csv(R/'chirps_merra2_terrain_seasonal_association_summary.csv',index=False)
print('POINT SUMMARY\n',summary.to_string(index=False))
print('DEM AGREEMENT\n',pair.to_string(index=False))
print('SEASONAL SUMMARY\n',season_sum[season_sum.association.str.contains('slope_horn')].to_string(index=False))
print('SEASON PANEL',len(season),'seasons',season.season_year.min(),season.season_year.max(),'month counts',season.n_months.value_counts().to_dict())
# Figures
fig,ax=plt.subplots(figsize=(8,5.5))
for product,label in [('copdem','Copernicus DEM GLO-30'),('nasadem','NASADEM')]:
 ax.scatter(base[f'slope_horn_3x3_deg_{product}'],base.median_ratio,s=34,alpha=.7,label=label)
ax.set_xlabel('Local slope (degrees; Horn 3×3)'); ax.set_ylabel('24-season median CHIRPS / MERRA-2 ratio')
ax.set_title('Terrain slope versus precipitation-product ratio (76 sites)'); ax.legend(); ax.grid(alpha=.2); fig.tight_layout(); fig.savefig(F/'chirps_merra2_slope_vs_product_ratio.png',dpi=300); plt.close(fig)
fig,ax=plt.subplots(figsize=(8,5.5))
for product,label in [('copdem','Copernicus DEM GLO-30'),('nasadem','NASADEM')]:
 ax.plot(seasonal.season_year,seasonal[f'spearman_slope_horn_3x3_deg_{product}_vs_ratio'],marker='o',label=label)
ax.axhline(0,linewidth=1); ax.axhline(.3,linewidth=.8,linestyle='--'); ax.axhline(-.3,linewidth=.8,linestyle='--')
ax.set_xlabel('Wet-season ending year (Oct–Apr)'); ax.set_ylabel('Across-site Spearman correlation: slope vs CHIRPS/MERRA-2 ratio')
ax.set_title('Season-by-season terrain association (76 sites per season)'); ax.legend(); ax.grid(alpha=.2); fig.tight_layout(); fig.savefig(F/'chirps_merra2_slope_seasonal_correlations.png',dpi=300); plt.close(fig)
fig,ax=plt.subplots(figsize=(8,5.5))
for product,label in [('copdem','Copernicus DEM GLO-30'),('nasadem','NASADEM')]:
 ax.scatter(base[f'tri_riley_3x3_m_{product}'],base.median_ratio,s=34,alpha=.7,label=label)
ax.set_xlabel('Local terrain ruggedness (Riley TRI; metres)'); ax.set_ylabel('24-season median CHIRPS / MERRA-2 ratio')
ax.set_title('Local terrain ruggedness versus precipitation-product ratio (76 sites)'); ax.legend(); ax.grid(alpha=.2); fig.tight_layout(); fig.savefig(F/'chirps_merra2_roughness_vs_product_ratio.png',dpi=300); plt.close(fig)

fig,ax=plt.subplots(figsize=(7,6))
ax.scatter(base.slope_horn_3x3_deg_copdem,base.slope_horn_3x3_deg_nasadem,s=38,alpha=.75,edgecolor='black',linewidth=.25)
lo=min(base.slope_horn_3x3_deg_copdem.min(),base.slope_horn_3x3_deg_nasadem.min()); hi=max(base.slope_horn_3x3_deg_copdem.max(),base.slope_horn_3x3_deg_nasadem.max())
ax.plot([lo,hi],[lo,hi],linestyle='--',linewidth=1)
ax.set_xlabel('Copernicus DEM GLO-30 local slope (degrees)'); ax.set_ylabel('NASADEM local slope (degrees)')
rho=spearmanr(base.slope_horn_3x3_deg_copdem,base.slope_horn_3x3_deg_nasadem).statistic
ax.set_title(f'Local slope product comparison (n=76; Spearman rho={rho:.3f})'); ax.grid(alpha=.2); fig.tight_layout(); fig.savefig(F/'copdem_nasadem_local_slope_agreement.png',dpi=300); plt.close(fig)
