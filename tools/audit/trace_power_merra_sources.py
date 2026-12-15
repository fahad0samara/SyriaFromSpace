from pathlib import Path
import re, json, pandas as pd
root=Path('.')
needles=['chirps_nasa_power_merra2_point_month_comparison.csv','nasa_power_merra2_monthly_syria_grid.csv','chirps_merra2_calendar_month_summary.csv','chirps_merra2_monthly_spatial_diagnostics.csv','chirps_merra2_point_calendar_month_correlations.csv','chirps_merra2_seasonal_year_metrics.csv','chirps_merra2_point_temporal_metrics.csv','chirps_imerg_spatial_overlap_thresholds.csv','chirps_imerg_monthly_group_ratios.csv']
for needle in needles:
 print('\nNEEDLE',needle)
 hits=[]
 for base in [root/'src',root/'tools',root/'tests']:
  for p in base.rglob('*.py'):
   s=p.read_text(encoding='utf-8-sig',errors='replace')
   if needle in s:hits.append(p.as_posix())
 print('\n'.join(hits) if hits else 'NO_LITERAL_REFERENCE')
# Inventory actual source JSON metadata and keys
p=root/'data/external/nasa_power_merra2_points'
if p.exists():
 fs=list(p.rglob('*.json'));print('\nPOWER_JSON_COUNT',len(fs));
 for f in fs[:3]:
  print('JSON',f.as_posix(),f.stat().st_size,f.read_text(encoding='utf-8-sig')[:1000])
# scripts mentioning POWER API endpoint or JSON cache
for base in [root/'src',root/'tools']:
 for f in base.rglob('*.py'):
  s=f.read_text(encoding='utf-8-sig',errors='replace')
  if 'power.larc.nasa.gov' in s or 'PRECTOTCORR' in s:
   print('\nPOWER_SCRIPT',f.as_posix())
   for i,l in enumerate(s.splitlines(),1):
    if i<100:print(i,l[:220])
