from pathlib import Path
import numpy as np,pandas as pd,geopandas as gpd,rasterio,json
from pyproj import Transformer
from shapely.geometry import box
from matplotlib.colors import TwoSlopeNorm
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from PIL import Image

base=Path('.'); grid=pd.read_csv('data/external/chirps_v3_daily_rnl_syria/grid_cells.csv'); dates=pd.read_csv('data/external/chirps_v3_daily_rnl_syria/daily_dates.csv',parse_dates=['date']); rainarr=np.load('data/external/chirps_v3_daily_rnl_syria/daily_precipitation_mm.npy',mmap_mode='r')
admin=gpd.read_file('data/external/hdx_cod_ab_syr/syr_admin1.geojson').to_crs(4326); admin_union=admin.geometry.union_all()
# all CHIRPS grid cells fall within national admin boundary in this dataset
seasons=[]
for label,sub in dates.groupby(dates.date.map(lambda x:f'{x.year}-{x.year+1}' if x.month>=10 else f'{x.year-1}-{x.year}')):
 if len(sub)>=200: seasons.append((label,sub.array_row.to_numpy(int)))
seasons.sort(key=lambda z:int(z[0][:4])); names=[s for s,_ in seasons]
# Seasonal rainfall totals, one value per national grid cell
rain=np.full((len(seasons),len(grid)),np.nan,dtype='float32')
for i,(season,ix) in enumerate(seasons):
 v=np.asarray(rainarr[np.ix_(ix,np.arange(len(grid)))],dtype='float32'); v[v<0]=np.nan; rain[i]=np.nansum(v,axis=0); rain[i,np.all(~np.isfinite(v),axis=0)]=np.nan
 print('RAIN',season,'valid',np.isfinite(rain[i]).sum(),'median',round(float(np.nanmedian(rain[i])),1))
# Sample MODIS winter NDVI at each CHIRPS grid-cell centre
ndvi=np.full_like(rain,np.nan)
for i,season in enumerate(names):
 files=sorted(Path('data/processed/modis_codab_winter').glob(f'NDVI_{season}_*.tif'))
 for fp in files:
  with rasterio.open(fp) as ds:
   tr=Transformer.from_crs('EPSG:4326',ds.crs,always_xy=True); xx,yy=tr.transform(grid.longitude.values,grid.latitude.values)
   vv=np.array([a[0] for a in ds.sample(zip(xx,yy))],dtype='float32')
   ok=np.isfinite(vv)&(vv!=ds.nodata)&(vv>=-.1)&(vv<=1)
   # tile footprints are adjacent; fill only currently missing values
   fill=ok&~np.isfinite(ndvi[i]); ndvi[i,fill]=vv[fill]
 print('NDVI',season,'valid',np.isfinite(ndvi[i]).sum(),'median',round(float(np.nanmedian(ndvi[i])),3))
# Per-cell 23-season baselines, excluding 2024-25
rbase=np.nanmedian(rain[:-1],axis=0); nbase=np.nanmedian(ndvi[:-1],axis=0)
rpct=(rain/rbase[None,:]-1)*100; ndelta=ndvi-nbase[None,:]
# Store compact table with all grid-cell time series
rows=[]
for i,s in enumerate(names):
 for j,g in grid.iterrows():
  rows.append((s,int(g.cell_id),float(g.longitude),float(g.latitude),float(rain[i,j]) if np.isfinite(rain[i,j]) else np.nan,float(ndvi[i,j]) if np.isfinite(ndvi[i,j]) else np.nan,float(rpct[i,j]) if np.isfinite(rpct[i,j]) else np.nan,float(ndelta[i,j]) if np.isfinite(ndelta[i,j]) else np.nan))
