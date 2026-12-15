from pathlib import Path
import json, numpy as np, pandas as pd, geopandas as gpd, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import TwoSlopeNorm
from PIL import Image

ROOT=Path('.')
geo=json.loads(Path('web/assets/cropland_hotspots_2024_25.geojson').read_text(encoding='utf-8'))
features=geo['features']; seasons=[x['season'] for x in features[0]['properties']['temporal_series']]
# Build compact frame table; values are relative to each hotspot's own 23-season median.
records=[]
for f in features:
 p=f['properties']; base_r=float(p['temporal_rain_baseline_median_mm']); base_n=float(p['temporal_ndvi_baseline_median'])
 for s in p['temporal_series']:
  records.append({'cluster_id':p['cluster_id'],'season':s['season'],'rain_pct':(float(s['rain_mm'])/base_r-1)*100 if base_r else np.nan,'ndvi_delta':float(s['ndvi'])-base_n})
df=pd.DataFrame(records)
# Project for a clean national map
hot=gpd.GeoDataFrame.from_features(features,crs='EPSG:4326').to_crs('EPSG:3857')
admin=gpd.read_file('data/external/hdx_cod_ab_syr/syr_admin1.geojson').to_crs('EPSG:3857')
# Avoid using a variable scale: identical legends across all 24 frames.
rnorm=TwoSlopeNorm(vmin=-80,vcenter=0,vmax=200); nnorm=TwoSlopeNorm(vmin=-0.35,vcenter=0,vmax=0.35)
out=Path('outputs/animations'); out.mkdir(parents=True,exist_ok=True)
frames=[]
for k,season in enumerate(seasons):
 sub=df[df.season==season].set_index('cluster_id')
 colors_r=hot.cluster_id.map(sub.rain_pct).to_numpy(dtype=float)
 colors_n=hot.cluster_id.map(sub.ndvi_delta).to_numpy(dtype=float)
 fig,axs=plt.subplots(1,2,figsize=(12,7),dpi=105)
 fig.patch.set_facecolor('#f6f7f3')
 titles=[('RAINFALL','Seasonal rainfall vs 23-season hotspot median','%'),('VEGETATION','Winter NDVI vs 23-season hotspot median','NDVI')]
 for ax,vals,norm,title in [(axs[0],colors_r,rnorm,titles[0]),(axs[1],colors_n,nnorm,titles[1])]:
  ax.set_facecolor('#f6f7f3')
  admin.boundary.plot(ax=ax,color='#aeb8b0',linewidth=.45,zorder=1)
  hot.assign(_v=vals).plot(column='_v',ax=ax,cmap='RdYlBu',norm=norm,linewidth=.15,edgecolor='#5d665f',zorder=2,missing_kwds={'color':'#d9ddd8'})
  ax.set_title(title[0]+'\n'+title[1],fontsize=12,fontweight='bold',loc='left',color='#24352b',pad=10)
  ax.set_axis_off()
  sm=plt.cm.ScalarMappable(norm=norm,cmap='RdYlBu'); sm.set_array([])
  cb=fig.colorbar(sm,ax=ax,fraction=.035,pad=.02,shrink=.72,orientation='horizontal',location='bottom')
  cb.set_label(title[2],fontsize=9); cb.ax.tick_params(labelsize=8,length=2)
 fig.suptitle(season.replace('-',' / '),fontsize=23,fontweight='bold',color='#182a20',y=.94)
 fig.text(.5,.885,'SYRIA  |  107 connected cropland hotspots  |  1,311 grid cells',ha='center',fontsize=10,color='#53645a')
 fig.text(.5,.055,'Each hotspot compared with its own 2001–02 to 2023–24 median  •  CHIRPS seasonal total / MODIS winter NDVI',ha='center',fontsize=8,color='#58665d')
 fig.text(.5,.028,'Relative indicators only — not crop-yield loss or confirmed field damage',ha='center',fontsize=8,color='#8b4a32')
 fig.subplots_adjust(left=.035,right=.97,top=.82,bottom=.15,wspace=.10)
 fp=out/f'frame_{k:02d}.png'; fig.savefig(fp,bbox_inches='tight',facecolor=fig.get_facecolor()); plt.close(fig)
 frames.append(fp)
 if k in [0,7,15,23]: print('FRAME',season,fp)
imgs=[Image.open(x).convert('P',palette=Image.Palette.ADAPTIVE,colors=160) for x in frames]
gif=out/'syria_cropland_hotspots_24_seasons_rain_ndvi.gif'
imgs[0].save(gif,save_all=True,append_images=imgs[1:],duration=520,loop=0,optimize=True,disposal=2)
# Also save final frame as a still preview
preview=Path('outputs/figures/syria_cropland_hotspots_temporal_2024_25.png'); preview.parent.mkdir(exist_ok=True,parents=True); Image.open(frames[-1]).convert('RGB').save(preview,optimize=True)
print('GIF',gif,'bytes',gif.stat().st_size,'frames',len(imgs))
print('PREVIEW',preview,'bytes',preview.stat().st_size)
print('RANGES rain',round(df.rain_pct.min(),1),round(df.rain_pct.max(),1),'ndvi',round(df.ndvi_delta.min(),3),round(df.ndvi_delta.max(),3))
