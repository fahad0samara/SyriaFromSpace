from pathlib import Path
import json, numpy as np, pandas as pd, geopandas as gpd, rasterio
from rasterio.warp import reproject, Resampling, transform as transform_coords
from rasterio.transform import from_origin
from rasterio.windows import Window
from pystac_client import Client
import planetary_computer
ROOT=Path(__file__).resolve().parents[1]
MOD=ROOT/'data/processed/modis_codab_winter'; OUT=ROOT/'data/processed/worldcover2021_modis_grid'; OUT.mkdir(parents=True,exist_ok=True)
REPORT=ROOT/'outputs/reports'; FIG=ROOT/'outputs/figures'
RAIN_NDVI=REPORT/'syria_2024_25_cell_observed_ndvi_anomaly.csv'
GRID=ROOT/'data/external/chirps_v3_daily_rnl_syria/grid_cells.csv'
OUTTIF=OUT/'ESA_WorldCover_2021_v200_modal_on_MODIS_mosaic_unmasked.tif'
META=OUT/'worldcover_mosaic_unmasked_metadata.json'
# Establish the MODIS 250 m grid from the two adjacent Syria tiles.
with rasterio.open(MOD/'NDVI_2024-2025_h20v5.tif') as a, rasterio.open(MOD/'NDVI_2024-2025_h21v5.tif') as b:
 assert a.crs==b.crs and a.transform.a==b.transform.a and a.transform.e==b.transform.e
 left=min(a.bounds.left,b.bounds.left); right=max(a.bounds.right,b.bounds.right)
 top=max(a.bounds.top,b.bounds.top); bottom=min(a.bounds.bottom,b.bounds.bottom)
 res=a.transform.a; width=int(round((right-left)/res)); height=int(round((top-bottom)/abs(res)))
 transform=from_origin(left,top,res,abs(res)); crs=a.crs
print('TARGET_GRID',width,height,'res_m',res,flush=True)
# Discover 2021 v200 tiles for Syria.
adm=gpd.read_file(ROOT/'data/external/hdx_cod_ab_syr/syr_admin0.geojson').to_crs('EPSG:4326')
geom=adm.geometry.union_all(); cat=Client.open('https://planetarycomputer.microsoft.com/api/stac/v1')
items=list(cat.search(collections=['esa-worldcover'],bbox=list(geom.bounds),limit=100).items())
items=[planetary_computer.sign(x) for x in items if '_2021_v200_' in x.id and 'map' in x.assets]
if not items: raise RuntimeError('No ESA WorldCover 2021 v200 items')
print('WORLD_COVER_TILES',len(items),[x.id for x in items],flush=True)
if not OUTTIF.exists():
 mosaic=np.zeros((height,width),dtype='uint8')
 for i,item in enumerate(items,1):
  href=item.assets['map'].href
  with rasterio.Env(GDAL_HTTP_USERAGENT='SyriaFromSpace/1.0',GDAL_HTTP_MAX_RETRY='5',GDAL_HTTP_TIMEOUT='90'):
   with rasterio.open(href) as src:
    tile=np.zeros((height,width),dtype='uint8')
    reproject(source=rasterio.band(src,1),destination=tile,src_transform=src.transform,src_crs=src.crs,src_nodata=src.nodata or 0,dst_transform=transform,dst_crs=crs,dst_nodata=0,resampling=Resampling.mode,num_threads=2,init_dest_nodata=True)
  fill=(mosaic==0)&(tile!=0); mosaic[fill]=tile[fill]
  print('TILE_DONE',i,item.id,'filled',int(fill.sum()),flush=True)
 profile={'driver':'GTiff','height':height,'width':width,'count':1,'dtype':'uint8','crs':crs,'transform':transform,'nodata':0,'compress':'deflate','tiled':True,'blockxsize':256,'blockysize':256}
 with rasterio.open(OUTTIF,'w',**profile) as ds:
  ds.write(mosaic,1); ds.update_tags(product='ESA WorldCover 2021 v200',source_resolution='10m',aggregation='modal class to MODIS 231.66m grid',reference_year='2021')
 meta={'source':'ESA WorldCover 2021 v200','collection':'esa-worldcover','source_resolution_m':10,'target_resolution_m':float(res),'target_grid':'Full two-tile MODIS sinusoidal mosaic (h20v5 + h21v5), used for CHIRPS cell-centre sampling','resampling':'modal categorical aggregation','tile_ids':[x.id for x in items],'reference_year':2021,'country_mask_applied':False,'output':str(OUTTIF.relative_to(ROOT)),'license':'CC BY 4.0','doi':'10.5281/zenodo.7254221'}
 META.write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf-8')
# Validate the unmasked product and its metadata before any sampling.
if not META.exists(): raise RuntimeError('Unmasked WorldCover metadata is missing')
meta=json.loads(META.read_text(encoding='utf-8'))
if meta.get('country_mask_applied') is not False or meta.get('output')!=str(OUTTIF.relative_to(ROOT)):
 raise RuntimeError('WorldCover input is not explicitly identified as the unmasked mosaic')
with rasterio.open(OUTTIF) as check:
 if check.width!=width or check.height!=height or check.transform!=transform or check.crs!=crs or check.nodata!=0:
  raise RuntimeError('Unmasked WorldCover grid does not match the two-tile MODIS grid')
 if not np.isin(check.read(1),[0,10,20,30,40,50,60,70,80,90,95,100]).all():
  raise RuntimeError('Unmasked WorldCover contains unexpected class codes')
