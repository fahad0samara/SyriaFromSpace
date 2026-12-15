from pathlib import Path
import json,sys,numpy as np,pandas as pd,rasterio,geopandas as gpd
from rasterio.merge import merge
from rasterio.warp import transform_geom
from rasterio.features import geometry_mask
from shapely.geometry import mapping
sys.path.insert(0,str(Path.cwd()/'src')); import analyze_chirps_v3_rnl_event_spatial_ndvi as spatial
root=Path.cwd(); mod=root/'data/processed/modis_codab_winter'; out=root/'outputs/work/chirps_v3_rnl_rebuild_20261215'
seasons=[f'{y}-{y+1}' for y in range(2001,2025)]
grid=pd.read_csv(root/'data/external/chirps_v3_daily_rnl_syria/grid_cells.csv').sort_values('cell_id').reset_index(drop=True)
old=pd.read_csv(root/'outputs/reports/chirps_v3_rnl_daily_events/spatial_modis_cell_coverage.csv').set_index('season')
geom_ne=json.loads((root/'data/external/syria_boundary.geojson').read_text(encoding='utf-8'))['features'][0]['geometry']
gdf=gpd.read_file(root/'data/external/hdx_cod_ab_syr/syr_admin0.geojson').to_crs('EPSG:4326'); geom_cod=mapping(gdf.geometry.iloc[0])
rows=[]; first=None
for season in seasons:
 paths=[mod/f'NDVI_{season}_h20v5.tif',mod/f'NDVI_{season}_h21v5.tif']
 with rasterio.open(paths[0]) as a,rasterio.open(paths[1]) as b:
  mos,tr=merge(paths,nodata=-9999)
  if first is None:
   cg=spatial.make_cell_id_grid(grid,mos.shape[1:],tr,a.crs)>0
   codproj=transform_geom('EPSG:4326',a.crs,geom_cod,precision=4); neproj=transform_geom('EPSG:4326',a.crs,geom_ne,precision=2)
   cod=geometry_mask([codproj],out_shape=mos.shape[1:],transform=tr,invert=True)
   ne=geometry_mask([neproj],out_shape=mos.shape[1:],transform=tr,invert=True)
   den_cod=int((cg&cod).sum()); den_ne=int((cg&ne).sum()); bbox_den=int(cg.sum()); first=(tr,mos.shape[1:],den_cod,den_ne,bbox_den)
  valid=np.isfinite(mos[0])&(mos[0]!=-9999)&(mos[0]>=-.2)&(mos[0]<=1)&cg
  valid_cod=int((valid&cod).sum()); valid_ne=int((valid&ne).sum())
  oldrow=old.loc[season]
  rows.append({'season':season,'rasterized_modis_pixels_bbox':bbox_den,'rasterized_modis_pixels_within_codab_boundary':den_cod,'valid_modis_pixels_within_codab_boundary':valid_cod,'valid_share_within_codab_boundary_pct':valid_cod/den_cod*100,'rasterized_modis_pixels_within_natural_earth_boundary':den_ne,'historical_valid_modis_pixels_within_natural_earth_boundary':int(oldrow.valid_modis_pixels_in_chirps_cells),'historical_valid_share_within_natural_earth_boundary_pct':int(oldrow.valid_modis_pixels_in_chirps_cells)/den_ne*100,'boundary_normalized_coverage_delta_pp':valid_cod/den_cod*100-int(oldrow.valid_modis_pixels_in_chirps_cells)/den_ne*100,'legacy_bbox_share_pct':float(oldrow.valid_share_pct),'current_bbox_share_pct':valid_cod/bbox_den*100,'valid_pixels_outside_codab_inside_chirps_cells':int((valid&~cod).sum())})
df=pd.DataFrame(rows); p=out/'modis_two_tile_boundary_normalized_coverage.csv'; df.to_csv(p,index=False,float_format='%.6f')
# merge boundary-normalized fields into the isolated coverage table
cp=out/'spatial_modis_cell_coverage.csv'; cov=pd.read_csv(cp); cov=cov.merge(df[['season','rasterized_modis_pixels_within_codab_boundary','valid_modis_pixels_within_codab_boundary','valid_share_within_codab_boundary_pct']],on='season',how='left',validate='one_to_one'); cov.to_csv(cp,index=False,float_format='%.6f')
# update metadata
mp=out/'spatial_rainfall_ndvi_metadata.json'; meta=json.loads(mp.read_text(encoding='utf-8'))
for rec in meta['coverage']:
 z=df[df.season==rec['season']].iloc[0]
 rec['rasterized_modis_pixels_within_codab_boundary']=int(z.rasterized_modis_pixels_within_codab_boundary)
 rec['valid_share_within_codab_boundary_pct']=float(z.valid_share_within_codab_boundary_pct)
meta['coverage_denominator_note']='The legacy valid_share_pct is the ratio over all rasterized CHIRPS-footprint pixel centres in the rectangular MODIS mosaic extent, including centres outside the country polygon. Use valid_share_within_codab_boundary_pct for in-boundary MODIS coverage.'
meta['boundary_normalized_coverage']={'current_codab_min_pct':float(df.valid_share_within_codab_boundary_pct.min()),'current_codab_max_pct':float(df.valid_share_within_codab_boundary_pct.max()),'legacy_natural_earth_min_pct':float(df.historical_valid_share_within_natural_earth_boundary_pct.min()),'legacy_natural_earth_max_pct':float(df.historical_valid_share_within_natural_earth_boundary_pct.max()),'delta_pp_min':float(df.boundary_normalized_coverage_delta_pp.min()),'delta_pp_max':float(df.boundary_normalized_coverage_delta_pp.max()),'valid_pixels_outside_codab':int(df.valid_pixels_outside_codab_inside_chirps_cells.sum())}
mp.write_text(json.dumps(meta,indent=2,ensure_ascii=False),encoding='utf-8')
# update analysis report
rp=out/'analysis_completion_report.json'; report=json.loads(rp.read_text(encoding='utf-8'))
report['ndvi_coverage_min_pct']=float(df.valid_share_within_codab_boundary_pct.min()); report['ndvi_coverage_max_pct']=float(df.valid_share_within_codab_boundary_pct.max())
report['ndvi_coverage_measure']='valid MODIS pixel centres within CHIRPS cell footprints AND COD-AB Syria boundary; rectangular-extent share retained as a separate diagnostic'
report['limitations'].append('Coverage percentages are reported against pixel centres inside the COD-AB study boundary; the legacy rectangular-mosaic denominator included out-of-boundary pixels and is not directly comparable.')
rp.write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
print('BOUNDARY_NORMALIZED_SUMMARY',df[['valid_share_within_codab_boundary_pct','historical_valid_share_within_natural_earth_boundary_pct','boundary_normalized_coverage_delta_pp']].agg(['min','max','mean']).to_string())
print('DENOMINATORS',first,'OUTSIDE_VALID',int(df.valid_pixels_outside_codab_inside_chirps_cells.sum()))
print('ALL_CURRENT_VALID_IN_CODAB',bool((df.valid_pixels_outside_codab_inside_chirps_cells==0).all()))
