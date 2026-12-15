from pathlib import Path
for p in Path('data/processed').glob('*'):
 if p.is_dir():
  hits=list(p.glob('CHIRPS_*.tif'))
  if hits:print(p,len(hits),[x.name for x in hits[:6]])
print('\nOther candidate monthly CHIRPS rasters:')
for p in Path('data').rglob('CHIRPS_2002-10.tif'):print(p)
for p in Path('outputs/reports').glob('chirps_imerg_spatial_comparison_15months_full_syria.csv'):print('oldpanel',p,p.stat().st_size)