out=Path('outputs/reports'); out.mkdir(exist_ok=True,parents=True)
pd.DataFrame(rows,columns=['season','cell_id','longitude','latitude','rain_mm','ndvi_winter','rain_pct_vs_23season_median','ndvi_delta_vs_23season_median']).to_csv(out/'syria_national_grid_24season_timeseries.csv',index=False)
# Grid square polygons, clipped only by plotting against official national outline; centres all lie inside Syria
polys=[box(x-.025,y-.025,x+.025,y+.025) for x,y in zip(grid.longitude,grid.latitude)]
frameg=gpd.GeoDataFrame(grid.copy(),geometry=polys,crs=4326).to_crs(3857); adm3857=admin.to_crs(3857)
# fixed symmetric colour scales for seasonal comparisons
rn=TwoSlopeNorm(vmin=-80,vcenter=0,vmax=200); nn=TwoSlopeNorm(vmin=-.35,vcenter=0,vmax=.35)
anim=Path('outputs/animations'); anim.mkdir(exist_ok=True,parents=True); framefiles=[]
for i,s in enumerate(names):
 fig,axs=plt.subplots(1,2,figsize=(12,7),dpi=105); fig.patch.set_facecolor('#f6f7f3')
 for ax,vals,norm,title,unit in [(axs[0],rpct[i],'rain','RAINFALL','%'),(axs[1],ndelta[i], 'ndvi','VEGETATION','NDVI')]:
  ax.set_facecolor('#f6f7f3'); adm3857.boundary.plot(ax=ax,color='#89958b',linewidth=.45,zorder=3)
  cmap='RdYlBu'; normx=rn if title=='RAINFALL' else nn
  frameg.assign(_v=vals).plot(column='_v',ax=ax,cmap=cmap,norm=normx,linewidth=0,edgecolor='none',zorder=2,missing_kwds={'color':'#d9ddd8'})
  ax.set_title(title+'\n'+('Seasonal rainfall vs cell baseline' if title=='RAINFALL' else 'Winter NDVI vs cell baseline'),fontsize=12,fontweight='bold',loc='left',color='#24352b',pad=10); ax.set_axis_off()
  sm=plt.cm.ScalarMappable(norm=normx,cmap=cmap); sm.set_array([]); cb=fig.colorbar(sm,ax=ax,fraction=.035,pad=.02,shrink=.72,orientation='horizontal',location='bottom'); cb.set_label(unit,fontsize=9); cb.ax.tick_params(labelsize=8,length=2)
 fig.suptitle(s.replace('-',' / '),fontsize=23,fontweight='bold',color='#182a20',y=.94)
 fig.text(.5,.885,'SYRIA NATIONAL GRID  |  7,428 CHIRPS cells  |  24 winter seasons',ha='center',fontsize=10,color='#53645a')
 fig.text(.5,.055,'Each grid cell compared with its own 23-season median (2001–02 to 2023–24)',ha='center',fontsize=8,color='#58665d')
 fig.text(.5,.028,'CHIRPS seasonal totals  •  MODIS winter NDVI  •  Relative indicators, not yield loss',ha='center',fontsize=8,color='#8b4a32')
 fig.subplots_adjust(left=.035,right=.97,top=.82,bottom=.15,wspace=.10)
 fp=anim/f'national_grid_{i:02d}.png'; fig.savefig(fp,bbox_inches='tight',facecolor=fig.get_facecolor()); plt.close(fig); framefiles.append(fp)
 print('MAP_FRAME',s)
imgs=[Image.open(x).convert('P',palette=Image.Palette.ADAPTIVE,colors=160) for x in framefiles]
gif=anim/'syria_national_grid_24seasons_rain_ndvi.gif'; imgs[0].save(gif,save_all=True,append_images=imgs[1:],duration=520,loop=0,optimize=True,disposal=2)
# Current season static map
fig,axs=plt.subplots(1,2,figsize=(12,7),dpi=130); fig.patch.set_facecolor('#f6f7f3')
for ax,vals,norm,title,unit in [(axs[0],rpct[-1],rn,'RAINFALL','%'),(axs[1],ndelta[-1],nn,'VEGETATION','NDVI')]:
 ax.set_facecolor('#f6f7f3'); adm3857.boundary.plot(ax=ax,color='#89958b',linewidth=.5,zorder=3); frameg.assign(_v=vals).plot(column='_v',ax=ax,cmap='RdYlBu',norm=norm,linewidth=0,zorder=2,missing_kwds={'color':'#d9ddd8'}); ax.set_title(title,fontsize=13,fontweight='bold'); ax.set_axis_off(); sm=plt.cm.ScalarMappable(norm=norm,cmap='RdYlBu'); sm.set_array([]); fig.colorbar(sm,ax=ax,fraction=.035,pad=.02,orientation='horizontal',location='bottom')
fig.suptitle('SYRIA | 2024–2025 vs 23-season cell medians',fontsize=18,fontweight='bold'); fig.text(.5,.035,'7,428 grid cells • CHIRPS seasonal rainfall • MODIS winter NDVI • not crop-yield loss',ha='center',fontsize=8); fig.subplots_adjust(top=.88,bottom=.12,wspace=.12)
preview=Path('outputs/figures/syria_national_grid_2024_25_rain_ndvi.png'); preview.parent.mkdir(exist_ok=True,parents=True); fig.savefig(preview,bbox_inches='tight'); plt.close(fig)
print('DONE GIF',gif.stat().st_size,'CSV', (out/'syria_national_grid_24season_timeseries.csv').stat().st_size,'PREVIEW',preview.stat().st_size)
print('LAST SEASON VALID',int(np.isfinite(rpct[-1]).sum()),int(np.isfinite(ndelta[-1]).sum()),'median rain pct',round(float(np.nanmedian(rpct[-1])),1),'median NDVI delta',round(float(np.nanmedian(ndelta[-1])),4))
