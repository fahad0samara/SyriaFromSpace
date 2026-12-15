import pandas as pd,pathlib,numpy as np
R=pathlib.Path('outputs/reports')
for name in ['chirps_merra2_elevation_quartile_summary.csv','chirps_merra2_terrain_association_summary.csv','chirps_merra2_terrain_seasonal_association_summary.csv','chirps_merra2_terrain_spatial_block_bootstrap.csv','chirps_merra2_elevation_seasonal_association_summary.csv','chirps_merra2_wet_season_metrics.csv','chirps_merra2_seasonal_year_metrics.csv','chirps_nasa_power_merra2_monthly_metrics.csv','chirps_nasa_power_merra2_point_climatology.csv','chirps_nasa_power_merra2_point_month_comparison.csv','nasa_power_merra2_monthly_syria_grid.csv']:
 p=R/name
 if not p.exists(): continue
 d=pd.read_csv(p); print('\n###',name,'rows',len(d),'cols',len(d.columns))
 if 'elevation_quartile' in d: print(d.to_string(index=False))
 elif 'terrain_metric' in d: print(d.to_string(index=False))
 elif 'bootstrap_2_5pct' in d: print(d.to_string(index=False))
 elif 'n_locations' in d and 'spearman_elevation' in d: print(d.to_string(index=False))
 elif 'season_type' in d: print(d.groupby('season_type').agg(n=('season_year','size'),pearson=('pearson_r','median'),spearman=('spearman_r','median'),ratio=('median_ratio','median'),diff=('median_difference_mm','median')).to_string())
 elif 'selected_extreme_period' in d: print('months',len(d),'median r',d.pearson_r.median(),d.spearman_r.median(),'ratio',d.median_ratio.median(),'diff',d.median_difference_mm.median(),'ratio range',d.median_ratio.min(),d.median_ratio.max()); print('zero ratios',int((d.median_ratio==0).sum()),'positive share',d.positive_difference_share.median())
 elif 'top_chirps20pct' in d: print('points',len(d),'median ratio',d.ratio_median.median(),'range',d.ratio_median.min(),d.ratio_median.max(),'corr rank',d[['chirps_median_rank','ratio_median']].corr(method='spearman').iloc[0,1])
 elif 'power_source' in d: print('rows',len(d),'locations',d[['lon','lat']].drop_duplicates().shape[0],'months',d.month.nunique(),'source',d.power_source.value_counts().to_dict()); print('mm/day range',d.power_precip_mm_day.min(),d.power_precip_mm_day.max(),'monthly sum range',d.power_precip_mm.min(),d.power_precip_mm.max())
 else: print(d.head(3).to_string(index=False))
print('\nRELEVANT TESTS')
for p in pathlib.Path('tests').glob('*merra*'): print(p)
for p in pathlib.Path('tests').glob('*power*'): print(p)
