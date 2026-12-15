from pathlib import Path
import sys,json,time
import numpy as np,pandas as pd
sys.path.insert(0,str(Path.cwd()/'src'))
from analyze_chirps_v3_rnl_event_spatial_ndvi import partial_rank_association,METRICS,CLASSES
OUT=Path('outputs/work/chirps_v3_rnl_rebuild_20261215'); panel=pd.read_csv(OUT/'spatial_rainfall_ndvi_cell_panel.csv')
configs=['t1_consecutive','t0p1_consecutive','t5_consecutive','t1_bridge1day']; classes=[(0,'All valid MODIS pixels'),*CLASSES.items()]
rows=[];t0=time.time();total=len(configs)*len(classes)*len(METRICS)
for ci,cfg in enumerate(configs,1):
 for code,label in classes:
  z=panel[(panel.configuration==cfg)&(panel.class_code==code)].dropna(subset=['mean_ndvi'])
  for metric,mlabel in METRICS.items():
   if len(z)<1000 or z.cell_id.nunique()<100: rho=rhop=np.nan
   else:
    rho=partial_rank_association(z,metric,'mean_ndvi',control_precip=False)
    rhop=partial_rank_association(z,metric,'mean_ndvi',control_precip=True)
   rows.append({'configuration':cfg,'class_code':code,'landcover_class':label,'metric':metric,'metric_label':mlabel,'cell_season_pairs':len(z),'unique_cells':z.cell_id.nunique(),'seasons':z.season.nunique(),'two_way_fixed_effect_partial_rank_rho':rho,'two_way_fixed_effect_partial_rank_rho_controlling_season_precip':rhop,'minimum_modis_pixels_per_cell_class':10})
 print(f'ASSOCIATIONS config {ci}/4 {cfg} rows={len(rows)} elapsed={time.time()-t0:.1f}s',flush=True)
res=pd.DataFrame(rows);res.to_csv(OUT/'spatial_rainfall_ndvi_associations.csv',index=False,float_format='%.8f')
# Historical all-pixel published coefficient reproducibility check
hist={'wet_day_frequency_pct':(.118,-.010),'event_count':(.044,-.042),'longest_dry_spell_days':(-.018,.016),'top_event_share_season_pct':(.007,.021),'mean_event_duration_days':(.091,.040)}
base=res[(res.configuration=='t1_consecutive')&(res.class_code==0)].set_index('metric')
for m,(a,b) in hist.items(): print('HIST_COMPARE',m,'new',round(base.loc[m,'two_way_fixed_effect_partial_rank_rho'],6),round(base.loc[m,'two_way_fixed_effect_partial_rank_rho_controlling_season_precip'],6),'prior_rounded',a,b,flush=True)
print('ASSOCIATIONS_COMPLETE',len(res),'runtime',round(time.time()-t0,1),'out',OUT/'spatial_rainfall_ndvi_associations.csv',flush=True)
