"""Co-locate CHIRPS v3 RNL event metrics with MODIS NDVI on CHIRPS cell footprints.

MODIS sinusoidal pixels are aggregated to each CHIRPS 0.05-degree cell footprint.
WorldCover 2021 is reprojected categorically to the exact MODIS grid. Rainfall
metrics remain cell-wide; class-specific NDVI is compared with the same cell-wide
rainfall exposure, not claimed as a class-specific rainfall measurement.
"""
from __future__ import annotations
from pathlib import Path
import json
import numpy as np
import pandas as pd
import rasterio
from rasterio.features import rasterize
from rasterio.warp import reproject, Resampling
from pyproj import Transformer
from shapely.geometry import Polygon
from scipy.stats import rankdata
ROOT=Path(__file__).resolve().parents[1]
GRID=ROOT/'data/external/chirps_v3_daily_rnl_syria/grid_cells.csv'
EVENTS=ROOT/'outputs/reports/chirps_v3_rnl_daily_events/cell_season_event_metrics.csv'
NDVI=ROOT/'data/processed/modis_national'
LC=ROOT/'data/processed/worldcover2021_modis_grid/ESA_WorldCover_2021_v200_modal_on_MODIS_grid.tif'
OUT=ROOT/'outputs/reports/chirps_v3_rnl_daily_events'
SEASONS=[f'{y}-{y+1}' for y in range(2001,2025)]
CLASSES={10:'Tree cover',20:'Shrubland',30:'Grassland',40:'Cropland',50:'Built-up',60:'Bare / sparse vegetation',90:'Herbaceous wetland'}
METRICS={
 'wet_day_frequency_pct':'Wet-day frequency',
 'event_count':'Event count',
 'longest_dry_spell_days':'Longest dry spell',
 'top_event_share_season_pct':'Top-event share',
 'mean_event_duration_days':'Mean event duration'}

def make_cell_id_grid(grid:pd.DataFrame, shape, transform, crs):
    """Rasterize densified geographic CHIRPS cell footprints onto MODIS grid."""
    project=Transformer.from_crs('EPSG:4326',crs,always_xy=True).transform
    def footprint(lon,lat):
        pts=[]
        for i in range(9):pts.append((lon-.025+.05*i/8,lat-.025))
        for i in range(1,9):pts.append((lon+.025,lat-.025+.05*i/8))
        for i in range(1,9):pts.append((lon+.025-.05*i/8,lat+.025))
        for i in range(1,9):pts.append((lon-.025,lat+.025-.05*i/8))
        return Polygon([project(x,y) for x,y in pts])
    shapes=((footprint(float(r.longitude),float(r.latitude)),int(r.cell_id)+1) for r in grid.itertuples())
    return rasterize(shapes,out_shape=shape,transform=transform,fill=0,dtype='int32',all_touched=False)

def align_landcover(src_path, reference):
    with rasterio.open(src_path) as src:
        dst=np.zeros((reference.height,reference.width),dtype='uint8')
        reproject(src.read(1),dst,src_transform=src.transform,src_crs=src.crs,src_nodata=0,
                  dst_transform=reference.transform,dst_crs=reference.crs,dst_nodata=0,
                  resampling=Resampling.nearest)
    return dst

def aggregate_ndvi(ndvi,cell_ids,classes,cell_count,min_pixels=10):
    """Return cell x [all pixels + land-cover classes] NDVI means and counts."""
    class_codes=[0,*CLASSES]
    valid=(cell_ids>0)&np.isfinite(ndvi)&(ndvi!=-9999)&(ndvi>=-.2)&(ndvi<=1)
    cell=cell_ids[valid].astype('int64')-1
    vals=ndvi[valid].astype('float64')
    cls=classes[valid]
    nclass=len(class_codes);rows=[]
    # all pixels category first, then fixed WorldCover class strata
    for ci,code in enumerate(class_codes):
        m=np.ones(len(cell),dtype=bool) if code==0 else cls==code
        key=cell[m]*nclass+ci
        counts=np.bincount(key,minlength=cell_count*nclass)
        sums=np.bincount(key,weights=vals[m],minlength=cell_count*nclass)
        counts=counts.reshape(cell_count,nclass)[:,ci]
        sums=sums.reshape(cell_count,nclass)[:,ci]
        means=np.divide(sums,counts,out=np.full(cell_count,np.nan),where=counts>=min_pixels)
        for cid in range(cell_count):
            if counts[cid]>=min_pixels:
                rows.append((cid,code,int(counts[cid]),float(means[cid])))
    return pd.DataFrame(rows,columns=['cell_id','class_code','valid_modis_pixels','mean_ndvi'])

