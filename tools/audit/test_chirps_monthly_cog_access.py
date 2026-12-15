import urllib.request
u='https://data.chc.ucsb.edu/products/CHIRPS/v3.0/monthly/global/cogs/chirps-v3.0.2002.10.cog'
try:
 req=urllib.request.Request(u,method='HEAD',headers={'User-Agent':'SyriaFromSpace/1.0'})
 with urllib.request.urlopen(req,timeout=45) as r:print('HEAD',r.status,dict(r.headers))
except Exception as e:print('HEAD_ERROR',repr(e))
try:
 import rasterio
 with rasterio.Env(GDAL_HTTP_USERAGENT='SyriaFromSpace/1.0',GDAL_HTTP_MAX_RETRY='2',GDAL_HTTP_TIMEOUT='30'):
  with rasterio.open(u) as ds:print('RASTER',ds.width,ds.height,ds.count,ds.crs,ds.transform,ds.bounds,ds.dtypes,ds.nodata,ds.tags())
except Exception as e:print('RASTER_ERROR',repr(e))
