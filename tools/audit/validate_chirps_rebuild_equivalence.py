from pathlib import Path
import pandas as pd, numpy as np, json, rasterio
root=Path.cwd(); out=root/'outputs/work/chirps_v3_rnl_rebuild_20261215'; prod=root/'outputs/reports/chirps_v3_rnl_daily_events'
metrics=['season_precip_mm','wet_days','wet_day_frequency_pct','event_count','mean_event_duration_days','median_event_duration_days','longest_event_duration_days','mean_event_precip_mm','max_event_precip_mm','max_event_peak_daily_mm','top_event_share_season_pct','longest_dry_spell_days','mean_interevent_dry_days']
df=pd.read_csv(out/'cell_season_event_metrics.csv')
old=pd.read_csv(prod/'national_season_event_metrics.csv')
checks=[]
for cfg,g in df.groupby('configuration'):
 for season,s in g.groupby('season'):
  w=s.cell_area_weight.to_numpy(float)
  for m in metrics:
   v=s[m].to_numpy(float); ok=np.isfinite(v)
   mean=float(np.average(v[ok],weights=w[ok])) if ok.any() else np.nan
   med=float(np.median(v[ok])) if ok.any() else np.nan
   o=old[(old.configuration==cfg)&(old.season==season)]
   for stat,val in [('area_weighted_mean',mean),('cell_median',med)]:
    col=f'{m}_{stat}'; ov=float(o.iloc[0][col])
    checks.append((cfg,season,col,abs(val-ov) if np.isfinite(val) and np.isfinite(ov) else 0 if np.isnan(val) and np.isnan(ov) else np.inf))
mx=max(v[3] for v in checks); bad=[v for v in checks if v[3]>1e-8]
print('NATIONAL_AGG_CHECKS',len(checks),'MAX_ABS_DIFF',mx,'FAILURES',len(bad),'EXAMPLES',bad[:5])
# MODIS/VALID_COUNT exact grid consistency for all 24 seasons
mod=root/'data/processed/modis_codab_winter'; seasons=[f'{y}-{y+1}' for y in range(2001,2025)]; issues=[]; shapes=set()
for s in seasons:
 for tile in ['h20v5','h21v5']:
  nd=mod/f'NDVI_{s}_{tile}.tif'; vc=mod/f'VALID_COUNT_{s}_{tile}.tif'
  if not nd.exists() or not vc.exists(): issues.append((s,tile,'missing')); continue
  with rasterio.open(nd) as a, rasterio.open(vc) as b:
   if (a.shape,a.transform,a.crs)!=(b.shape,b.transform,b.crs): issues.append((s,tile,'grid mismatch'))
   shapes.add((a.shape,a.transform.e,a.transform.f,str(a.crs)))
print('MODIS_TILE_PAIRS',len(seasons)*2,'GRID_ISSUES',issues,'UNIQUE_TILE_GRID_SIGNATURES',len(shapes))
# check both halves consistent spatially across seasons
print('MODIS_H20_H21_SHAPES',[(tile,[(rasterio.open(mod/f'NDVI_{s}_{tile}.tif').shape) for s in seasons[:1]]) for tile in ['h20v5','h21v5']])
report={'national_metric_comparisons':len(checks),'max_absolute_difference':mx,'failed_comparisons':len(bad),'modis_ndvi_valid_count_pairs':48,'modis_grid_issues':issues,'unique_grid_signatures_across_each_tile_season':len(shapes)}
(out/'rebuild_validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
