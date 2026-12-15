from pathlib import Path
import pandas as pd,numpy as np,json
old=Path('outputs/reports');new=Path('outputs/work/imerg_recovery_20261215/reports')
for name,keys,cols in [
 ('chirps_imerg_native_0p1deg_matched_panel.csv',['month','lon','lat'],['chirps_native_0p1_mm','imerg_native_0p1_mm','chirps_coverage_fraction','imerg_gauge_relative_weight_pct','imerg_random_error_mm_hr','imerg_quality_index']),
 ('chirps_imerg_native_0p1deg_monthly_metrics.csv',['month'],['chirps_mean','imerg_mean','chirps_median','imerg_median','difference_median','ratio_median','pearson_r','spearman_rho']),
 ('chirps_imerg_native_0p1deg_source_metadata.csv',['month'],['grid_cells','partial_cells','all_cells','time_start_seconds','time_end_seconds'])]:
 a=pd.read_csv(old/name);b=pd.read_csv(new/name);print('\n',name,'old/new',a.shape,b.shape)
 j=a.merge(b,on=keys,suffixes=('_old','_new'),validate='one_to_one');print('matched',len(j),'oldonly',len(a)-len(j),'newonly',len(b)-len(j))
 for c in cols:
  x=j[c+'_old'].to_numpy(float);y=j[c+'_new'].to_numpy(float);ok=np.isfinite(x)&np.isfinite(y)
  print(c,'max_absdiff',float(np.max(np.abs(x[ok]-y[ok]))) if ok.any() else None,'equal_nan',bool(np.allclose(x,y,rtol=0,atol=1e-6,equal_nan=True)))
for f in ['chirps_imerg_native_0p1deg_scale_consistency.json']:
 print(f,'OLD',Path(old/f).read_text(encoding='utf-8-sig')[:1000],'NEW',Path(new/f).read_text(encoding='utf-8-sig')[:1000])
print('work outputs',[(p.name,p.stat().st_size) for p in sorted(new.iterdir())])
