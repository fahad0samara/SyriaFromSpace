"""Stratify pixel-wise MODIS winter NDVI changes by ESA WorldCover 2021 classes.

WorldCover is a fixed 2021 reference classification, not a historical land-cover
transition record. Categorical resampling uses the modal 10 m class per MODIS cell.
"""
from __future__ import annotations
import json
from pathlib import Path
import numpy as np
import pandas as pd
import geopandas as gpd
import rasterio
from rasterio.warp import reproject, Resampling, transform_bounds, transform_geom
from rasterio.windows import from_bounds, Window
from rasterio.features import geometry_mask
from shapely.geometry import mapping

ROOT=Path(__file__).resolve().parents[1]
BOUNDARY=ROOT/'data/external/hdx_cod_ab_syr/syr_admin0.geojson'
ADM1=ROOT/'data/external/hdx_cod_ab_syr/syr_admin1.geojson'
TREND=ROOT/'data/processed/spatial_ndvi_trends/NDVI_OLS_SLOPE_PER_DECADE.tif'
CHANGE=ROOT/'data/processed/spatial_ndvi_trends/NDVI_LATE5_MINUS_EARLY5.tif'
COUNT=ROOT/'data/processed/spatial_ndvi_trends/NDVI_VALID_SEASONS_COUNT.tif'
OUT=ROOT/'data/processed/worldcover2021_modis_grid'
REPORT=ROOT/'outputs/reports'
FIG=ROOT/'outputs/figures'
NODATA=-9999.0
CHUNK=256
MIN_VALID=18
CLASSES={
 10:'Tree cover',20:'Shrubland',30:'Grassland',40:'Cropland',50:'Built-up',
 60:'Bare / sparse vegetation',70:'Snow and ice',80:'Permanent water',
 90:'Herbaceous wetland',95:'Mangroves',100:'Moss and lichen'}


def worldcover_items(country_bounds):
    from pystac_client import Client
    import planetary_computer
    cat=Client.open('https://planetarycomputer.microsoft.com/api/stac/v1')
    items=list(cat.search(collections=['esa-worldcover'],bbox=list(country_bounds),limit=100).items())
    selected=[]
    for item in items:
        if '_2021_v200_' not in item.id or 'map' not in item.assets: continue
        selected.append(planetary_computer.sign(item))
    if not selected: raise RuntimeError('No ESA WorldCover 2021 v200 tiles found for Syria')
    return selected


def worldcover_array_is_valid(array, expected_shape, inside_mask):
    """Return True only for a correctly cropped, country-masked categorical grid."""
    arr=np.asarray(array)
    inside=np.asarray(inside_mask,dtype=bool)
    if arr.shape!=tuple(expected_shape) or inside.shape!=arr.shape:
        return False
    if np.any(arr[~inside]!=0):
        return False
    allowed=np.array([0,*CLASSES.keys()],dtype=arr.dtype)
    return bool(np.isin(arr,allowed).all())


