import pandas as pd, pathlib, numpy as np
R=pathlib.Path('outputs/reports')
for name in ['chirps_imerg_full_period_native_0p1deg_wet_season_metrics.csv','chirps_imerg_full_period_governorate_seasonal_area_weighted.csv','chirps_imerg_full_period_governorate_summary.csv','chirps_imerg_full_period_governorate_support_sensitivity.csv','chirps_imerg_full_period_macroregion_seasonal_area_weighted.csv','chirps_imerg_full_period_random_error_partial_rank.csv','chirps_imerg_full_period_random_error_spatial_bootstrap.csv','chirps_imerg_full_period_random_error_leave_one_season_out_summary.csv','chirps_imerg_full_period_random_error_phase_sensitivity.csv','chirps_imerg_full_period_selection_bias_summary.csv']:
 p=R/name
 if not p.exists(): continue
 d=pd.read_csv(p); print('\n###',name,'rows',len(d),'cols',list(d.columns))
 if 'wet_season_metrics' in name:
  print(d.describe(include='all').to_string()); print('TOP_LOW_RATIO'); print(d.nsmallest(3,'median_ratio')[['season','median_ratio','median_difference_mm','pearson_r','spearman_rho']].to_string(index=False)); print('TOP_HIGH_RATIO'); print(d.nlargest(3,'median_ratio')[['season','median_ratio','median_difference_mm','pearson_r','spearman_rho']].to_string(index=False))
 elif 'governorate_summary' in name:
  print(d[['governorate','median_seasonal_ratio','median_seasonal_difference_mm','pearson_r_24_seasons','spearman_rho_24_seasons','2024_25_ratio']].to_string(index=False))
 elif 'governorate_seasonal' in name:
  print('season counts',d.n_months.value_counts().to_dict(),'govs',d.governorate.nunique()); print('ratio range',d.ratio.min(),d.ratio.median(),d.ratio.max()); print('coverage',d.mean_area_coverage_fraction.min(),d.mean_area_coverage_fraction.median(),d.mean_area_coverage_fraction.max())
 elif 'macroregion' in name:
  print('macroregions',d.macroregion.unique().tolist()); print(d.groupby('macroregion').agg(n=('ratio','size'),med_ratio=('ratio','median'),med_diff=('difference_mm','median'),med_cov=('mean_area_coverage_fraction','median')).to_string())
 elif 'support_sensitivity' in name:
  print(d[['governorate','strict_median_seasonal_ratio','pixel_overlap_median_seasonal_ratio','median_ratio_change_pixel_minus_strict','strict_cell_support_coverage_fraction','pixel_overlap_coverage_fraction']].to_string(index=False))
 else: print(d.to_string(index=False))