def two_way_residual(values,cell_codes,season_codes,tol=1e-9,max_iter=100):
    """Alternating-projection residuals for cell and season fixed effects."""
    r=np.asarray(values,dtype='float64').copy();r-=r.mean()
    for _ in range(max_iter):
        old=r.copy()
        for codes in (cell_codes,season_codes):
            sums=np.bincount(codes,weights=r);counts=np.bincount(codes)
            means=sums/np.maximum(counts,1);r-=means[codes]
        if np.max(np.abs(r-old))<tol:break
    return r

def partial_rank_association(frame,xcol,ycol,pcol='season_precip_mm',control_precip=False):
    x=rankdata(frame[xcol].to_numpy(dtype=float));y=rankdata(frame[ycol].to_numpy(dtype=float))
    cells,pd_cells=np.unique(frame.cell_id.to_numpy(),return_inverse=True)
    seasons,pd_seasons=np.unique(frame.season.to_numpy(),return_inverse=True)
    xr=two_way_residual(x,pd_cells,pd_seasons);yr=two_way_residual(y,pd_cells,pd_seasons)
    if control_precip:
        p=rankdata(frame[pcol].to_numpy(dtype=float));pr=two_way_residual(p,pd_cells,pd_seasons)
        A=np.column_stack([np.ones(len(pr)),pr])
        xr=xr-A@np.linalg.lstsq(A,xr,rcond=None)[0];yr=yr-A@np.linalg.lstsq(A,yr,rcond=None)[0]
    if np.std(xr)==0 or np.std(yr)==0:return float('nan')
    return float(np.corrcoef(xr,yr)[0,1])

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    grid=pd.read_csv(GRID).sort_values('cell_id').reset_index(drop=True)
    if not np.array_equal(grid.cell_id.to_numpy(),np.arange(len(grid))):raise ValueError('CHIRPS cell ids are not contiguous')
    events=pd.read_csv(EVENTS)
    events=events[events.configuration.isin(['t0p1_consecutive','t1_consecutive','t5_consecutive','t1_bridge1day'])].copy()
    if events.cell_id.nunique()!=len(grid):raise ValueError('Rainfall event grid cell support differs from CHIRPS grid')
    panels=[];coverage=[]
    with rasterio.open(NDVI/f'NDVI_{SEASONS[0]}.tif') as ref:
        cell_grid=make_cell_id_grid(grid,ref.shape,ref.transform,ref.crs)
        classes=align_landcover(LC,ref)
        cell_pixel_counts=np.bincount(cell_grid.ravel(),minlength=len(grid)+1)[1:]
        if np.any(cell_pixel_counts==0):raise ValueError('One or more CHIRPS cell footprints contain no MODIS grid centres')
        print('SPATIAL_GRID',ref.shape,'MODIS pixels in CHIRPS cells',int((cell_grid>0).sum()),'cells',len(grid),'pixels/cell median',float(np.median(cell_pixel_counts)),flush=True)
        for season in SEASONS:
            with rasterio.open(NDVI/f'NDVI_{season}.tif') as src:
                if src.shape!=ref.shape or src.transform!=ref.transform or src.crs!=ref.crs:raise ValueError(f'NDVI grid mismatch: {season}')
                ndvi=src.read(1)
            agg=aggregate_ndvi(ndvi,cell_grid,classes,len(grid),min_pixels=10)
            agg['season']=season
            panels.append(agg)
            valid=np.isfinite(ndvi)&(ndvi!=-9999)&(ndvi>=-.2)&(ndvi<=1)&(cell_grid>0)
            coverage.append({'season':season,'valid_modis_pixels_in_chirps_cells':int(valid.sum()),'rasterized_modis_pixels':int((cell_grid>0).sum()),'valid_share_pct':float(valid.sum()/(cell_grid>0).sum()*100),'cells_with_valid_ndvi':int(np.unique(cell_grid[valid]).size)})
            print('NDVI_AGGREGATED',season,'cell-class rows',len(agg),'valid MODIS pixels',int(valid.sum()),flush=True)
    panel=pd.concat(panels,ignore_index=True)
    panel['landcover_class']=panel.class_code.map({0:'All valid MODIS pixels',**CLASSES})
    panel.to_csv(OUT/'spatial_cell_season_landcover_ndvi.csv',index=False,float_format='%.8f')
    cov=pd.DataFrame(coverage);cov.to_csv(OUT/'spatial_modis_cell_coverage.csv',index=False,float_format='%.6f')
    event=events.merge(grid[['cell_id','longitude','latitude']],on='cell_id',how='left',validate='many_to_one')
    merged=event.merge(panel,on=['season','cell_id'],how='inner',validate='many_to_many')
    merged=merged.merge(pd.DataFrame({'class_code':[0,*CLASSES.keys()],'landcover_class':['All valid MODIS pixels',*CLASSES.values()]}),on='class_code',how='left',suffixes=('','_class'))
    merged.to_csv(OUT/'spatial_rainfall_ndvi_cell_panel.csv',index=False,float_format='%.8f')
    results=[]
    for config in ['t1_consecutive','t0p1_consecutive','t5_consecutive','t1_bridge1day']:
        for code,label in [(0,'All valid MODIS pixels'),*CLASSES.items()]:
            z=merged[(merged.configuration==config)&(merged.class_code==code)].dropna(subset=['mean_ndvi'])
            for metric,mlabel in METRICS.items():
                if len(z)<1000 or z.cell_id.nunique()<100:rho=rho_p=np.nan
                else:
                    rho=partial_rank_association(z,metric,'mean_ndvi',control_precip=False)
                    rho_p=partial_rank_association(z,metric,'mean_ndvi',control_precip=True)
                results.append({'configuration':config,'class_code':code,'landcover_class':label,'metric':metric,'metric_label':mlabel,'cell_season_pairs':len(z),'unique_cells':z.cell_id.nunique(),'seasons':z.season.nunique(),'two_way_fixed_effect_partial_rank_rho':rho,'two_way_fixed_effect_partial_rank_rho_controlling_season_precip':rho_p,'minimum_modis_pixels_per_cell_class':10})
    res=pd.DataFrame(results);res.to_csv(OUT/'spatial_rainfall_ndvi_associations.csv',index=False,float_format='%.8f')
    meta={'rainfall':'CHIRPS v3 RNL daily event metrics, existing cell_season_event_metrics.csv','vegetation':'MOD13Q1.061 winter Oct-Apr median NDVI, DetailedQA screened','landcover':'ESA WorldCover 2021 v200 modal class raster; nearest-neighbour aligned to exact MODIS national grid','spatial_support':'Densified 0.05-degree CHIRPS cell footprints transformed from EPSG:4326 to MODIS sinusoidal; MODIS pixel centres assigned by rasterization; equal-area sinusoidal pixels averaged within each CHIRPS cell and class','minimum_pixels_per_cell_class':10,'panel_rows':len(merged),'class_rows':len(panel),'coverage':coverage,'associations':'Spearman rank variables residualized for CHIRPS cell and season fixed effects by alternating projections; partial version additionally residualizes rank of seasonal precipitation total','limitations':['MODIS and CHIRPS grids differ in resolution; MODIS pixels are aggregated to CHIRPS cell footprints, not resampled to artificial fine rainfall detail.','Rainfall event metrics are CHIRPS cell-wide and are repeated for each land-cover stratum within the cell; no class-specific rainfall exposure is claimed.','CHIRPS v3 RNL daily timing is ERA5-driven disaggregation of pentadal totals, not independent daily gauge observations.','WorldCover 2021 is fixed across all historical seasons and does not capture historical land-cover change.','NDVI and rainfall are both remote-sensing/reanalysis-derived; no ground-truth validation or causal inference.','Cell and season fixed effects do not eliminate spatial autocorrelation, serial dependence, land management, irrigation, phenology, or other confounding.']}
    (OUT/'spatial_rainfall_ndvi_metadata.json').write_text(json.dumps(meta,indent=2),encoding='utf-8')
    print('SPATIAL_PANEL',len(merged),'cell-season-class pairs',flush=True)
    print(res[res.configuration.eq('t1_consecutive')].to_string(index=False),flush=True)
if __name__=='__main__':main()
