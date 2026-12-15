from pathlib import Path
import pandas as pd, numpy as np, json, rasterio, hashlib, csv, os
root=Path.cwd(); out=root/'outputs/work/chirps_v3_rnl_rebuild_20261215'; prod=root/'outputs/reports/chirps_v3_rnl_daily_events'
p=out/'cell_season_event_metrics.csv'; l=out/'cell_governorate_lookup.csv'
# stream CSV structural QA
with p.open('r',encoding='utf-8',newline='') as f: n=sum(1 for _ in f)-1
head=pd.read_csv(p,nrows=3); meta=json.loads((out/'rebuild_metadata.json').read_text())
print('CELL_METRICS_ROWS',n,'EXPECTED',24*7428*4,'COLUMNS',len(head.columns),'BYTES',p.stat().st_size)
print('HEADER',list(head.columns))
print('LOOKUP_ROWS',len(pd.read_csv(l)),'UNIQUE_IDS',pd.read_csv(l,usecols=['cell_id']).cell_id.nunique())
# read only needed columns for key integrity
x=pd.read_csv(p,usecols=['season','cell_id','configuration','threshold_mm_day','season_precip_mm','wet_days','event_count'])
print('UNIQUE_SEASONS',x.season.nunique(),'UNIQUE_CELLS',x.cell_id.nunique(),'CONFIGS',x.configuration.value_counts().to_dict())
print('DUPLICATE_KEYS',int(x.duplicated(['season','cell_id','configuration']).sum()),'NULLS',int(x.isna().sum().sum()),'BAD_IDS',int((~x.cell_id.between(0,7427)).sum()))
print('SEASON_COUNTS',x.groupby('season').size().to_dict())
# compare weighted national summaries to existing product
old=prod/'national_season_event_metrics.csv'
if old.exists():
 olddf=pd.read_csv(old); print('OLD_NATIONAL_SHAPE',olddf.shape,'OLD_COLS',list(olddf.columns)[:12])
 # calculate for primary config only as exact independent check
 w=pd.read_csv(root/'data/external/chirps_v3_daily_rnl_syria/grid_cells.csv',usecols=['cell_id','latitude']); w['w']=np.cos(np.deg2rad(w.latitude))
 z=x[x.configuration=='t1_consecutive'].merge(w[['cell_id','w']],on='cell_id',validate='many_to_one')
 calc=z.groupby('season').apply(lambda d: np.average(d.season_precip_mm,weights=d.w),include_groups=False).rename('season_precip_mm_area_weighted_mean').reset_index()
 candidates=[c for c in olddf.columns if 'season_precip_mm_area_weighted_mean'==c]
 if candidates:
  oldsub=olddf[olddf.configuration=='t1_consecutive'][['season',candidates[0]]]
  m=calc.merge(oldsub,on='season',suffixes=('_new','_old')); print('NATIONAL_PRECIP_MAX_ABS_DIFF',float((m.iloc[:,1]-m.iloc[:,2]).abs().max()))
# inspect tiles
files=sorted((root/'data/processed/modis_codab_winter').glob('NDVI_*_h*.tif'))
print('NDVI_TILES',len(files))
for f in files[:4]:
 with rasterio.open(f) as ds: print('TILE',f.name,'shape',ds.shape,'crs',ds.crs,'transform',ds.transform,'bounds',ds.bounds,'dtype',ds.dtypes,'nodata',ds.nodata)
# output files
for f in [p,l,out/'rebuild_metadata.json']: print('OUTFILE',f.name,'bytes',f.stat().st_size,'sha256',hashlib.sha256(f.read_bytes()).hexdigest())
