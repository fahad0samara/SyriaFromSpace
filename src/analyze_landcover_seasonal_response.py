
"""Seasonal MODIS NDVI response by 2021 WorldCover class and governorate.

Uses fixed 2021 land-cover strata; does not infer historical transitions.
Correlations with CHIRPS are descriptive and are not causal or significance tests.
"""
from __future__ import annotations
from pathlib import Path
import json
import numpy as np
import pandas as pd
import geopandas as gpd
import rasterio
from rasterio.features import geometry_mask
from rasterio.warp import transform_geom
from rasterio.windows import Window
from shapely.geometry import mapping

ROOT=Path(__file__).resolve().parents[1]
MODIS=ROOT/'data/processed/modis_codab_winter'
LC=ROOT/'data/processed/worldcover2021_modis_grid/ESA_WorldCover_2021_v200_modal_on_MODIS_grid.tif'
TREND=ROOT/'data/processed/spatial_ndvi_trends/NDVI_OLS_SLOPE_PER_DECADE.tif'
ADM1=ROOT/'data/external/hdx_cod_ab_syr/syr_admin1.geojson'
GOV_METRICS=ROOT/'outputs/reports/governorate_winter_metrics.csv'
REPORT=ROOT/'outputs/reports'
FIG=ROOT/'outputs/figures'
SEASONS=[f'{y}-{y+1}' for y in range(2001,2025)]
TILES=('h20v5','h21v5')
CHUNK=192
NODATA=-9999.0
MIN_CLASS_PIXELS=100
CLASSES={10:'Tree cover',20:'Shrubland',30:'Grassland',40:'Cropland',50:'Built-up',
         60:'Bare / sparse vegetation',70:'Snow and ice',80:'Permanent water',
         90:'Herbaceous wetland',95:'Mangroves',100:'Moss and lichen'}
EXCLUDED={70,80,95,100}

def source_grid():
    with rasterio.open(MODIS/f'NDVI_{SEASONS[0]}_{TILES[0]}.tif') as a, rasterio.open(MODIS/f'NDVI_{SEASONS[0]}_{TILES[1]}.tif') as b:
        if a.height!=b.height or a.transform.e!=b.transform.e or a.transform.a!=b.transform.a:
            raise RuntimeError('MODIS tile dimensions/resolution mismatch')
        if abs((a.transform.c+a.width*a.transform.a)-b.transform.c)>0.01:
            raise RuntimeError('MODIS tiles are not contiguous')
        grid=dict(height=a.height,width=a.width+b.width,left_width=a.width,right_width=b.width,
                  transform=a.transform,crs=a.crs)
    return grid

