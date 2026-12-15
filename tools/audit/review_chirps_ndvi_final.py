from pathlib import Path
import pandas as pd, json, hashlib
root=Path('.')
w=root/'outputs/work/chirps_v3_rnl_rebuild_20261215'
files=['spatial_rainfall_ndvi_associations.csv','spatial_cellwise_temporal_ndvi_correlations.csv','spatial_cellwise_governorate_summary.csv','landcover_partial_association_heatmap.png','spatial_cellwise_ndvi_association_maps.png']
for fn in files:
 p=w/fn
 print('\nFILE',fn,'exists',p.exists(),'bytes',p.stat().st_size if p.exists() else None)
 if p.suffix=='.csv' and p.exists():
  d=pd.read_csv(p); print('shape',d.shape); print('columns',list(d.columns)); print(d.head(8).to_string(index=False))
  if 'correlation' in ' '.join(d.columns).lower():
   print('NUMERIC SUMMARY'); print(d.describe(include='all').to_string())
print('\nDOC REVIEW')
for fn in ['src/analyze_chirps_v3_rnl_event_spatial_ndvi.py','docs/CHIRPS_V3_RNL_SPATIAL_EVENT_NDVI.md',str(w/'README_AR.md'),str(w/'analysis_completion_report.json')]:
 p=root/fn; print('\n---',fn,'exists',p.exists())
 if p.exists() and p.suffix in ['.py','.md','.json']:
  s=p.read_text(encoding='utf-8-sig');
  if 'analyze_chirps' in fn:
   for i,line in enumerate(s.splitlines(),1):
    if any(k in line.lower() for k in ['partial','rank','spearman','pearson','fixed','residual','season','cell_id','groupby']): print(f'{i}: {line[:240]}')
  else: print(s[:14000])
