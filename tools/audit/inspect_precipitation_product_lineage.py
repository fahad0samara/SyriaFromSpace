from pathlib import Path
import pandas as pd, re, json, ast
root=Path('.')
# Inspect likely scripts that may produce MERRA/POWER outputs and unmatched outputs.
for fn in ['src/analyze_chirps_nasa_power_merra2_seasonal.py','src/analyze_chirps_merra2_elevation_association.py','src/analyze_terrain_precipitation_associations.py','src/analyze_terrain_spatial_block_bootstrap.py','src/analyze_terrain_precipitation_macroregions.py','src/analyze_terrain_0p5deg_cell_precipitation.py','src/analyze_terrain_0p5deg_relative_bias.py','src/analyze_copdem_nasadem_elevation_crosscheck.py','src/analyze_chirps_nasa_power_merra2_temporal_robustness.py','src/analyze_imerg_interpolation_sensitivity.py']:
 p=root/fn
 if not p.exists():continue
 s=p.read_text(encoding='utf-8-sig',errors='replace').splitlines();print('\n###',fn,'lines',len(s))
 for i,l in enumerate(s,1):
  if i<=45 or any(k in l.lower() for k in ['to_csv','savefig','read_csv','read_json','glob(','power','merra','imerg','output_dir','out_dir','outputs/']):print(f'{i}: {l[:240]}')
# Print data schemas and representative rows for key outputs
for fn in ['outputs/reports/chirps_merra2_calendar_month_summary.csv','outputs/reports/chirps_merra2_monthly_spatial_diagnostics.csv','outputs/reports/chirps_merra2_point_calendar_month_correlations.csv','outputs/reports/chirps_merra2_seasonal_year_metrics.csv','outputs/reports/chirps_merra2_point_temporal_metrics.csv','outputs/reports/chirps_nasa_power_merra2_monthly_metrics.csv','outputs/reports/nasa_power_merra2_monthly_syria_grid.csv','outputs/reports/chirps_imerg_spatial_overlap_thresholds.csv','outputs/reports/chirps_imerg_monthly_group_ratios.csv']:
 p=root/fn
 if p.exists():
  try:
   d=pd.read_csv(p,nrows=3);print('\nDATA',fn,'columns',list(d.columns),'sample',d.to_dict('records'))
  except Exception as e:print('READ_ERROR',fn,str(e))