def main():
    if not LC.exists(): raise FileNotFoundError(LC)
    grid=source_grid()
    adm=gpd.read_file(ADM1).to_crs('EPSG:4326')
    govs=[]
    with rasterio.open(TREND) as ref, rasterio.open(LC) as lc:
        if ref.width!=grid['width'] or ref.height!=grid['height'] or ref.transform!=grid['transform'] or ref.crs!=grid['crs']:
            raise RuntimeError('MODIS season grid differs from pixel trend grid')
        if lc.crs!=ref.crs or lc.transform.a!=ref.transform.a or lc.transform.e!=ref.transform.e:
            raise RuntimeError('WorldCover and MODIS grids differ in resolution/CRS')
        col0=round((lc.transform.c-ref.transform.c)/ref.transform.a)
        row0=round((lc.transform.f-ref.transform.f)/ref.transform.e)
        if rasterio.windows.transform(Window(col0,row0,lc.width,lc.height),ref.transform)!=lc.transform:
            raise RuntimeError('WorldCover crop is not aligned to MODIS seasonal grid')
        for _,g in adm.iterrows():
            geom=transform_geom('EPSG:4326',ref.crs,mapping(g.geometry),precision=6)
            govs.append((g['adm1_name'],g['adm1_pcode'],geom))
        print('GRID_OK',grid['width'],grid['height'],'worldcover',lc.width,lc.height,'offset',col0,row0,flush=True)
        rows=[]
        for season in SEASONS:
            sums=np.zeros((len(govs),101),dtype='float64')
            counts=np.zeros((len(govs),101),dtype='int64')
            for row in range(0,lc.height,CHUNK):
                h=min(CHUNK,lc.height-row)
                win_lc=Window(0,row,lc.width,h)
                win_mod=Window(col0,row0+row,lc.width,h)
                classes=lc.read(1,window=win_lc)
                ndvi=np.full((h,lc.width),NODATA,dtype='float32')
                with rasterio.open(MODIS/f'NDVI_{season}_{TILES[0]}.tif') as left, rasterio.open(MODIS/f'NDVI_{season}_{TILES[1]}.tif') as right:
                    start=col0; end=col0+lc.width
                    l0=max(0,start); l1=min(grid['left_width'],end)
                    if l1>l0:
                        ndvi[:,l0-start:l1-start]=left.read(1,window=Window(l0,row0+row,l1-l0,h))
                    r0=max(grid['left_width'],start); r1=min(grid['width'],end)
                    if r1>r0:
                        ndvi[:,r0-start:r1-start]=right.read(1,window=Window(r0-grid['left_width'],row0+row,r1-r0,h))
                valid=np.isfinite(ndvi)&(ndvi!=NODATA)&(ndvi>=-0.2)&(ndvi<=1.0)&(classes>0)
                for gi,(name,pcode,geom) in enumerate(govs):
                    inside=geometry_mask([geom],out_shape=(h,lc.width),
                        transform=rasterio.windows.transform(win_lc,lc.transform),
                        invert=True,all_touched=False)
                    m=valid&inside
                    if not m.any(): continue
                    codes=classes[m].astype('int16')
                    vals=ndvi[m].astype('float64')
                    counts[gi]+=np.bincount(codes,minlength=101)[:101]
                    sums[gi]+=np.bincount(codes,weights=vals,minlength=101)[:101]
            for gi,(name,pcode,_) in enumerate(govs):
                for code,label in CLASSES.items():
                    n=int(counts[gi,code])
                    rows.append({'season':season,'adm1_name':name,'adm1_pcode':pcode,
                        'class_code':code,'landcover_class':label,'valid_pixel_count':n,
                        'mean_ndvi':float(sums[gi,code]/n) if n else np.nan,
                        'interpretation':'Excluded from vegetation response' if code in EXCLUDED else 'Descriptive seasonal NDVI'})
            print('SEASON_DONE',season,'valid',int(counts.sum()),flush=True)
    seasonal=pd.DataFrame(rows)
    rain=pd.read_csv(GOV_METRICS,encoding='utf-8')
    rain=rain[['season','adm1_pcode','chirps_area_weighted_mean_mm','chirps_valid_cell_share_pct']]
    seasonal=seasonal.merge(rain,on=['season','adm1_pcode'],how='left',validate='many_to_one')
    REPORT.mkdir(parents=True,exist_ok=True)
    seasonal.to_csv(REPORT/'landcover_seasonal_ndvi_by_governorate.csv',index=False,float_format='%.8f')
    # Descriptive across-season Pearson/Spearman correlations; suppress tiny strata.
    corr=[]
    for (pcode,name,code,label),part in seasonal.groupby(['adm1_pcode','adm1_name','class_code','landcover_class']):
        part=part[(part.valid_pixel_count>=MIN_CLASS_PIXELS)&part.mean_ndvi.notna()&part.chirps_area_weighted_mean_mm.notna()]
        veg=code not in EXCLUDED
        if len(part)>=12 and veg:
            pear=float(part.mean_ndvi.corr(part.chirps_area_weighted_mean_mm,method='pearson'))
            spear=float(part.mean_ndvi.corr(part.chirps_area_weighted_mean_mm,method='spearman'))
        else: pear=np.nan; spear=np.nan
        corr.append({'adm1_pcode':pcode,'adm1_name':name,'class_code':code,'landcover_class':label,
          'paired_seasons':len(part),'minimum_class_pixels_per_season':MIN_CLASS_PIXELS,
          'pearson_r_ndvi_vs_chirps':pear,'spearman_rho_ndvi_vs_chirps':spear,
          'interpretation':'Descriptive association only; no causal or significance inference' if veg else 'Excluded class'})
    corr=pd.DataFrame(corr)
    corr.to_csv(REPORT/'landcover_seasonal_ndvi_chirps_association.csv',index=False,float_format='%.8f')
    # Country-level class-season mean, weighted by valid MODIS pixel count.
    country_rows=[]
    eligible=seasonal[~seasonal.class_code.isin(EXCLUDED)]
    for (season,code,label),part in eligible.groupby(['season','class_code','landcover_class']):
        valid=part[(part.valid_pixel_count>0)&part.mean_ndvi.notna()]
        country_rows.append({'season':season,'class_code':code,'landcover_class':label,
            'mean_ndvi':float(np.average(valid.mean_ndvi,weights=valid.valid_pixel_count)) if len(valid) else np.nan,
            'valid_pixel_count':int(valid.valid_pixel_count.sum())})
    country=pd.DataFrame(country_rows)
    country.to_csv(REPORT/'landcover_seasonal_ndvi_country.csv',index=False,float_format='%.8f')
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,ax=plt.subplots(figsize=(11,6),dpi=180)
    for code,label in CLASSES.items():
        if code in EXCLUDED: continue
        part=country[country.class_code==code]
        if len(part): ax.plot(part.season,part.mean_ndvi,marker='o',markersize=2.5,label=label)
    ax.set_title('Syria winter NDVI by 2021 land-cover class (2001–02 to 2024–25)',weight='bold')
    ax.set_ylabel('Pixel-weighted mean NDVI'); ax.set_xlabel('Winter season')
    ax.tick_params(axis='x',rotation=60); ax.grid(alpha=.2); ax.legend(ncol=2,fontsize=8)
    fig.tight_layout(); FIG.mkdir(parents=True,exist_ok=True)
    fig.savefig(FIG/'syria_seasonal_ndvi_by_landcover_class.png',bbox_inches='tight'); plt.close(fig)
    print('SEASONAL_LANDCOVER_COMPLETE',len(seasonal),'rows',len(corr),'correlation strata',flush=True)
    print('COUNTRY_CLASS_SEASONS',len(country),flush=True)

if __name__=='__main__': main()