def build_worldcover_grid():
    OUT.mkdir(parents=True,exist_ok=True)
    with rasterio.open(TREND) as ref:
        target_crs=ref.crs; target_transform=ref.transform
        country=gpd.read_file(BOUNDARY).to_crs('EPSG:4326')
        geom=country.geometry.union_all()
        bounds=transform_bounds('EPSG:4326',target_crs,*geom.bounds,densify_pts=41)
        win=from_bounds(*bounds,transform=target_transform).round_offsets().round_lengths()
        win=Window(max(0,win.col_off),max(0,win.row_off),
                   min(ref.width-max(0,win.col_off),win.width),
                   min(ref.height-max(0,win.row_off),win.height))
        dst_transform=rasterio.windows.transform(win,target_transform)
        width,height=int(win.width),int(win.height)
        profile=ref.profile.copy(); profile.update(width=width,height=height,transform=dst_transform,
            count=1,dtype='uint8',nodata=0,compress='deflate',predictor=2,tiled=True,blockxsize=256,blockysize=256)
    tiles=worldcover_items(geom.bounds)
    tile_ids=[x.id for x in tiles]
    print('WORLDCOVER_TILES',len(tiles),tile_ids,flush=True)
    outpath=OUT/'ESA_WorldCover_2021_v200_modal_on_MODIS_grid.tif'
    metadata_path=OUT/'worldcover_metadata.json'
    country_geom=__import__('rasterio.warp',fromlist=['transform_geom']).transform_geom('EPSG:4326',target_crs,mapping(geom),precision=6)
    inside=geometry_mask([country_geom],out_shape=(height,width),transform=dst_transform,invert=True,all_touched=False)
    if outpath.exists() and metadata_path.exists():
        try:
            with rasterio.open(outpath) as existing:
                existing_array=existing.read(1)
                reusable=(existing.width==width and existing.height==height
                    and existing.transform==dst_transform and existing.crs==target_crs
                    and existing.nodata==0
                    and worldcover_array_is_valid(existing_array,(height,width),inside))
            if reusable:
                meta=json.loads(metadata_path.read_text(encoding='utf-8'))
                meta.update({'license':'CC BY 4.0','doi':'10.5281/zenodo.7254221','access_date':'2026-11-28','country_mask_applied':True,'boundary':'HDX/OCHA COD-AB Syria ADM0 v02'})
                metadata_path.write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf-8')
                REPORT.mkdir(parents=True,exist_ok=True)
                (REPORT/'worldcover2021_metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf-8')
                print('WORLDCOVER_GRID_REUSE_VALIDATED',outpath.stat().st_size,flush=True)
                return outpath
            print('WORLDCOVER_EXISTING_GRID_REJECTED_REBUILDING',flush=True)
        except Exception as exc:
            print('WORLDCOVER_EXISTING_GRID_REJECTED_REBUILDING',type(exc).__name__,str(exc),flush=True)
    mosaic=np.zeros((height,width),dtype='uint8')
    print('WORLDCOVER_TARGET_GRID',width,height,'cells',width*height,flush=True)
    for idx,item in enumerate(tiles,1):
            href=item.assets['map'].href
            with rasterio.Env(GDAL_HTTP_USERAGENT='SyriaFromSpace/1.0',GDAL_HTTP_MAX_RETRY='5',GDAL_HTTP_TIMEOUT='90'):
                with rasterio.open(href) as src:
                    tile=np.zeros((height,width),dtype='uint8')
                    reproject(source=rasterio.band(src,1),destination=tile,
                        src_transform=src.transform,src_crs=src.crs,src_nodata=src.nodata or 0,
                        dst_transform=dst_transform,dst_crs=target_crs,dst_nodata=0,
                        resampling=Resampling.mode,num_threads=2,init_dest_nodata=True)
            fill=(mosaic==0)&(tile!=0)
            mosaic[fill]=tile[fill]
            print('WORLDCOVER_TILE_DONE',idx,len(tiles),item.id,'cells',int(np.count_nonzero(fill)),flush=True)
    mosaic[~inside]=0
    if not worldcover_array_is_valid(mosaic,(height,width),inside):
        raise RuntimeError('WorldCover grid failed shape / class / country-mask validation')
    buildpath=outpath.with_name(outpath.stem+'.building.tif')
    with rasterio.open(buildpath,'w',**profile) as dst:
        dst.write(mosaic,1)
        dst.update_tags(product='ESA WorldCover 2021 v200',resolution='10 m source; modal aggregation to native MODIS grid',
            resampling='categorical mode',reference_year='2021',source_collection='esa-worldcover',boundary='HDX/OCHA COD-AB Syria ADM0 v02')
    with rasterio.open(buildpath) as check:
        if (check.width!=width or check.height!=height or check.transform!=dst_transform
                or check.crs!=target_crs or check.nodata!=0
                or not worldcover_array_is_valid(check.read(1),(height,width),inside)):
            buildpath.unlink(missing_ok=True)
            raise RuntimeError('Temporary WorldCover GeoTIFF failed post-write validation')
    buildpath.replace(outpath)
    meta={'source':'ESA WorldCover 2021 v200','collection':'esa-worldcover','source_resolution_m':10,
          'target_grid':'MODIS sinusoidal grid matching Syria COD-AB MOD13Q1 composites',
          'resampling':'modal categorical aggregation (Resampling.mode)','reference_year':2021,
          'tile_ids':tile_ids,'output':str(outpath.relative_to(ROOT)),'class_codes':CLASSES}
    (OUT/'worldcover_metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf-8')
    return outpath


def summarize_strata(lc,slope,change,count,zone_mask,classes=CLASSES,min_valid=MIN_VALID):
    rows=[]
    base=zone_mask & (lc>0)
    for code,name in classes.items():
        m=base & (lc==code)
        n_class=int(m.sum())
        valid=m & (count>=min_valid) & (slope!=NODATA) & (change!=NODATA)
        s=slope[valid].astype('float64'); c=change[valid].astype('float64')
        interpretable=(code!=80)
        rows.append({'class_code':code,'landcover_class':name,'class_pixel_count':n_class,
          'trend_valid_pixel_count':int(valid.sum()),'trend_valid_share_pct':100*valid.sum()/n_class if n_class else np.nan,
          'class_share_within_zone_pct':100*n_class/base.sum() if base.sum() else np.nan,
          'ndvi_interpretation':'Descriptive NDVI indicator' if interpretable else 'Excluded: permanent-water class',
          'mean_ndvi_slope_per_decade':float(s.mean()) if len(s) and interpretable else np.nan,
          'median_ndvi_slope_per_decade':float(np.median(s)) if len(s) and interpretable else np.nan,
          'positive_slope_pixel_pct':100*float(np.mean(s>0)) if len(s) and interpretable else np.nan,
          'negative_slope_pixel_pct':100*float(np.mean(s<0)) if len(s) and interpretable else np.nan,
          'mean_late5_minus_early5_ndvi':float(c.mean()) if len(c) and interpretable else np.nan,
          'median_late5_minus_early5_ndvi':float(np.median(c)) if len(c) and interpretable else np.nan})
    return rows


