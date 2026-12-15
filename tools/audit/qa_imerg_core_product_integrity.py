from pathlib import Path
import pandas as pd, json, numpy as np
base=Path('outputs/reports')
for pat in ['chirps_imerg_spatial_comparison_15months_full_syria.csv','chirps_imerg_native_0p1deg_matched_panel.csv','chirps_imerg_native_0p1deg_monthly_metrics.csv','chirps_imerg_native_0p1deg_cell_summary.csv','chirps_imerg_native_0p1deg_scale_consistency.csv','chirps_imerg_native_event_monthly_concordance.csv','chirps_imerg_native_event_episode_cells.csv','chirps_imerg_native_event_episode_summary.csv','chirps_imerg_native_event_scale_comparison.csv','chirps_imerg_native_diagnostic_associations.csv','chirps_imerg_native_diagnostic_monthly_correlations.csv','chirps_imerg_native_diagnostic_monthly_summary.csv']:
 p=base/pat
 if not p.exists():continue
 d=pd.read_csv(p);dups=int(d.duplicated().sum());null=round(d.isna().mean().mean()*100,2)
 print(pat,'rows',len(d),'cols',len(d.columns),'dup',dups,'null_pct',null,'columns',','.join(d.columns))
 if 'month' in d.columns:print(' month_n',d.month.nunique(),'range',d.month.min(),d.month.max())
# Full-period and short-period source evidence
for fn in ['outputs/work/imerg_recovery_20261215/native_grid_reproduction_qa.json','outputs/work/imerg_recovery_20261215/recovery_report.json','outputs/work/imerg_recovery_20261215/power_merra2_source_chain_qa.json']:
 p=Path(fn)
 if p.exists():print('\nJSON',fn,p.read_text(encoding='utf-8-sig')[:2500])
# relevant test files
print('\nTEST_FILES')
for p in Path('tests').glob('*imerg*.py'):print(p.as_posix())
