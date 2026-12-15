from pathlib import Path
import pandas as pd,numpy as np,json,hashlib
out=Path('outputs/work/chirps_v3_rnl_rebuild_20261215')
ndvi=pd.read_csv(out/'spatial_cell_season_landcover_ndvi.csv')
coverage=pd.read_csv(out/'spatial_modis_cell_coverage.csv')
panel=pd.read_csv(out/'spatial_rainfall_ndvi_cell_panel.csv',usecols=['season','cell_id','configuration','class_code','mean_ndvi','valid_modis_pixels'])
print('NDVI_PANEL',len(ndvi),'SEASONS',ndvi.season.nunique(),'CELLS',ndvi.cell_id.nunique(),'CLASS_CODES',sorted(ndvi.class_code.unique().tolist()))
print('COVERAGE',len(coverage),'MIN',coverage.valid_share_pct.min(),'MAX',coverage.valid_share_pct.max(),'CELL_MIN',coverage.cells_with_valid_ndvi.min(),'CELL_MAX',coverage.cells_with_valid_ndvi.max())
print('RAIN_NDVI_PANEL',len(panel),'SEASONS',panel.season.nunique(),'CELLS',panel.cell_id.nunique(),'CONFIGS',panel.configuration.value_counts().to_dict(),'CLASSES',sorted(panel.class_code.unique().tolist()))
print('NULLS',panel.isna().sum().to_dict(),'DUP_KEYS',int(panel.duplicated(['season','cell_id','configuration','class_code']).sum()),'NDVI_RANGE',float(panel.mean_ndvi.min()),float(panel.mean_ndvi.max()),'PIXELS_MIN',int(panel.valid_modis_pixels.min()))
print('PANEL_ROWS_PER_SEASON',panel.groupby('season').size().to_dict())
files={p.name:{'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in out.iterdir() if p.is_file()}
report={'ndvi_rows':len(ndvi),'ndvi_seasons':ndvi.season.nunique(),'ndvi_unique_cells':ndvi.cell_id.nunique(),'rain_ndvi_rows':len(panel),'rain_ndvi_seasons':panel.season.nunique(),'rain_ndvi_configs':int(panel.configuration.nunique()),'class_codes':sorted(panel.class_code.unique().tolist()),'duplicate_keys':int(panel.duplicated(['season','cell_id','configuration','class_code']).sum()),'nulls':{k:int(v) for k,v in panel.isna().sum().items()},'ndvi_min':float(panel.mean_ndvi.min()),'ndvi_max':float(panel.mean_ndvi.max()),'valid_modis_pixels_min':int(panel.valid_modis_pixels.min()),'coverage_min_pct':float(coverage.valid_share_pct.min()),'coverage_max_pct':float(coverage.valid_share_pct.max()),'files':files}
(out/'full_join_validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