def aggregate_governorates(lc_path):
    adm1=gpd.read_file(ADM1).to_crs('EPSG:4326')
    rows=[]
    with rasterio.open(lc_path) as lc_ds, rasterio.open(TREND) as s_ds, rasterio.open(CHANGE) as c_ds, rasterio.open(COUNT) as n_ds:
        if lc_ds.crs!=s_ds.crs or lc_ds.transform.a!=s_ds.transform.a or lc_ds.transform.e!=s_ds.transform.e:
            raise RuntimeError('WorldCover and NDVI trend pixel grids differ')
        col_off=round((lc_ds.transform.c-s_ds.transform.c)/s_ds.transform.a)
        row_off=round((lc_ds.transform.f-s_ds.transform.f)/s_ds.transform.e)
        expected=rasterio.windows.transform(Window(col_off,row_off,lc_ds.width,lc_ds.height),s_ds.transform)
        if expected!=lc_ds.transform:
            raise RuntimeError('WorldCover crop is not aligned to the NDVI grid')
        pixel_area_km2=abs(lc_ds.transform.a*lc_ds.transform.e)/1e6
        print('ALIGNED_SOURCE_WINDOW',col_off,row_off,lc_ds.width,lc_ds.height,'pixel_area_km2',pixel_area_km2,flush=True)
        for _,gov in adm1.iterrows():
            all_parts={k:[] for k in CLASSES}
            totals={k:0 for k in CLASSES}; valid_totals={k:0 for k in CLASSES}
            for row in range(0,lc_ds.height,CHUNK):
                h=min(CHUNK,lc_ds.height-row); w=Window(0,row,lc_ds.width,h)
                lc=lc_ds.read(1,window=w)
                source_window=Window(col_off,row_off+row,lc_ds.width,h)
                s=s_ds.read(1,window=source_window); c=c_ds.read(1,window=source_window); n=n_ds.read(1,window=source_window)
                gov_geom=transform_geom('EPSG:4326',lc_ds.crs,mapping(gov.geometry),precision=6)
                inside=geometry_mask([gov_geom],out_shape=(h,lc_ds.width),
                    transform=rasterio.windows.transform(w,lc_ds.transform),invert=True,all_touched=False)
                for code in CLASSES:
                    m=inside&(lc==code)
                    totals[code]+=int(m.sum())
                    v=m&(n>=MIN_VALID)&(s!=NODATA)&(c!=NODATA)
                    valid_totals[code]+=int(v.sum())
                    if v.any(): all_parts[code].append(np.column_stack((s[v],c[v])))
            zone_rows=[]
            for code,name in CLASSES.items():
                arr=np.concatenate(all_parts[code],axis=0) if all_parts[code] else np.empty((0,2))
                ss=arr[:,0]; cc=arr[:,1]; total=totals[code]; valid=valid_totals[code]
                interpretable=(code!=80)
                zone_rows.append({'adm1_name':gov['adm1_name'],'adm1_pcode':gov['adm1_pcode'],
                    'class_code':code,'landcover_class':name,'class_pixel_count':total,
                    'class_area_km2':total*pixel_area_km2,
                    'trend_valid_pixel_count':valid,'trend_valid_share_pct':100*valid/total if total else np.nan,
                    'class_share_within_governorate_pct':100*total/sum(totals.values()) if sum(totals.values()) else np.nan,
                    'ndvi_interpretation':'Descriptive NDVI indicator' if interpretable else 'Excluded: permanent-water class',
                    'mean_ndvi_slope_per_decade':float(ss.mean()) if len(ss) and interpretable else np.nan,
                    'median_ndvi_slope_per_decade':float(np.median(ss)) if len(ss) and interpretable else np.nan,
                    'positive_slope_pixel_pct':100*float(np.mean(ss>0)) if len(ss) and interpretable else np.nan,
                    'negative_slope_pixel_pct':100*float(np.mean(ss<0)) if len(ss) and interpretable else np.nan,
                    'mean_late5_minus_early5_ndvi':float(cc.mean()) if len(cc) and interpretable else np.nan,
                    'median_late5_minus_early5_ndvi':float(np.median(cc)) if len(cc) and interpretable else np.nan})
            rows.extend(zone_rows)
            print('STRATA_GOVERNORATE_DONE',gov['adm1_name'],'pixels',sum(totals.values()),flush=True)
    df=pd.DataFrame(rows)
    REPORT.mkdir(parents=True,exist_ok=True)
    df.to_csv(REPORT/'landcover_stratified_ndvi_summary.csv',index=False,float_format='%.8f')
    (REPORT/'landcover_stratified_ndvi_summary.json').write_text(df.to_json(orient='records',force_ascii=False,indent=2),encoding='utf-8')
    return df


