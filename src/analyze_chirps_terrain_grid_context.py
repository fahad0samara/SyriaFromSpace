from pathlib import Path
import numpy as np,pandas as pd,rasterio
from rasterio.merge import merge
from rasterio.transform import xy
from scipy.stats import spearmanr,mannwhitneyu
root=Path('.'); files=sorted((root/'data/processed/chirps_codab_monthly').glob('*.tif'))
stack=[]
with rasterio.open(files[0]) as ref: tr=ref.transform; crs=ref.crs; shape=(ref.height,ref.width); nodata=ref.nodata
for f in files:
 with rasterio.open(f) as ds:
  a=ds.read(1).astype('float32'); a[(a==ds.nodata)|(~np.isfinite(a))]=np.nan; stack.append(a)
st=np.stack(stack); valid=np.isfinite(st); maxv=np.nanmax(st,axis=0); count=((st>=500)&valid).sum(axis=0)
# Merge four downloaded Copernicus tiles and derive approximate slope
fs=list((root/'data/external/copernicus_dem_glo30_extremes').glob('*.tif')); src=[rasterio.open(f) for f in fs]; m,dt=merge(src); dem=m[0].astype('float32'); nd=src[0].nodata; dem[(dem==nd)|(~np.isfinite(dem))]=np.nan
# slope gradient in geographic grid; row-wise longitude distance correction
gy,gx=np.gradient(dem,30.0,30.0)
latrows=dt.f+dt.e*(np.arange(dem.shape[0])+0.5); cos=np.cos(np.deg2rad(latrows)); slope=np.degrees(np.arctan(np.sqrt(gy**2+(gx/np.maximum(cos[:,None],.01))**2)))
rows=[]
for r in range(shape[0]):
 for c in range(shape[1]):
  lon,lat=xy(tr,r,c,offset='center'); dc,dr=(~dt)*(lon,lat); rr=int(round(dr)); cc=int(round(dc))
  if 0<=rr<dem.shape[0] and 0<=cc<dem.shape[1] and np.isfinite(dem[rr,cc]) and np.isfinite(maxv[r,c]):
   rows.append({'lon':lon,'lat':lat,'max_monthly_mm':float(maxv[r,c]),'months_ge500':int(count[r,c]),'elevation_m':float(dem[rr,cc]),'slope_deg':float(slope[rr,cc]),'ever_ge500':bool(count[r,c]>0)})
df=pd.DataFrame(rows); df.to_csv(root/'outputs/reports/chirps_terrain_all_grid_cells.csv',index=False)
hi=df[df.ever_ge500]; lo=df[~df.ever_ge500]
print('matched grid cells',len(df),'high cells',len(hi),'non-high',len(lo)); print('high elevation mean/median',hi.elevation_m.mean(),hi.elevation_m.median(),'control',lo.elevation_m.mean(),lo.elevation_m.median()); print('high slope mean/median',hi.slope_deg.mean(),hi.slope_deg.median(),'control',lo.slope_deg.mean(),lo.slope_deg.median()); print('MW elev',mannwhitneyu(hi.elevation_m,lo.elevation_m,alternative='two-sided')); print('MW slope',mannwhitneyu(hi.slope_deg,lo.slope_deg,alternative='two-sided')); print('rho max vs elev',spearmanr(df.max_monthly_mm,df.elevation_m)); print('rho recurrence vs elev among high',spearmanr(hi.months_ge500,hi.elevation_m)); print('elev quantiles high',hi.elevation_m.quantile([.1,.25,.5,.75,.9]).to_dict()); print('elev quantiles control',lo.elevation_m.quantile([.1,.25,.5,.75,.9]).to_dict())
