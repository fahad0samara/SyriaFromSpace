from pathlib import Path
import subprocess
names=['chirps_merra2_calendar_month_summary.csv','chirps_merra2_monthly_spatial_diagnostics.csv','chirps_merra2_point_calendar_month_correlations.csv','chirps_merra2_point_temporal_metrics.csv','chirps_merra2_seasonal_year_metrics.csv']
for name in names:
 print('\n###',name)
 for base in ['src','tools','docs','tests']:
  for p in Path(base).rglob('*'):
   if p.is_file() and p.suffix.lower() in ['.py','.md','.json','.yml','.yaml']:
    try:s=p.read_text(encoding='utf-8-sig',errors='replace')
    except:continue
    if name in s:print(p.as_posix(),[f'{i}:{line[:220]}' for i,line in enumerate(s.splitlines(),1) if name in line][:4])
 out='outputs/reports/'+name
 q=subprocess.run(['git','log','--all','--format=%h %ad %s','--date=short','--',out],capture_output=True,text=True);print('GIT',q.stdout.strip() or 'NO_HISTORY')
for p in Path('src').glob('*.py'):
 s=p.read_text(encoding='utf-8-sig',errors='replace')
 if 'merra2' in p.name.lower() or 'PRECTOTCORR' in s:print('SCRIPT',p.as_posix())
