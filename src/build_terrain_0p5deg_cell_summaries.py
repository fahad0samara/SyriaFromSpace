from __future__ import annotations
import math,re
from pathlib import Path
import numpy as np,pandas as pd,requests,rasterio,planetary_computer as pc,geopandas as gpd
from rasterio.warp import reproject,transform_bounds
from rasterio.enums import Resampling
from rasterio.transform import from_origin,Affine
from rasterio.windows import Window,from_bounds
from terrain_derivatives import derive_terrain_metrics
from rasterio.features import geometry_mask
from scipy.stats import spearmanr,pearsonr
ROOT=Path(__file__).resolve().parents[1]; R=ROOT/'outputs'/'reports'; F=ROOT/'outputs'/'figures'
points=pd.read_csv(R/'chirps_nasa_power_merra2_point_month_comparison.csv')[['lon','lat']].drop_duplicates().sort_values(['lat','lon']).reset_index(drop=True)
if len(points)!=76: raise RuntimeError(f'Expected 76 lattice sites; got {len(points)}')
admin=gpd.read_file(ROOT/'data/external/hdx_cod_ab_syr/syr_admin0.geojson').to_crs('EPSG:6933')
if len(admin)!=1: raise RuntimeError(f'Expected one ADM0 polygon, got {len(admin)}')
syria_geom=admin.geometry.union_all()
BASE='https://planetarycomputer.microsoft.com/api/stac/v1'
products=[('cop-dem-glo-30','copernicus','data',r'_N(\d{2})_00_E(\d{3})_00_DEM$'),('nasadem','nasadem','elevation',r'_n(\d{2})e(\d{3})$')]
RES=250.0; rows=[]
for collection,label,asset_key,pattern in products:
    # The outer edge of the 76 half-degree sampling cells defines the query extent.
    bbox=[float(points.lon.min())-.25,float(points.lat.min())-.25,float(points.lon.max())+.25,float(points.lat.max())+.25]
    response=requests.post(BASE+'/search',json={'collections':[collection],'bbox':bbox,'limit':500},timeout=90); response.raise_for_status()
    tiles={}
    for item in response.json()['features']:
        match=re.search(pattern,item['id'],re.I)
        if match: tiles[(int(match.group(1)),int(match.group(2)))]=item
    opened={}; env=dict(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.tif',GDAL_HTTP_MULTIRANGE='YES',GDAL_HTTP_TIMEOUT='45',GDAL_HTTP_MAX_RETRY='3',GDAL_HTTP_RETRY_DELAY='1',GDAL_CACHEMAX=128)
    def tile_key(lon,lat):
        return ((math.ceil(lat)-1) if label=='copernicus' else math.floor(lat),math.floor(lon))
    def get_ds(key):
        if key not in opened:
            if key not in tiles: raise RuntimeError(f'{label}: STAC missing tile {key}')
            item=tiles[key]; href=pc.sign_url(item['assets'][asset_key]['href'])
            ds=rasterio.open('/vsicurl/'+href)
            if ds.crs.to_epsg()!=4326: raise RuntimeError(f'Unexpected CRS {ds.crs}')
            opened[key]=(ds,item)
        return opened[key]
    try:
      with rasterio.Env(**env):
       for i,p in enumerate(points.itertuples(index=False),1):
        # Fixed 0.5-degree POWER sampling cell; retain only pixels inside Syria's ADM0 polygon.
        left,right=float(p.lon)-.25,float(p.lon)+.25; bottom,top=float(p.lat)-.25,float(p.lat)+.25
        x0,y0,x1,y1=transform_bounds('EPSG:4326','EPSG:6933',left,bottom,right,top,densify_pts=21)
        width=max(1,int(math.ceil((x1-x0)/RES))); height=max(1,int(math.ceil((y1-y0)/RES)))
        dst_transform=from_origin(x0,y1,RES,RES); dest=np.full((height,width),np.nan,dtype='float32')
        # Identify source 1-degree tiles overlapping the geographic cell, including edge tiles.
        for lat_key in range(math.floor(bottom)-1,math.ceil(top)+1):
         for lon_key in range(math.floor(left)-1,math.ceil(right)+1):
          key=(lat_key,lon_key)
          if key not in tiles: continue
          ds,item=get_ds(key)
          # Skip tiles whose exact geographic bounds do not intersect the cell.
          if ds.bounds.right<=left or ds.bounds.left>=right or ds.bounds.top<=bottom or ds.bounds.bottom>=top: continue
          il=max(left,ds.bounds.left); ir=min(right,ds.bounds.right)
          ib=max(bottom,ds.bounds.bottom); it=min(top,ds.bounds.top)
          if ir<=il or it<=ib: continue
          src_win=from_bounds(il,ib,ir,it,transform=ds.transform).round_offsets().round_lengths()
          src_win=src_win.intersection(Window(0,0,ds.width,ds.height))
          if src_win.width<1 or src_win.height<1: continue
          factor=max(1.0,RES/30.0)
          out_h=max(1,int(math.ceil(src_win.height/factor))); out_w=max(1,int(math.ceil(src_win.width/factor)))
          src_arr=ds.read(1,window=src_win,out_shape=(out_h,out_w),resampling=Resampling.bilinear)
          src_transform=ds.window_transform(src_win)*Affine.scale(src_win.width/out_w,src_win.height/out_h)
          tmp=np.full_like(dest,np.nan)
          reproject(source=src_arr,destination=tmp,src_transform=src_transform,src_crs=ds.crs,src_nodata=ds.nodata,dst_transform=dst_transform,dst_crs='EPSG:6933',dst_nodata=np.nan,resampling=Resampling.bilinear,init_dest_nodata=True,num_threads=2)
          fill=np.isfinite(tmp)&~np.isfinite(dest); dest[fill]=tmp[fill]
        inside=geometry_mask([syria_geom],out_shape=dest.shape,transform=dst_transform,invert=True,all_touched=False)
        valid=np.isfinite(dest)&inside
        if valid.sum()<100: raise RuntimeError(f'{label} insufficient in-country terrain pixels at {p.lon},{p.lat}: {valid.sum()}')
        # Derivatives computed before country masking so boundaries do not contaminate terrain gradients.
        if not np.isfinite(dest).all():
          # Fill occasional outside-tile edge pixels only for derivative computation; exclude them from summaries.
          from scipy.ndimage import distance_transform_edt
          bad=~np.isfinite(dest); inds=distance_transform_edt(bad,return_distances=False,return_indices=True); deriv_dem=dest[tuple(inds)]
        else: deriv_dem=dest
        # Shared, tested derivative implementation; Riley TRI includes all eight neighbours.
        slope,tri,rough=derive_terrain_metrics(deriv_dem,RES)
        z=dest[valid]; sl=slope[valid]; tr=tri[valid]; rg=rough[valid]
        rows.append({'lon':float(p.lon),'lat':float(p.lat),'dem_product':label,'cell_bounds_lon_min':left,'cell_bounds_lon_max':right,'cell_bounds_lat_min':bottom,'cell_bounds_lat_max':top,'target_resolution_m':RES,'n_valid_syria_pixels':int(valid.sum()),'cell_syria_area_km2':float(valid.sum()*RES*RES/1e6),'elevation_mean_m':float(np.mean(z)),'elevation_median_m':float(np.median(z)),'elevation_p10_m':float(np.percentile(z,10)),'elevation_p90_m':float(np.percentile(z,90)),'elevation_relief_p90_p10_m':float(np.percentile(z,90)-np.percentile(z,10)),'slope_mean_deg':float(np.mean(sl)),'slope_median_deg':float(np.median(sl)),'slope_p90_deg':float(np.percentile(sl,90)),'slope_fraction_gt5deg':float(np.mean(sl>5)),'slope_fraction_gt15deg':float(np.mean(sl>15)),'slope_fraction_gt30deg':float(np.mean(sl>30)),'tri_median_m':float(np.median(tr)),'tri_p90_m':float(np.percentile(tr,90)),'roughness_sd_median_m':float(np.median(rg)),'roughness_sd_p90_m':float(np.percentile(rg,90)),'coverage_fraction':float(valid.sum()/inside.sum()),'method':'DEM COG overview sampled and bilinear-resampled to EPSG:6933 250m; 0.5x0.5 degree cell; summaries clipped to Syria ADM0; slope gradient on 250m grid; Riley TRI and local SD 3x3','surface_type':'DSM' if label=='copernicus' else 'merged DEM'})
        if i%10==0: print(f'{label}: {i}/76 cells; opened {len(opened)} source tiles',flush=True)
    finally:
      for ds,_ in opened.values(): ds.close()
    frame=pd.DataFrame([r for r in rows if r['dem_product']==label])
    if len(frame)!=76: raise RuntimeError(f'{label}: only {len(frame)} cells')
    frame.to_csv(R/f'terrain_0p5deg_cell_syria_{label}.csv',index=False)
    print(f'{label} COMPLETE: {len(frame)} cells; median slope={frame.slope_median_deg.median():.3f}; median TRI={frame.tri_median_m.median():.3f}; median coverage={frame.coverage_fraction.median():.3f}',flush=True)
paired=pd.read_csv(R/'terrain_0p5deg_cell_syria_copernicus.csv').merge(pd.read_csv(R/'terrain_0p5deg_cell_syria_nasadem.csv'),on=['lon','lat'],suffixes=('_copdem','_nasadem'),validate='one_to_one')
paired.to_csv(R/'terrain_0p5deg_cell_syria_paired.csv',index=False)
print('PAIRED CELL TERRAIN',len(paired),flush=True)
