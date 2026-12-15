from pathlib import Path
import pandas as pd,numpy as np
out=Path('outputs/work/chirps_v3_rnl_rebuild_20261215');prod=Path('outputs/reports/chirps_v3_rnl_daily_events')
old=pd.read_csv(prod/'spatial_cellwise_governorate_summary.csv');new=pd.read_csv(out/'spatial_cellwise_governorate_summary.csv')
print('OLD_COLUMNS',list(old.columns));print('NEW_COLUMNS',list(new.columns))
# align column mapping
pairs=[('wetday_spearman_median','wetday_median'),('wetday_spearman_positive_pct','wetday_positive_pct'),('wetday_partial_precip_rank_median','wetday_partial_precip_median'),('wetday_partial_precip_rank_positive_pct','wetday_partial_precip_positive_pct'),('dryspell_spearman_median','dryspell_median'),('dryspell_spearman_positive_pct','dryspell_positive_pct'),('dryspell_partial_precip_rank_median','dryspell_partial_precip_median'),('dryspell_partial_precip_rank_positive_pct','dryspell_partial_precip_positive_pct')]
m=old.merge(new,on='governorate',suffixes=('_old','_new'))
for a,b in pairs:
 print('GOV_COMPARE',a,'max_abs_diff',float((m[a]-m[b]).abs().max()),'mean_abs_diff',float((m[a]-m[b]).abs().mean()))
