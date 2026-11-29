from __future__ import annotations
import math,re
from pathlib import Path
import numpy as np,pandas as pd,requests,rasterio,planetary_computer as pc,geopandas as gpd
from rasterio.warp import reproject,transform_bounds
from rasterio.enums import Resampling
from rasterio.transform import from_origin
from rasterio.features import geometry_mask
from rasterio.windows import Window,from_bounds
from rasterio.transform import Affine
from terrain_derivatives import derive_terrain_metrics
from scipy.ndimage import distance_transform_edt
ROOT=Path(__file__).resolve().parents[1]; R=ROOT/'outputs'/'reports'
points=pd.read_csv(R/'chirps_nasa_power_merra2_point_month_comparison.csv')[['lon','lat']].drop_duplicates().sort_values(['lat','lon']).reset_index(drop=True)
if len(points)!=76: raise RuntimeError(f'Expected 76 locations; got {len(points)}')
admin=gpd.read_file(ROOT/'data/external/hdx_cod_ab_syr/syr_admin0.geojson').to_crs('EPSG:6933')
if len(admin)!=1: raise RuntimeError('Expected one ADM0 polygon')
syria_geom=admin.geometry.union_all(); BASE='https://planetarycomputer.microsoft.com/api/stac/v1'
products=[('cop-dem-glo-30','copernicus','data',r'_N(\d{2})_00_E(\d{3})_00_DEM$'),('nasadem','nasadem','elevation',r'_n(\d{2})e(\d{3})$')]
env=dict(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.tif',GDAL_HTTP_MULTIRANGE='YES',GDAL_HTTP_TIMEOUT='45',GDAL_HTTP_MAX_RETRY='3',GDAL_HTTP_RETRY_DELAY='1',GDAL_CACHEMAX=128)
def crop(arr,transform,left,bottom,right,top,res):
 x0,y0,x1,y1=transform_bounds('EPSG:4326','EPSG:6933',left,bottom,right,top,densify_pts=21)
 c0=max(0,int(math.floor((x0-transform.c)/res))); c1=min(arr.shape[1],int(math.ceil((x1-transform.c)/res)))
 r0=max(0,int(math.floor((transform.f-y1)/res))); r1=min(arr.shape[0],int(math.ceil((transform.f-y0)/res)))
 if r1<=r0 or c1<=c0: raise RuntimeError('Empty crop')
 win=Window(c0,r0,c1-c0,r1-r0); return arr[r0:r1,c0:c1],transform*Affine.translation(c0,r0)
def fill_dem(opened,tiles,lon,lat,halfwidth,res):
 left,right=lon-halfwidth,lon+halfwidth; bottom,top=lat-halfwidth,lat+halfwidth
 x0,y0,x1,y1=transform_bounds('EPSG:4326','EPSG:6933',left,bottom,right,top,densify_pts=21)
 width=max(1,int(math.ceil((x1-x0)/res))); height=max(1,int(math.ceil((y1-y0)/res)))
 trans=from_origin(x0,y1,res,res); dest=np.full((height,width),np.nan,dtype='float32')
 for lat_key in range(math.floor(bottom)-1,math.ceil(top)+1):
  for lon_key in range(math.floor(left)-1,math.ceil(right)+1):
   key=(lat_key,lon_key)
   if key not in tiles: continue
   if key not in opened:
    item=tiles[key]; ds=rasterio.open('/vsicurl/'+pc.sign_url(item['assets'][asset_key]['href']))
    if ds.crs.to_epsg()!=4326: raise RuntimeError(f'Unexpected CRS {ds.crs}')
    opened[key]=ds
   ds=opened[key]
   if ds.bounds.right<=left or ds.bounds.left>=right or ds.bounds.top<=bottom or ds.bounds.bottom>=top: continue
   # Read only the source COG window intersecting this cell, rather than
   # repeatedly reprojecting an entire one-degree source tile.
   il=max(left,ds.bounds.left); ir=min(right,ds.bounds.right)
   ib=max(bottom,ds.bounds.bottom); it=min(top,ds.bounds.top)
   if ir<=il or it<=ib: continue
   src_win=from_bounds(il,ib,ir,it,transform=ds.transform).round_offsets().round_lengths()
   src_win=src_win.intersection(Window(0,0,ds.width,ds.height))
   if src_win.width<1 or src_win.height<1: continue
   # Ask the COG reader for a resolution-appropriate overview-sized window.
   # This avoids transferring millions of 30m source pixels to populate a
   # much coarser 100m/250m target grid.
   factor=max(1.0,float(res)/30.0)
   out_h=max(1,int(math.ceil(src_win.height/factor)))
   out_w=max(1,int(math.ceil(src_win.width/factor)))
   src_arr=ds.read(1,window=src_win,out_shape=(out_h,out_w),resampling=Resampling.bilinear)
   src_transform=ds.window_transform(src_win)*Affine.scale(src_win.width/out_w,src_win.height/out_h)
   tmp=np.full_like(dest,np.nan)
   reproject(source=src_arr,destination=tmp,src_transform=src_transform,src_crs=ds.crs,src_nodata=ds.nodata,dst_transform=trans,dst_crs='EPSG:6933',dst_nodata=np.nan,resampling=Resampling.bilinear,init_dest_nodata=True,num_threads=2)
   fill=np.isfinite(tmp)&~np.isfinite(dest); dest[fill]=tmp[fill]
 return dest,trans

def terrain_arrays(dem,res):
 return derive_terrain_metrics(dem,res)

def summarize(product,scenario,lon,lat,width_deg,res,dem,trans,slope,tri,rough):
 left,right=lon-width_deg/2,lon+width_deg/2; bottom,top=lat-width_deg/2,lat+width_deg/2
 arrays=[]
 for a in (dem,slope,tri,rough): arrays.append(crop(a,trans,left,bottom,right,top,res))
 z,zt=arrays[0]; sl,_=arrays[1]; tr,_=arrays[2]; rg,_=arrays[3]
 inside=geometry_mask([syria_geom],out_shape=z.shape,transform=zt,invert=True,all_touched=False)
 valid=np.isfinite(z)&inside; n=int(valid.sum())
 if n<100: raise RuntimeError(f'{product} {scenario} insufficient Syria pixels at {lon},{lat}: {n}')
 if n/inside.sum()<.98: raise RuntimeError(f'{product} {scenario} incomplete data coverage at {lon},{lat}: {n/inside.sum():.4f}')
 zz=z[valid]; ss=sl[valid]; tt=tr[valid]; rr=rg[valid]
 return {'lon':lon,'lat':lat,'dem_product':product,'scenario':scenario,'window_width_deg':width_deg,'target_resolution_m':res,'n_valid_syria_pixels':n,'cell_syria_area_km2':n*res*res/1e6,'coverage_fraction':float(n/inside.sum()),'elevation_median_m':float(np.median(zz)),'elevation_relief_p90_p10_m':float(np.percentile(zz,90)-np.percentile(zz,10)),'slope_mean_deg':float(np.mean(ss)),'slope_median_deg':float(np.median(ss)),'slope_p90_deg':float(np.percentile(ss,90)),'slope_fraction_gt5deg':float(np.mean(ss>5)),'slope_fraction_gt15deg':float(np.mean(ss>15)),'tri_median_m':float(np.median(tt)),'tri_p90_m':float(np.percentile(tt,90)),'roughness_sd_median_m':float(np.median(rr)),'roughness_sd_p90_m':float(np.percentile(rr,90)),'tri_kernel':'3x3 cells; physical support varies with target resolution','surface_type':'DSM' if product=='copernicus' else 'merged DEM','method':f'Bilinear DEM resampling to EPSG:6933 {res:g}m; centred {width_deg:g} degree square; clipped to Syria ADM0; derivatives computed on full base window before crop; TRI/local SD 3x3'}
all_frames=[]
with rasterio.Env(**env):
 for collection,label,asset_key,pattern in products:
  # Maximum extent needed is 0.75 degrees; the same signed source tiles are reused across scenarios.
  bbox=[float(points.lon.min())-.375,float(points.lat.min())-.375,float(points.lon.max())+.375,float(points.lat.max())+.375]
  response=requests.post(BASE+'/search',json={'collections':[collection],'bbox':bbox,'limit':500},timeout=90); response.raise_for_status()
  tiles={}
  for item in response.json()['features']:
   m=re.search(pattern,item['id'],re.I)
   if m: tiles[(int(m.group(1)),int(m.group(2)))]=item
  opened={}; out={k:[] for k in ['w025_r250','w050_r100','w050_r250','w050_r500','w075_r250']}
  try:
   for i,p in enumerate(points.itertuples(index=False),1):
    lon,lat=float(p.lon),float(p.lat)
    # One 0.75-degree 250m extraction supplies all three footprint widths.
    dem250,t250=fill_dem(opened,tiles,lon,lat,.375,250.0)
    sl250,tr250,rg250=terrain_arrays(dem250,250.0)
    for scenario,w in [('w025_r250',.25),('w050_r250',.50),('w075_r250',.75)]:
     out[scenario].append(summarize(label,scenario,lon,lat,w,250.0,dem250,t250,sl250,tr250,rg250))
    # Resolution sensitivity at 0.5 degrees: independently resample original COGs to 100m,
    # and derive 500m from the 250m common base surface.
    dem100,t100=fill_dem(opened,tiles,lon,lat,.25,100.0); sl100,tr100,rg100=terrain_arrays(dem100,100.0)
    out['w050_r100'].append(summarize(label,'w050_r100',lon,lat,.50,100.0,dem100,t100,sl100,tr100,rg100))
    left,right=lon-.375,lon+.375; bottom,top=lat-.375,lat+.375
    x0,y0,x1,y1=transform_bounds('EPSG:4326','EPSG:6933',left,bottom,right,top,densify_pts=21)
    width=max(1,int(math.ceil((x1-x0)/500))); height=max(1,int(math.ceil((y1-y0)/500)))
    dem500=np.full((height,width),np.nan,dtype='float32'); t500=from_origin(x0,y1,500,500)
    reproject(source=dem250,destination=dem500,src_transform=t250,src_crs='EPSG:6933',src_nodata=np.nan,dst_transform=t500,dst_crs='EPSG:6933',dst_nodata=np.nan,resampling=Resampling.bilinear,init_dest_nodata=True)
    sl500,tr500,rg500=terrain_arrays(dem500,500.0)
    out['w050_r500'].append(summarize(label,'w050_r500',lon,lat,.50,500.0,dem500,t500,sl500,tr500,rg500))
    if i%5==0: print(f'{label}: {i}/76 sites; opened {len(opened)} source tiles',flush=True)
   for scenario,rows in out.items():
    frame=pd.DataFrame(rows)
    if len(frame)!=76: raise RuntimeError(f'{label} {scenario}: expected 76 rows, got {len(frame)}')
    frame.to_csv(R/f'terrain_scale_{scenario}_{label}.csv',index=False); all_frames.append(frame)
    print(f'COMPLETE {label} {scenario}: 76 sites; median slope={frame.slope_median_deg.median():.4f}; median coverage={frame.coverage_fraction.median():.5f}',flush=True)
  finally:
   for ds in opened.values(): ds.close()
combined=pd.concat(all_frames,ignore_index=True)
combined.to_csv(R/'terrain_scale_sensitivity_all_sites.csv',index=False)
print('ALL SCENARIOS COMPLETE',len(combined),'rows',flush=True)
