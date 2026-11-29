from __future__ import annotations
import math,re
from pathlib import Path
import numpy as np,pandas as pd,requests,rasterio,planetary_computer as pc
from rasterio.windows import Window
ROOT=Path(__file__).resolve().parents[1]; R=ROOT/'outputs'/'reports'
points=pd.read_csv(R/'chirps_nasa_power_merra2_point_month_comparison.csv')[['lon','lat']].drop_duplicates().sort_values(['lat','lon']).reset_index(drop=True)
if len(points)!=76: raise RuntimeError(f'Expected 76 points, got {len(points)}')
BASE='https://planetarycomputer.microsoft.com/api/stac/v1'
products=[('cop-dem-glo-30','copernicus','data',r'_N(\d{2})_00_E(\d{3})_00_DEM$'),('nasadem','nasadem','elevation',r'_n(\d{2})e(\d{3})$')]
results={}
for collection,label,asset_key,pattern in products:
    bbox=[float(points.lon.min())-.02,float(points.lat.min())-.02,float(points.lon.max())+.02,float(points.lat.max())+.02]
    resp=requests.post(BASE+'/search',json={'collections':[collection],'bbox':bbox,'limit':500},timeout=90); resp.raise_for_status()
    tiles={}
    for item in resp.json()['features']:
        m=re.search(pattern,item['id'],re.I)
        if m: tiles[(int(m.group(1)),int(m.group(2)))]=item
    opened={}; rows=[]
    env=dict(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.tif',GDAL_HTTP_MULTIRANGE='YES',GDAL_HTTP_TIMEOUT='40',GDAL_HTTP_MAX_RETRY='3',GDAL_HTTP_RETRY_DELAY='1')
    def get_ds(key,point):
        if key not in opened:
            if key not in tiles: raise RuntimeError(f'{label}: missing tile {key} near {point.lon},{point.lat}')
            item=tiles[key]; href=pc.sign_url(item['assets'][asset_key]['href'])
            ds=rasterio.open('/vsicurl/'+href)
            if ds.crs.to_epsg()!=4326: raise RuntimeError(f'Unexpected CRS: {ds.crs}')
            if label=='copernicus' and (ds.width!=3600 or ds.height!=3600): raise RuntimeError(f'Unexpected CopDEM grid {ds.width}x{ds.height}')
            if label=='nasadem' and (ds.width!=3601 or ds.height!=3601): raise RuntimeError(f'Unexpected NASADEM grid {ds.width}x{ds.height}')
            opened[key]=(ds,item)
        return opened[key]
    try:
      with rasterio.Env(**env):
        for i,p in enumerate(points.itertuples(),1):
          center_key=((math.ceil(float(p.lat))-1) if label=='copernicus' else math.floor(float(p.lat)),math.floor(float(p.lon)))
          ds,item=get_ds(center_key,p); row,col=ds.index(float(p.lon),float(p.lat))
          if row<0 or col<0 or row>=ds.height or col>=ds.width: raise RuntimeError(f'Center pixel outside {item["id"]}: {row},{col}')
          cx,cy=ds.xy(row,col); px=abs(ds.transform.a); py=abs(ds.transform.e)
          if row>=1 and col>=1 and row+1<ds.height and col+1<ds.width:
            arr=ds.read(1,window=Window(col-1,row-1,3,3),masked=True).astype('float64')
            if np.ma.getmaskarray(arr).any(): raise RuntimeError(f'Nodata 3x3 {label} {p.lon},{p.lat}')
            z=np.asarray(arr.filled(np.nan))
          else:
            z=np.empty((3,3),dtype='float64')
            for rr in range(3):
              for cc in range(3):
                xx=cx+(cc-1)*px; yy=cy+(1-rr)*py; key=(math.ceil(yy)-1,math.floor(xx))
                nds,_=get_ds(key,p); nr,nc=nds.index(xx,yy)
                if nr<0 or nc<0 or nr>=nds.height or nc>=nds.width: raise RuntimeError(f'Edge neighbour outside {key}: {xx},{yy}')
                val=nds.read(1,window=Window(nc,nr,1,1),masked=True)[0,0]
                if np.ma.is_masked(val): raise RuntimeError(f'Nodata edge pixel {label} {p.lon},{p.lat}')
                z[rr,cc]=float(val)
          if not np.isfinite(z).all(): raise RuntimeError(f'Nonfinite 3x3 {label} {p.lon},{p.lat}')
          dx=px*111120*math.cos(math.radians(float(p.lat))); dy=py*111120
          dzdx=((z[0,2]+2*z[1,2]+z[2,2])-(z[0,0]+2*z[1,0]+z[2,0]))/(8*dx)
          dzdy=((z[2,0]+2*z[2,1]+z[2,2])-(z[0,0]+2*z[0,1]+z[0,2]))/(8*dy)
          center=z[1,1]; neigh=np.delete(z.flatten(),4)
          rows.append({'lon':float(p.lon),'lat':float(p.lat),'slope_horn_3x3_deg':math.degrees(math.atan(math.hypot(dzdx,dzdy))),'tri_riley_3x3_m':float(np.sqrt(np.sum((neigh-center)**2))),'local_roughness_sd_3x3_m':float(np.std(z)),'tpi_3x3_m':float(center-neigh.mean()),'center_elevation_m':float(center),'center_tile_id':item['id'],'native_pixel_size_arcsec':1,'neighbourhood':'3x3 native pixel centres; edge windows read across adjacent tiles; Horn slope; Riley TRI; population SD; center-minus-8-neighbour mean TPI','dx_m_at_point':dx,'dy_m':dy,'product':label,'surface_type':'DSM' if label=='copernicus' else 'merged DEM'})
          if i%20==0: print(f'{label}: {i}/76 points complete',flush=True)
    finally:
      for ds,_ in opened.values(): ds.close()
    df=pd.DataFrame(rows).sort_values(['lat','lon']).reset_index(drop=True)
    if len(df)!=76 or df[['lon','lat']].drop_duplicates().shape[0]!=76: raise RuntimeError(f'{label} panel incomplete')
    df.to_csv(R/f'three_product_sample_{label}_terrain_metrics.csv',index=False); results[label]=df
    print(f'{label} DONE: 76 sites; {len(opened)} tiles; slope median={df.slope_horn_3x3_deg.median():.3f}; TRI median={df.tri_riley_3x3_m.median():.3f}',flush=True)
pair=results['copernicus'].merge(results['nasadem'],on=['lon','lat'],suffixes=('_copdem','_nasadem'),validate='one_to_one')
pair.to_csv(R/'copdem_nasadem_terrain_metrics_paired.csv',index=False)
print('PAIRED 76/76; median absolute slope difference',float(np.median(np.abs(pair.slope_horn_3x3_deg_copdem-pair.slope_horn_3x3_deg_nasadem))),flush=True)
