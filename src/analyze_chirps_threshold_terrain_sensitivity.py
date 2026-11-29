import numpy as np,pandas as pd
from scipy.stats import spearmanr
from pathlib import Path
R=Path('outputs/reports'); d=pd.read_csv(R/'chirps_terrain_all_grid_cells.csv'); thresholds=[300,400,500,600,700]
rows=[]
for th in thresholds:
 flag=d[f'ever_ge{th}'] if f'ever_ge{th}' in d else d['max_monthly_mm']>=th
 g=d[flag].copy(); non=d[~flag].copy()
 for metric in ['elevation_m','slope_deg']:
  rows.append({'threshold_mm':th,'n_cells':len(g),'metric':metric,'event_median':g[metric].median(),'non_event_median':non[metric].median(),'difference_median':g[metric].median()-non[metric].median(),'event_spearman_maxrain':spearmanr(g[metric],g['max_monthly_mm']).statistic if len(g)>2 else np.nan,'event_spearman_recurrence':spearmanr(g[metric],g.get(f'months_ge{th}',g.max_monthly_mm)).statistic if len(g)>2 else np.nan})
# direct cell-level metrics with threshold columns if available
summary=pd.DataFrame(rows); summary.to_csv(R/'chirps_threshold_terrain_summary.csv',index=False)
# include 206 original 500 flag but avoid using records sorted only for event counts.
print(summary.to_string(index=False))
