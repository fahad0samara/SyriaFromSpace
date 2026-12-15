from pathlib import Path
import rasterio,geopandas as gpd,numpy as np,hashlib,json,time
from rasterio.mask import mask
from shapely.geometry import mapping
ROOT=Path('.');out=ROOT/'outputs/work/imerg_recovery_20261215/chirps_monthly_inputs';out.mkdir(parents=True,exist_ok=True)
bound=gpd.read_file(ROOT/'data/external/hdx_cod_ab_syr/syr_admin0.geojson');geom=bound.to_crs('EPSG:4326').geometry.union_all()
months=['2002-10','2002-11','2002-12','2003-01','2003-02','2003-03','2003-04','2012-12','2018-10','2018-11','2018-12','2019-01','2019-02','2019-03','2019-04']
results=[]
for month in months:
 y,m=map(int,month.split('-'));url=f'https://data.chc.ucsb.edu/products/CHIRPS/v3.0/monthly/global/cogs/chirps-v3.0.{y}.{m:02d}.cog';dest=out/f'CHIRPS_{month}.tif';tmp=out/f'CHIRPS_{month}.tmp.tif'
 try:
  with rasterio.Env(GDAL_HTTP_USERAGENT='SyriaFromSpace/1.0',GDAL_HTTP_MAX_RETRY='3',GDAL_HTTP_RETRY_DELAY='2',GDAL_HTTP_TIMEOUT='60'):
   with rasterio.open(url) as src:
    a,tr=mask(src,[mapping(geom)],crop=True,filled=False,all_touched=False)
    arr=a[0].data.astype('float32');valid=(~np.ma.getmaskarray(a[0])&np.isfinite(arr)&(arr>=0));arr=np.where(valid,arr,-9999).astype('float32')
    profile=src.profile.copy();profile.update(driver='GTiff',height=arr.shape[0],width=arr.shape[1],count=1,dtype='float32',crs=src.crs,transform=tr,nodata=-9999,compress='deflate',tiled=True,predictor=3)
   with rasterio.open(tmp,'w',**profile) as dst:
    dst.write(arr,1);dst.update_tags(product='CHIRPS v3.0 monthly global COG',month=month,units='mm/month',source_url=url,boundary='HDX COD-AB Syria ADM0',clip_rule='all_touched=False')
  tmp.replace(dest)
  with rasterio.open(dest) as ds:
   v=ds.read(1);ok=(v!=-9999)&np.isfinite(v);result={'month':month,'status':'created','path':dest.as_posix(),'shape':[ds.height,ds.width],'crs':str(ds.crs),'valid_pixels':int(ok.sum()),'min_mm':float(v[ok].min()),'max_mm':float(v[ok].max()),'sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'source_url':url}
 except Exception as e:
  result={'month':month,'status':'error','error':repr(e),'source_url':url}
 results.append(result);print(json.dumps(result,ensure_ascii=False),flush=True)
report={'source':'CHIRPS v3.0 monthly global COG','boundary':'data/external/hdx_cod_ab_syr/syr_admin0.geojson','months':months,'results':results}
(out/'build_report.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
print('SUMMARY',sum(x['status']=='created' for x in results),'/',len(months),flush=True)
