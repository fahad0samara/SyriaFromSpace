import matplotlib
matplotlib.use('Agg')
import json
from pathlib import Path
import numpy as np,rasterio,matplotlib.pyplot as plt
from rasterio.warp import transform_geom
from shapely.geometry import shape
ROOT=Path(__file__).resolve().parents[1]
folder=ROOT/'data/processed/chirps_winter'; seasons=[f'{y}-{y+1}' for y in range(2001,2025)]
stack=[]; profile=None; transform=None
for season in seasons:
 p=folder/f'CHIRPSv3_PPT_OctApr_{season}.tif'
 with rasterio.open(p) as ds:
  a=ds.read(1).astype('float32'); profile=ds.profile.copy(); transform=ds.transform
  if ds.nodata is not None: a[a==ds.nodata]=np.nan
  stack.append(a)
arr=np.stack(stack); baseline=np.nanmedian(arr,axis=0); std=np.nanstd(arr,axis=0)
latest=arr[-1]; anomaly=latest-baseline; z=np.divide(anomaly,std,out=np.full_like(anomaly,np.nan),where=std>0)
for name,a in [('CHIRPSv3_baseline_median_2001_2025.tif',baseline),('CHIRPSv3_anomaly_2024_2025.tif',anomaly),('CHIRPSv3_zscore_2024_2025.tif',z)]:
 with rasterio.open(folder/name,'w',**profile) as ds: ds.write(np.where(np.isfinite(a),a,-9999).astype('float32'),1)
geom=json.loads((ROOT/'data/external/syria_boundary.geojson').read_text(encoding='utf-8'))['features'][0]['geometry']
g=shape(transform_geom('EPSG:4326','EPSG:4326',geom,precision=3))
fig,axs=plt.subplots(1,2,figsize=(13,7))
for ax,a,title,cmap,vmin,vmax,label in [(axs[0],latest,'2024â€“25 rainfall total','Blues',0,None,'mm / Octâ€“Apr'),(axs[1],anomaly,'2024â€“25 anomaly vs 2001â€“25 median','RdBu',-250,250,'mm difference')]:
 im=ax.imshow(a,extent=(transform.c,transform.c+transform.a*a.shape[1],transform.f+transform.e*a.shape[0],transform.f),origin='upper',cmap=cmap,vmin=vmin,vmax=vmax)
 x,y=g.exterior.xy; ax.plot(x,y,color='black',linewidth=.6); ax.set_title(title,fontweight='bold'); ax.set_axis_off(); fig.colorbar(im,ax=ax,shrink=.75,label=label)
fig.suptitle('SYRIA Â· CHIRPS V3 WINTER RAINFALL CONTEXT',fontsize=16,fontweight='bold'); fig.tight_layout()
fig.savefig(ROOT/'outputs/figures/syria_chirps_anomaly_2024_2025.png',dpi=220,bbox_inches='tight'); plt.close(fig)
print('CHIRPS_ANOMALY_DONE',float(np.nanmean(anomaly)),float(np.nanmean(z)),flush=True)

