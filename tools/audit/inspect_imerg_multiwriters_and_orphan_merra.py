from pathlib import Path
import pandas as pd, subprocess
files=['src/analyze_chirps_imerg_event_concordance.py','src/analyze_chirps_imerg_native_grid.py','src/analyze_chirps_imerg_native_diagnostics.py','src/analyze_chirps_imerg_native_grid_events.py','tools/audit/rebuild_imerg_native_grid_isolated.py','tools/audit/rebuild_imerg_native_diagnostics_isolated.py','tools/audit/rebuild_imerg_native_events_isolated.py','src/compare_chirps_imerg_full_syria_15months.py']
for fn in files:
 p=Path(fn);print('\n###',fn)
 lines=p.read_text(encoding='utf-8-sig',errors='replace').splitlines()
 for i,l in enumerate(lines,1):
  if any(k in l for k in ['to_csv','to_json','savefig','output_dir','OUTPUT_DIR','write_text','write_bytes']):print(f'{i}: {l}')
 q=subprocess.run(['git','log','--all','--format=%h %ad %s','--date=short','--',fn],capture_output=True,text=True);print('HISTORY',q.stdout.strip()[:500] or 'NO_HISTORY')
# schemas and basic data integrity of 5 orphan outputs
for fn in ['chirps_merra2_calendar_month_summary.csv','chirps_merra2_monthly_spatial_diagnostics.csv','chirps_merra2_point_calendar_month_correlations.csv','chirps_merra2_point_temporal_metrics.csv','chirps_merra2_seasonal_year_metrics.csv']:
 p=Path('outputs/reports')/fn;d=pd.read_csv(p);print('\nDATA',fn,'shape',d.shape,'cols',list(d.columns),'null_pct',round(d.isna().mean().mean()*100,2),'dup_rows',int(d.duplicated().sum()));print(d.head(2).to_dict('records'))
