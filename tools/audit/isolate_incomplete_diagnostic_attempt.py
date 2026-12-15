from pathlib import Path
import shutil
w=Path('outputs/work/imerg_recovery_20261215');partial=w/'partial_diagnostics_attempt';partial.mkdir(exist_ok=True)
for n in ['chirps_imerg_native_diagnostic_associations.csv','chirps_imerg_native_diagnostic_monthly_correlations.csv']:
 p=w/'reports'/n
 if p.exists():shutil.move(str(p),str(partial/(n+'.incomplete')))
(partial/'README.txt').write_text('Incomplete diagnostic reproduction attempt. The original script performs a computationally expensive spatial-block bootstrap; the run was stopped before the bootstrap, summary tables and report completed. These partial CSVs are not final products and must not be used. The existing production diagnostics remain untouched.\n',encoding='utf-8')
print('partial outputs isolated',list(x.name for x in partial.iterdir()))
