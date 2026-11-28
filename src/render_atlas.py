"""Render six-panel spatial atlas and animated seasonal NDVI sequence."""
import pathlib,json
import numpy as np,pandas as pd,rasterio
from rasterio.warp import transform_geom
from shapely.geometry import shape
import matplotlib.pyplot as plt
from PIL import Image
ROOT=pathlib.Path(__file__).resolve().parents[1]
FIG=ROOT/'outputs/figures'; FIG.mkdir(parents=True,exist_ok=True)
BOUNDARY=json.loads((ROOT/'data/external/syria_boundary.geojson').read_text(encoding='utf-8'))['features'][0]['geometry']
def load(path):
 with rasterio.open(path) as ds:
  a=ds.read(1).astype('float32'); tr=ds.transform; crs=ds.crs; nd=ds.nodata
  if nd is not None: a[a==nd]=np.nan
  return a,tr,crs
def extent(a,tr): return (tr.c,tr.c+tr.a*a.shape[1],tr.f+tr.e*a.shape[0],tr.f)
def outline(ax,crs):
 g=shape(transform_geom('EPSG:4326',crs,BOUNDARY,precision=2))
 polys=list(g.geoms) if g.geom_type=='MultiPolygon' else [g]
 for poly in polys:
  x,y=poly.exterior.xy; ax.plot(x,y,color='black',linewidth=.5)
metrics=pd.read_csv(ROOT/'outputs/reports/national_winter_metrics.csv')
last='2024-2025'; nat=ROOT/'data/processed/modis_national'
fig,axs=plt.subplots(2,3,figsize=(19,12))
a,tr,crs=load(nat/f'NDVI_{last}.tif'); im=axs[0,0].imshow(a,extent=extent(a,tr),origin='upper',cmap='YlGn',vmin=0,vmax=.8); outline(axs[0,0],crs); axs[0,0].set_title('Winter vegetation Â· NDVI'); axs[0,0].set_axis_off(); fig.colorbar(im,ax=axs[0,0],shrink=.72,label='NDVI')
a,tr,crs=load(nat/f'NDVI_anomaly_{last}.tif'); im=axs[0,1].imshow(a,extent=extent(a,tr),origin='upper',cmap='RdYlGn',vmin=-.2,vmax=.2); outline(axs[0,1],crs); axs[0,1].set_title('2024â€“25 anomaly vs long-term median'); axs[0,1].set_axis_off(); fig.colorbar(im,ax=axs[0,1],shrink=.72,label='NDVI difference')
a,tr,crs=load(nat/'NDVI_trend_per_decade.tif'); im=axs[0,2].imshow(a,extent=extent(a,tr),origin='upper',cmap='RdYlGn',vmin=-.1,vmax=.1); outline(axs[0,2],crs); axs[0,2].set_title('Linear NDVI trend Â· per decade'); axs[0,2].set_axis_off(); fig.colorbar(im,ax=axs[0,2],shrink=.72,label='NDVI / decade')
a,tr,crs=load(ROOT/'data/processed/chirps_winter'/f'CHIRPSv3_PPT_OctApr_{last}.tif'); im=axs[1,0].imshow(a,extent=extent(a,tr),origin='upper',cmap='Blues'); outline(axs[1,0],crs); axs[1,0].set_title('CHIRPS v3 Â· Octâ€“Apr rainfall total'); axs[1,0].set_axis_off(); fig.colorbar(im,ax=axs[1,0],shrink=.72,label='mm / season')
a,tr,crs=load(nat/f'VALID_COUNT_{last}.tif'); im=axs[1,1].imshow(a,extent=extent(a,tr),origin='upper',cmap='viridis',vmin=0,vmax=13); outline(axs[1,1],crs); axs[1,1].set_title('Valid MODIS observations'); axs[1,1].set_axis_off(); fig.colorbar(im,ax=axs[1,1],shrink=.72,label='valid 16-day observations')
axs[1,2].plot(metrics.season,metrics.ndvi_mean,marker='o',linewidth=2,color='#286344'); axs[1,2].set_title('National winter vegetation trajectory'); axs[1,2].set_ylabel('Mean NDVI'); axs[1,2].tick_params(axis='x',rotation=60,labelsize=7); axs[1,2].grid(alpha=.25)
fig.suptitle('SYRIA GREEN WATCH Â· Winter 2001â€“2025',fontsize=19,fontweight='bold'); fig.tight_layout(rect=[0,0,1,.96])
fig.savefig(FIG/'syria_green_watch_atlas.png',dpi=220,bbox_inches='tight'); plt.close(fig)
frames=[]
for _,row in metrics.iterrows():
 season=row['season']; p=nat/f'NDVI_{season}.tif'
 if not p.exists(): continue
 a,tr,crs=load(p); f,ax=plt.subplots(figsize=(8,8))
 im=ax.imshow(a,extent=extent(a,tr),origin='upper',cmap='YlGn',vmin=0,vmax=.8); outline(ax,crs)
 ax.set_title(f'SYRIA Â· WINTER {season}',fontsize=17,fontweight='bold',pad=14); ax.set_axis_off()
 f.colorbar(im,ax=ax,shrink=.72,label='NDVI'); f.tight_layout()
 temp=FIG/f'_frame_{season}.png'; f.savefig(temp,dpi=120,bbox_inches='tight'); plt.close(f)
 frames.append(Image.open(temp).convert('RGB')); temp.unlink(missing_ok=True)
if frames: frames[0].save(FIG/'syria_green_pulse_2001_2025.gif',save_all=True,append_images=frames[1:],duration=900,loop=0,optimize=True)
print('ATLAS_DONE',len(frames),'frames',flush=True)

