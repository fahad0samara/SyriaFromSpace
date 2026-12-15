from pathlib import Path
import pandas as pd,numpy as np,json
OUT=Path('outputs/work/chirps_v3_rnl_rebuild_20261215'); PROD=Path('outputs/reports/chirps_v3_rnl_daily_events')
a=pd.read_csv(OUT/'spatial_rainfall_ndvi_associations.csv'); p=a[(a.configuration=='t1_consecutive')&(a.metric=='wet_day_frequency_pct')][['landcover_class','cell_season_pairs','unique_cells','two_way_fixed_effect_partial_rank_rho','two_way_fixed_effect_partial_rank_rho_controlling_season_precip']]
print('LANDCOVER_WETDAY',p.to_string(index=False))
for cfg in a.configuration.unique():
 z=a[(a.configuration==cfg)&(a.class_code==0)]
 print('SENSITIVITY',cfg,[(r.metric,round(r.two_way_fixed_effect_partial_rank_rho_controlling_season_precip,3)) for r in z.itertuples()])
old=pd.read_csv(PROD/'spatial_cellwise_governorate_summary.csv'); new=pd.read_csv(OUT/'spatial_cellwise_governorate_summary.csv')
print('OLD_GOV_ROWS',len(old),'NEW',len(new),'OLD_CELLS',old.cells.sum(),'NEW_CELLS',new.cells.sum())
merged=old.merge(new,on='governorate',suffixes=('_old','_new'))
for col in ['wetday_spearman_median','wetday_partial_precip_median','dryspell_spearman_median','dryspell_partial_precip_median']:
 print('GOV_COMPARE',col,'max_abs_diff',float((merged[col+'_old']-merged[col+'_new']).abs().max()),'mean_abs_diff',float((merged[col+'_old']-merged[col+'_new']).abs().mean()))
# summarize full join, output file sizes
files={x.name:round(x.stat().st_size/1024/1024,2) for x in OUT.iterdir() if x.is_file()}
print('FILES_MB',files)