def make_figures(lc_path,df):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    FIG.mkdir(parents=True,exist_ok=True)
    # Land-cover reference map, categorical and intentionally labelled as 2021.
    palette={10:'#006400',20:'#ffbb22',30:'#ffff4c',40:'#f096ff',50:'#fa0000',60:'#b4b4b4',
             70:'#f0f0f0',80:'#0064c8',90:'#0096a0',95:'#00cf75',100:'#fae6a0'}
    with rasterio.open(lc_path) as ds:
        a=ds.read(1); extent=(ds.bounds.left,ds.bounds.right,ds.bounds.bottom,ds.bounds.top)
    from matplotlib.colors import ListedColormap,BoundaryNorm
    codes=list(CLASSES); cmap=ListedColormap([palette[x] for x in codes]); norm=BoundaryNorm([x-5 for x in codes]+[105],cmap.N)
    fig,ax=plt.subplots(figsize=(10,8),dpi=180)
    ax.imshow(np.ma.masked_equal(a,0),extent=extent,origin='upper',cmap=cmap,norm=norm,interpolation='nearest')
    gpd.read_file(ADM1).to_crs(ds.crs).boundary.plot(ax=ax,color='#222222',linewidth=.35)
    ax.set_title('Syria: ESA WorldCover 2021 v200 (modal class on MODIS grid)',weight='bold')
    ax.set_xlabel('MODIS sinusoidal X (m)'); ax.set_ylabel('MODIS sinusoidal Y (m)')
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(facecolor=palette[k],label=f'{k} {CLASSES[k]}') for k in codes],
        loc='lower left',bbox_to_anchor=(1.01,0),frameon=False,fontsize=7)
    fig.tight_layout(); fig.savefig(FIG/'syria_worldcover2021_landcover_modis_grid.png',bbox_inches='tight'); plt.close(fig)
    # Countrywide class-level summary from governorate pixel-weighted summaries.
    total=df[df.class_code!=80].groupby(['class_code','landcover_class'],as_index=False).apply(
        lambda x: pd.Series({'pixels':x.class_pixel_count.sum(),
          'mean_slope':np.average(x.mean_ndvi_slope_per_decade.fillna(0),weights=x.trend_valid_pixel_count.clip(lower=0)) if x.trend_valid_pixel_count.sum()>0 else np.nan,
          'positive_pct':np.average(x.positive_slope_pixel_pct.fillna(0),weights=x.trend_valid_pixel_count.clip(lower=0)) if x.trend_valid_pixel_count.sum()>0 else np.nan,
          'mean_change':np.average(x.mean_late5_minus_early5_ndvi.fillna(0),weights=x.trend_valid_pixel_count.clip(lower=0)) if x.trend_valid_pixel_count.sum()>0 else np.nan,
          'valid':x.trend_valid_pixel_count.sum()})).reset_index(drop=True)
    total=total[total.valid>0].sort_values('mean_slope')
    fig,ax=plt.subplots(figsize=(10,6),dpi=180)
    colors=[palette[int(k)] for k in total.class_code]
    ax.barh(total.landcover_class,total.mean_slope,color=colors)
    ax.axvline(0,color='#333333',linewidth=.8); ax.set_xlabel('Mean pixel-wise OLS NDVI slope per decade')
    ax.set_title('Winter NDVI trend by 2021 land-cover class (Syria)',weight='bold')
    ax.grid(axis='x',alpha=.2); fig.tight_layout(); fig.savefig(FIG/'ndvi_trend_by_worldcover_class.png',bbox_inches='tight'); plt.close(fig)
    total.to_csv(REPORT/'syria_landcover_class_summary.csv',index=False,float_format='%.8f')
    return total


def main():
    lc=build_worldcover_grid()
    df=aggregate_governorates(lc)
    total=make_figures(lc,df)
    print('LANDCOVER_STRATIFICATION_COMPLETE',len(df),'governorate-class rows',flush=True)
    print(total.to_string(index=False),flush=True)

if __name__=='__main__': main()
