from pathlib import Path
import numpy as np, rasterio, pandas as pd, geopandas as gpd, hashlib
from rasterio.merge import merge
from rasterio.transform import xy
from scipy.ndimage import sobel
root=Path('.')
demfiles=list((root/'data/external/copernicus_dem_glo30_extremes').glob('*.tif'))
sources=[rasterio.open(f) for f in demfiles]; mosaic, trans=merge(sources); dem=mosaic[0].astype(float); nodata=sources[0].nodata; dem=np.where((dem==nodata)|(~np.isfinite(dem)),np.nan,dem)
# local gradients (approximately meters; lat-dependent lon distance)
lat0=35.5; dy=30.0; dx=30.0*np.cos(np.deg2rad(lat0)); gy,gx=np.gradient(dem,dy,dx); slope=np.degrees(np.arctan(np.sqrt(gx*gx+gy*gy)))
# use records generated in earlier step
records=pd.read_csv(root/'outputs/reports/chirps_extreme_pixel_spatial_records.csv');
# map coords to dem grid sampling via inverse affine
rows=[]
for _,rec in records.iterrows():
 c,r=~trans*(rec.lon,rec.lat); c=int(round(c)); r=int(round(r));
 if 0<=r<dem.shape[0] and 0<=c<dem.shape[1] and np.isfinite(dem[r,c]): rows.append({**rec.to_dict(),'elevation_m':float(dem[r,c]),'slope_deg':float(slope[r,c]) if np.isfinite(slope[r,c]) else np.nan})
points=pd.DataFrame(rows); points.to_csv(root/'outputs/reports/chirps_extreme_pixel_dem_samples.csv',index=False)
# matched points summaries
print('matched',len(points),'of',len(records)); print(points[['max_monthly_mm','months_ge500','elevation_m','slope_deg']].describe().to_string())
print('summary by recurrence',points.groupby(pd.cut(points.months_ge500,[0,1,2,4,8,20],labels=['1','2-4','5-8','9-20','>20'])).agg(n=('lon','count'),mean_elev=('elevation_m','mean'),median_elev=('elevation_m','median'),mean_slope=('slope_deg','mean')).to_string())
# Top 30 elevations
pd.read_csv(root/'outputs/reports/chirps_extreme_pixel_recurrence_top30.csv').merge(points[['lon','lat','elevation_m','slope_deg']],on=['lon','lat'],how='left').to_csv(root/'outputs/reports/chirps_extreme_pixel_top30_dem.csv',index=False)
# tiles metadata & hashes
manifest=[]
for f in demfiles: manifest.append({'filename':f.name,'bytes':f.stat().st_size,'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'source':'Copernicus DEM GLO-30 public AWS tile','url':f'https://copernicus-dem-30m.s3.amazonaws.com/{f.stem}/{f.stem}.tif'})
pd.DataFrame(manifest).to_csv(root/'outputs/reports/copernicus_dem_extreme_pixel_tile_manifest.csv',index=False)
