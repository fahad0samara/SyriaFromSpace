from pathlib import Path
import pandas as pd, numpy as np
w=Path('outputs/work/chirps_v3_rnl_rebuild_20261215')
for fn in ['cell_season_event_metrics.csv','spatial_cell_season_landcover_ndvi.csv','spatial_rainfall_ndvi_cell_panel.csv','spatial_modis_cell_coverage.csv']:
 d=pd.read_csv(w/fn);print('\n',fn,d.shape,'columns',list(d.columns))
 if fn=='cell_season_event_metrics.csv':
  print('duplicate cell-season-config',d.duplicated(['cell_id','season','configuration']).sum(),'configs',d.configuration.value_counts().to_dict(),'unique cells',d.cell_id.nunique(),'seasons',d.season.nunique())
  print('null key',d[['cell_id','season','configuration']].isna().sum().to_dict())
 if fn=='spatial_cell_season_landcover_ndvi.csv':
  print('duplicate season-cell-class',d.duplicated(['season','cell_id','class_code']).sum(),'class counts',d.class_code.value_counts().to_dict(),'valid count min',d.valid_modis_pixels.min(),'NDVI min/max',d.mean_ndvi.min(),d.mean_ndvi.max())
 if fn=='spatial_rainfall_ndvi_cell_panel.csv':
  print('duplicate config-season-cell-class',d.duplicated(['configuration','season','cell_id','class_code']).sum(),'class counts',d.class_code.value_counts().to_dict(),'configs',d.configuration.value_counts().to_dict())
 if fn=='spatial_modis_cell_coverage.csv':print(d.describe(include='all').to_string())
print('\nAssociation full landcover wet day:')
a=pd.read_csv(w/'spatial_rainfall_ndvi_associations.csv')
print(a[(a.configuration=='t1_consecutive')&(a.metric=='wet_day_frequency_pct')][['landcover_class','cell_season_pairs','unique_cells','two_way_fixed_effect_partial_rank_rho','two_way_fixed_effect_partial_rank_rho_controlling_season_precip']].to_string(index=False))
print('\nstatus docs snippets')
for fn in ['docs/STATUS.md','catalog/ANALYSIS_GROUP_REGISTER_AR.md']:
 p=Path(fn);print('\n',fn);s=p.read_text(encoding='utf-8-sig');
 for i,line in enumerate(s.splitlines(),1):
  if 'CHIRPS' in line or 'ANALYSIS_COMPLETE_ISOLATED' in line or 'PARTIALLY_REVIEWED' in line:print(i,line[:240])