# Assign dominant class at each CHIRPS grid-cell centre. This is point sampling,
# so the full mosaic is intentional even when the containing raster pixel
# centre falls outside the country mask. All CHIRPS sample centres must be in Syria.
df=pd.read_csv(RAIN_NDVI); grid=pd.read_csv(GRID)
assert df.cell_id.nunique()==len(grid)==7428
points=gpd.GeoSeries(gpd.points_from_xy(grid.longitude,grid.latitude),crs='EPSG:4326')
inside_points=points.within(geom)|points.intersects(geom.boundary)
if not bool(inside_points.all()): raise RuntimeError(f'{int((~inside_points).sum())} CHIRPS cell centres fall outside Syria; unmasked point sampling is not valid')
xs,ys=transform_coords('EPSG:4326',crs,grid.longitude.astype(float).tolist(),grid.latitude.astype(float).tolist())
with rasterio.open(OUTTIF) as ds:
 samples=np.ma.asarray(list(ds.sample(list(zip(xs,ys)),masked=True))).reshape(-1)
 lc=samples.filled(0).astype('uint8')
classes={10:'Tree cover',20:'Shrubland',30:'Grassland',40:'Cropland',50:'Built-up',60:'Bare/sparse vegetation',70:'Snow/ice',80:'Permanent water',90:'Herbaceous wetland',95:'Mangroves',100:'Moss/lichen'}
df['worldcover2021_code']=lc; df['worldcover2021_class']=[classes.get(int(x),'NoData') for x in lc]
df['landcover_group']=df.worldcover2021_code.map({40:'Cropland',30:'Grassland',20:'Shrubland',10:'Tree cover',50:'Built-up',60:'Bare/sparse vegetation',80:'Water',90:'Wetland',95:'Mangroves',70:'Snow/ice',100:'Moss/lichen'}).fillna('NoData')
df.to_csv(REPORT/'syria_2024_25_cell_rain_ndvi_worldcover.csv',index=False,float_format='%.6f')
# All cells and priority hotspots summarized separately by land cover.
valid=df.ndvi_anomaly.notna(); hotspot=df.observed_ndvi_class.eq('Rain deficit + observed NDVI decline')
rows=[]
for grp,g in df.groupby('landcover_group'):
 v=g.ndvi_anomaly.notna(); h=g.observed_ndvi_class.eq('Rain deficit + observed NDVI decline')
 rows.append({'landcover_group':grp,'cells':len(g),'valid_ndvi_cells':int(v.sum()),'priority_hotspot_cells':int(h.sum()),'hotspot_share_of_valid_pct':float(100*h.sum()/v.sum()) if v.sum() else np.nan,'median_rain_anomaly_pct':float(g.rainfall_anomaly_pct.median()),'median_ndvi_anomaly':float(g.ndvi_anomaly.median()) if v.any() else np.nan})
summary=pd.DataFrame(rows).sort_values('priority_hotspot_cells',ascending=False)
summary.to_csv(REPORT/'syria_2024_25_rain_ndvi_hotspots_by_landcover.csv',index=False,float_format='%.4f')
# Governorate x cover table.
gov=gpd.read_file(ROOT/'data/external/hdx_cod_ab_syr/syr_admin1.geojson').to_crs('EPSG:4326')
pts=gpd.GeoDataFrame(df,geometry=gpd.points_from_xy(df.longitude,df.latitude),crs='EPSG:4326')
joined=gpd.sjoin(pts,gov[['adm1_name','geometry']],how='left',predicate='within')
joined.groupby(['adm1_name','landcover_group'],dropna=False).agg(cells=('cell_id','size'),valid_ndvi_cells=('ndvi_anomaly','count'),priority_hotspot_cells=('observed_ndvi_class',lambda x:(x=='Rain deficit + observed NDVI decline').sum())).reset_index().to_csv(REPORT/'syria_2024_25_governorate_landcover_hotspots.csv',index=False)
# Plot actual 7,428 cell classification, using colors by cover class only for priority hotspots.
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fig,ax=plt.subplots(figsize=(11,9),dpi=180)
gov.boundary.plot(ax=ax,color='#303030',linewidth=.45,zorder=3)
colors={'Cropland':'#e31a1c','Grassland':'#33a02c','Shrubland':'#ff7f00','Tree cover':'#006d2c','Bare/sparse vegetation':'#bdbdbd','Built-up':'#6a3d9a','Water':'#1f78b4','Wetland':'#00a6a6','NoData':'#000000'}
for group,color in colors.items():
 q=df[hotspot & (df.landcover_group==group)]
 if len(q): ax.scatter(q.longitude,q.latitude,s=8,c=color,marker='s',linewidths=0,label=f'{group} ({len(q):,})')
ax.set_xlim(35.3,42.7);ax.set_ylim(32.0,37.7);ax.set_aspect('equal');ax.axis('off');ax.set_title('Syria | 2024-25 rainfall deficit + observed NDVI decline\nPriority cells coloured by ESA WorldCover 2021 class',weight='bold')
ax.legend(loc='lower left',fontsize=8,frameon=True,markerscale=1.5)
fig.text(.5,.025,'WorldCover 2021 v200 modal class aggregated to MODIS 231.66 m grid; labels are reference classes, not 2024-25 land-cover change.',ha='center',fontsize=8)
fig.tight_layout(rect=[0,.05,1,1]); mp=FIG/'syria_2024_25_rain_ndvi_hotspots_by_landcover.png';fig.savefig(mp,bbox_inches='tight');plt.close(fig)
print('CLASS_SUMMARY\n',summary.to_string(index=False),flush=True)
print('HOTSPOTS_TOTAL',int(hotspot.sum()),'VALID',int(valid.sum()),'CLASSIFIED',int((lc>0).sum()),'MAP',mp,'MAP_BYTES',mp.stat().st_size,flush=True)
