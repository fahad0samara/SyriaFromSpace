from pathlib import Path
import pandas as pd, numpy as np
w=Path('outputs/work/chirps_v3_rnl_rebuild_20261215')
d=pd.read_csv(w/'spatial_cellwise_temporal_ndvi_correlations.csv')
for col in ['wetday_spearman','wetday_partial_precip_rank','dryspell_spearman','dryspell_partial_precip_rank']:
 s=d[col].dropna(); print(col,'n',len(s),'median',s.median(),'positive%',(s>0).mean()*100,'negative%',(s<0).mean()*100,'mean',s.mean())
print('complete 24 seasons',int((d.seasons==24).sum()),'all',len(d),'min/max seasons',d.seasons.min(),d.seasons.max())
a=pd.read_csv(w/'spatial_rainfall_ndvi_associations.csv')
z=a[(a.configuration=='t1_consecutive') & (a.class_code==0)]
print('\nALL PIXEL association rows');print(z[['metric','cell_season_pairs','unique_cells','seasons','two_way_fixed_effect_partial_rank_rho','two_way_fixed_effect_partial_rank_rho_controlling_season_precip']].to_string(index=False))
print('\nLANDCOVER');print(a[(a.configuration=='t1_consecutive') & (a.metric=='wet_day_frequency_pct')][['class_code','landcover_class','cell_season_pairs','unique_cells','two_way_fixed_effect_partial_rank_rho_controlling_season_precip']].to_string(index=False))
print('\nMETHOD SOURCE');p=Path('src/analyze_chirps_v3_rnl_event_spatial_ndvi.py'); lines=p.read_text(encoding='utf-8').splitlines(); print('\n'.join(f'{i+1}: {lines[i]}' for i in range(75,101)))
print('\nMAP SCRIPT');p=Path('src/analyze_chirps_v3_rnl_event_spatial_ndvi_maps.py'); print('exists',p.exists());
if p.exists():
 for i,line in enumerate(p.read_text(encoding='utf-8').splitlines(),1):
  if any(k in line.lower() for k in ['savefig','extent','boundary','colorbar','imshow','scatter','longitude','latitude','title','output']): print(f'{i}: {line[:220]}')
