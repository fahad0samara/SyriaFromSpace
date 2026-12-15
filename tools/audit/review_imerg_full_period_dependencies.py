from pathlib import Path
import json,collections,os
m=json.loads(Path('outputs/reports/imerg_v07b_download_manifest_full_period.json').read_text(encoding='utf-8-sig'))
print('REQUESTED_PERIOD',m['requested_period'],'COMPLETE',m['complete'],'FAILURES',len(m['failures']),'VARIABLE',m['variable'],'UNITS',m['native_units'],'CONVERSION',m['monthly_conversion'],'GRID',m['grid_dimensions'])
missing=[x for x in m['files'] if not Path(x['path']).exists()]
print('MISSING',len(missing),'EXISTING',len(m['files'])-len(missing),'MISSING_BYTES',sum(x['size_bytes'] for x in missing),'EXISTING_BYTES',sum(x['size_bytes'] for x in m['files'] if Path(x['path']).exists()))
print('MISSING_MONTHS',[(x['year'],x['month'],x['size_bytes']) for x in missing])
print('FAILURES_SAMPLE',m['failures'][:5])
# raw source directory
p=Path('data/external/gpm_imerg_final_v07b');print('DIR_FILES',[(x.name,x.stat().st_size) for x in p.iterdir() if x.is_file()][:30])
# Monthly CHIRPS files in processed and work areas
for d in ['data/processed/chirps_codab_monthly','outputs/work/imerg_recovery_20261215/chirps_monthly_inputs','data/external/chirps_v3_daily_rnl_syria']:
 q=Path(d);print('CHIRPS_DIR',d,'exists',q.exists(),'files',len(list(q.glob('*'))) if q.exists() else None)
# print key scripts source lines with configuration and source references
for fn in ['src/analyze_chirps_imerg_full_period_native_grid.py','src/analyze_chirps_imerg_full_period_governorate_area_weighted.py','src/analyze_chirps_imerg_full_period_diagnostics.py','src/analyze_chirps_imerg_full_period_selection_bias.py','src/analyze_chirps_imerg_period_stability.py','src/analyze_chirps_imerg_ratio_trends.py']:
 s=Path(fn).read_text(encoding='utf-8-sig').splitlines();print('\n###',fn)
 for i,l in enumerate(s,1):
  if i<=45 or any(k in l for k in ['IMERG_','CHIRPS_','read_csv','read_hdf','OUT=','PANEL=','IM=','CH=','GPM','manifest']):print(f'{i}: {l}')
