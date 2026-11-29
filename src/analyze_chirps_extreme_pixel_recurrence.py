from pathlib import Path
import numpy as np, rasterio, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt, geopandas as gpd
root=Path(".")
files=sorted((root/"data/processed/chirps_codab_monthly").glob("*.tif"))
from rasterio.transform import xy
arr=[]; tr=None; bounds=None
for f in files:
 with rasterio.open(f) as ds:
  a=ds.read(1); a=np.where((a==ds.nodata)|(~np.isfinite(a)),np.nan,a); arr.append(a); tr=ds.transform; bounds=ds.bounds
stack=np.stack(arr); valid=np.isfinite(stack); mx=np.nanmax(stack,axis=0); occurrence=((stack>=500)&valid).sum(0); occ700=((stack>=700)&valid).sum(0)
rows=[]
for rr,cc in zip(*np.where(mx>=500)):
 x,y=xy(tr,rr,cc); rows.append({'lon':x,'lat':y,'max_monthly_mm':float(mx[rr,cc]),'months_ge500':int(occurrence[rr,cc]),'months_ge700':int(occ700[rr,cc])})
pd.DataFrame(rows).to_csv(root/'outputs/reports/chirps_extreme_pixel_spatial_records.csv',index=False)
# Map grids with actual geographic extent
extent=[bounds.left,bounds.right,bounds.bottom,bounds.top]
fig,ax=plt.subplots(figsize=(9,7)); im=ax.imshow(np.where(occurrence>0,occurrence,np.nan),extent=extent,origin='upper',cmap='magma',vmin=1,vmax=max(10,int(occurrence.max())),interpolation='nearest');
try:
 g=gpd.read_file(root/'data/external/hdx_cod_ab_syr/syr_admin0.geojson'); g.boundary.plot(ax=ax,color='black',linewidth=0.8)
except Exception as e: print('boundary plotting skipped',e)
ax.set_xlim(35.5,37.0); ax.set_ylim(32.3,36.4); ax.set_xlabel('Longitude'); ax.set_ylabel('Latitude'); ax.set_title('CHIRPS v3: recurrence of monthly pixels =500 mm\nOct 2001–Apr 2025 (168 months)'); cb=fig.colorbar(im,ax=ax); cb.set_label('Number of months =500 mm'); fig.tight_layout(); fig.savefig(root/'outputs/figures/chirps_extreme_pixel_recurrence_500mm.png',dpi=300); plt.close(fig)
# highest recurring pixels list
idx=np.argsort(np.where(np.isfinite(mx),mx,-1).ravel())[-30:][::-1]; top=[]
for i in idx:
 rr,cc=np.unravel_index(i,mx.shape); x,y=xy(tr,rr,cc); top.append({'lon':x,'lat':y,'max_monthly_mm':float(mx[rr,cc]),'mean_monthly_mm':float(np.nanmean(stack[:,rr,cc])),'months_ge500':int(occurrence[rr,cc]),'months_ge700':int(occ700[rr,cc])})
pd.DataFrame(top).to_csv(root/'outputs/reports/chirps_extreme_pixel_recurrence_top30.csv',index=False)
print('saved map and pixel table',len(rows),'threshold pixels; max recurrence',int(occurrence.max()))



