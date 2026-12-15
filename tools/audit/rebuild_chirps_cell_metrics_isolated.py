from pathlib import Path
import sys, json, time, hashlib
import numpy as np, pandas as pd
import geopandas as gpd
ROOT=Path.cwd(); DATA=ROOT/'data/external/chirps_v3_daily_rnl_syria'; BOUND=ROOT/'data/external/hdx_cod_ab_syr/syr_admin1.geojson'
OUT=ROOT/'outputs/work/chirps_v3_rnl_rebuild_20261215'
OUT.mkdir(parents=True,exist_ok=False)
sys.path.insert(0,str(ROOT/'src'))
from analyze_chirps_v3_rnl_daily_events import event_runs, longest_run
arr=np.load(DATA/'daily_precipitation_mm.npy',mmap_mode='r'); dates=pd.read_csv(DATA/'daily_dates.csv',parse_dates=['date']); grid=pd.read_csv(DATA/'grid_cells.csv')
if arr.shape!=(5094,7428) or len(dates)!=5094 or len(grid)!=7428: raise RuntimeError('Input dimensions changed')
if not dates.date.is_monotonic_increasing or dates.date.nunique()!=len(dates): raise RuntimeError('Date axis invalid')
if not np.isfinite(arr).all() or (arr<0).any(): raise RuntimeError('CHIRPS array invalid')
# derive cell -> ADM1 lookup independently, no production outputs touched
pts=gpd.GeoDataFrame(grid.copy(),geometry=gpd.points_from_xy(grid.longitude,grid.latitude),crs='EPSG:4326')
admin=gpd.read_file(BOUND).to_crs('EPSG:4326')
joined=gpd.sjoin(pts,admin[['adm1_name','adm1_pcode','geometry']],how='left',predicate='within')
if joined.adm1_pcode.isna().any() or joined.cell_id.duplicated().any(): raise RuntimeError('ADM1 spatial join incomplete or ambiguous')
lookup=joined[['cell_id','adm1_name','adm1_pcode']].sort_values('cell_id')
lookup.to_csv(OUT/'cell_governorate_lookup.csv',index=False)
thresholds=[(0.1,False,'t0p1_consecutive'),(1.0,False,'t1_consecutive'),(5.0,False,'t5_consecutive'),(1.0,True,'t1_bridge1day')]
metrics=['season_precip_mm','wet_days','wet_day_frequency_pct','event_count','mean_event_duration_days','median_event_duration_days','longest_event_duration_days','mean_event_precip_mm','max_event_precip_mm','max_event_peak_daily_mm','top_event_share_season_pct','longest_dry_spell_days','mean_interevent_dry_days']
path=OUT/'cell_season_event_metrics.csv'; total=0; t0=time.time()
for sy in range(2001,2025):
 start=pd.Timestamp(year=sy,month=10,day=1); end=pd.Timestamp(year=sy+1,month=4,day=30)
 idx=np.flatnonzero((dates.date>=start)&(dates.date<=end))
 if len(idx) not in (212,213): raise RuntimeError(f'Season {sy} day count {len(idx)}')
 season_data=arr[idx,:]; rows=[]
 for cid in range(arr.shape[1]):
  x=np.asarray(season_data[:,cid],dtype=np.float32); seasonal_total=float(x.sum())
  for threshold,bridge,config in thresholds:
   events,wet=event_runs(x,threshold,bridge); top=max((e['event_precip_mm'] for e in events),default=0.0)
   rows.append({'season':f'{sy}-{sy+1}','season_start_year':sy,'cell_id':cid,'threshold_mm_day':threshold,'gap_bridge_days':1 if bridge else 0,'configuration':config,'season_precip_mm':seasonal_total,'wet_days':int(wet.sum()),'wet_day_frequency_pct':float(wet.mean()*100),'event_count':len(events),'mean_event_duration_days':float(np.mean([e['duration_days'] for e in events])) if events else 0.0,'median_event_duration_days':float(np.median([e['duration_days'] for e in events])) if events else 0.0,'longest_event_duration_days':max((e['duration_days'] for e in events),default=0),'mean_event_precip_mm':float(np.mean([e['event_precip_mm'] for e in events])) if events else 0.0,'max_event_precip_mm':top,'max_event_peak_daily_mm':max((e['peak_daily_mm'] for e in events),default=0.0),'top_event_share_season_pct':top/seasonal_total*100 if seasonal_total>0 else 0.0,'longest_dry_spell_days':longest_run(wet,False),'mean_interevent_dry_days':float(np.mean([events[j+1]['start_index']-events[j]['end_index']-1 for j in range(len(events)-1)])) if len(events)>1 else np.nan})
 df=pd.DataFrame(rows).merge(lookup,on='cell_id',how='left',validate='many_to_one')
 w=np.cos(np.deg2rad(grid.set_index('cell_id').latitude)).to_dict(); df['cell_area_weight']=df.cell_id.map(w)
 df.to_csv(path,mode='a',header=not path.exists(),index=False)
 total+=len(df); print(f'DONE {sy}-{sy+1}: {len(idx)} days, {len(df)} rows, elapsed={time.time()-t0:.1f}s',flush=True)
 del df,rows,season_data
meta={'product':'CHIRPS v3.0 daily RNL final','period':'2001-10-01 to 2025-04-30','seasons':24,'days':5094,'cells':7428,'rows':total,'event_catalogue_built':False,'isolated_output':str(OUT.relative_to(ROOT)),'method':'Same event_runs and longest_run functions as src/analyze_chirps_v3_rnl_daily_events.py; event catalogue intentionally omitted.','source_array_sha256':hashlib.sha256((DATA/'daily_precipitation_mm.npy').read_bytes()).hexdigest(),'lookup_rows':len(lookup),'elapsed_seconds':round(time.time()-t0,2)}
(OUT/'rebuild_metadata.json').write_text(json.dumps(meta,indent=2),encoding='utf-8')
print('SUCCESS',json.dumps(meta),flush=True)
