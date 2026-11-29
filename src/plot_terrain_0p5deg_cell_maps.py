from pathlib import Path
import geopandas as gpd,pandas as pd
from shapely.geometry import box
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.colors import TwoSlopeNorm
ROOT=Path(__file__).resolve().parents[1]; R=ROOT/'outputs'/'reports'; F=ROOT/'outputs'/'figures'
admin0=gpd.read_file(ROOT/'data/external/hdx_cod_ab_syr/syr_admin0.geojson').to_crs('EPSG:4326')
admin1=gpd.read_file(ROOT/'data/external/hdx_cod_ab_syr/syr_admin1.geojson').to_crs('EPSG:4326')
syria=admin0.geometry.union_all()
loc=pd.read_csv(R/'chirps_merra2_location_median_by_elevation.csv')[['lon','lat','median_chirps_mm','median_merra2_mm']]
loc['ratio_of_medians']=loc.median_chirps_mm/loc.median_merra2_mm
loc['relative_difference_pct']=100*(loc.median_chirps_mm-loc.median_merra2_mm)/((loc.median_chirps_mm+loc.median_merra2_mm)/2)
for product in ['copernicus','nasadem']:
 d=pd.read_csv(R/f'terrain_0p5deg_cell_syria_{product}.csv').merge(loc,on=['lon','lat'])
 geoms=[box(x-.25,y-.25,x+.25,y+.25).intersection(syria) for x,y in zip(d.lon,d.lat)]
 gdf=gpd.GeoDataFrame(d,geometry=geoms,crs='EPSG:4326')
 if gdf.geometry.is_empty.any(): raise RuntimeError('Empty sample cell polygon')
 for metric,label,cmap,vmin,vmax,norm in [('slope_median_deg','Median slope (degrees)','terrain',0,None,None),('ratio_of_medians','CHIRPS / MERRA-2 ratio of median wet-season totals','viridis',.5,2.0,None),('relative_difference_pct','Relative difference (%)','RdYlBu_r',None,None,TwoSlopeNorm(vmin=-65,vcenter=0,vmax=75))]:
  fig,ax=plt.subplots(figsize=(8.5,8))
  gdf.plot(column=metric,ax=ax,cmap=cmap,legend=True,edgecolor='#333333',linewidth=.22,vmin=vmin,vmax=vmax,norm=norm,missing_kwds={'color':'lightgrey'})
  admin1.boundary.plot(ax=ax,color='#333333',linewidth=.35,alpha=.65)
  admin0.boundary.plot(ax=ax,color='black',linewidth=.8)
  ax.scatter(d.lon,d.lat,s=5,c='black',alpha=.35,zorder=3)
  ax.set_xlim(35.3,42.8); ax.set_ylim(32.0,37.6); ax.set_aspect('equal',adjustable='box')
  ax.set_xlabel('Longitude (°E)'); ax.set_ylabel('Latitude (°N)')
  ax.set_title(f'Syria 0.5° sample-cell {label}\n{product.upper()}; 250 m DEM summaries, cells clipped to ADM0')
  ax.grid(alpha=.12); fig.tight_layout(); fig.savefig(F/f'terrain_0p5deg_{product}_{metric}_map.png',dpi=300); plt.close(fig)
print('MAPS CREATED')
