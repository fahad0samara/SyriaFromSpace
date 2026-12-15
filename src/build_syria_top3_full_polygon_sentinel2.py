from pathlib import Path
import json,re,warnings
import numpy as np,pandas as pd,geopandas as gpd,pystac_client,planetary_computer,requests,rasterio
from shapely.geometry import mapping,shape
from rasterio.windows import from_bounds as window_from_bounds
from rasterio.warp import transform_bounds,reproject,Resampling
from rasterio.features import geometry_mask
from rasterio.enums import Resampling as RioResampling
from rasterio.transform import from_bounds
from rasterio.merge import merge
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path.cwd(); OUT=ROOT/'outputs/sentinel2_validation_2024_25/full_polygon_top3'; OUT.mkdir(parents=True,exist_ok=True)
GPKG=ROOT/'outputs/reports/syria_2024_25_cropland_hotspot_clusters.gpkg'
clusters=pd.read_csv(ROOT/'outputs/reports/syria_2024_25_cropland_contiguous_clusters.csv').sort_values('cells',ascending=False).head(3)
polys=gpd.read_file(GPKG,layer='cropland_hotspot_clusters')
cat=pystac_client.Client.open('https://planetarycomputer.microsoft.com/api/stac/v1')
seasons={'2023-24':(('2023-10-01','2024-04-30')),'2024-25':(('2024-10-01','2025-04-30'))}
phases={'Autumn':('10-01','11-30'),'Winter':('12-01','02-29'),'Spring':('03-01','04-30')}

def get_meta(item):
 txt=requests.get(item.assets['product-metadata'].href,timeout=90).text
 q=float(re.search(r'<BOA_QUANTIFICATION_VALUE[^>]*>(.*?)</BOA_QUANTIFICATION_VALUE>',txt).group(1))
 off={int(b):float(v) for b,v in re.findall(r'<BOA_ADD_OFFSET\s+band_id="(\d+)">(.*?)</BOA_ADD_OFFSET>',txt)}
 return q,off

def phase_dates(season,phase):
 y=int(season[:4]); sm,em=phases[phase]
 if phase=='Autumn': return f'{y}-{sm}',f'{y}-{em}'
 if phase=='Winter': return f'{y}-12-01',f'{y+1}-02-29'
 return f'{y+1}-03-01',f'{y+1}-04-30'

def raster_part(item,band,geom4326):
 with rasterio.open(item.assets[band].href) as ds:
  bounds=transform_bounds('EPSG:4326',ds.crs,*geom4326.bounds,densify_pts=21)
  win=window_from_bounds(*bounds,transform=ds.transform).round_offsets().round_lengths()
  # Downsample all bands onto one common 30 m grid to keep national-scale processing tractable.
  outw=max(1,int(np.ceil((bounds[2]-bounds[0])/30.0))); outh=max(1,int(np.ceil((bounds[3]-bounds[1])/30.0)))
  method=RioResampling.nearest if band=='SCL' else RioResampling.average
  arr=ds.read(1,window=win,out_shape=(outh,outw),resampling=method)
  tr=from_bounds(bounds[0],bounds[1],bounds[2],bounds[3],outw,outh); crs=ds.crs
 return arr,tr,crs

def scene_ndvi(item,tile_geom):
 item=planetary_computer.sign(item)
 if tile_geom.is_empty: raise ValueError('empty tile intersection')
 red,tr,crs=raster_part(item,'B04',tile_geom); nir,ntr,ncrs=raster_part(item,'B08',tile_geom); scl,strans,scrs=raster_part(item,'SCL',tile_geom)
 if red.shape!=nir.shape or tr!=ntr: raise ValueError('B04/B08 grid mismatch')
 scl10=scl
 if scl10.shape!=red.shape or strans!=tr: raise ValueError('SCL common grid mismatch')
 q,offs=get_meta(item)
 rr=(red.astype('float32')+offs.get(3,0))/q; nr=(nir.astype('float32')+offs.get(7,0))/q
 den=nr+rr; nd=np.divide(nr-rr,den,out=np.full(red.shape,np.nan,dtype='float32'),where=den>0)
 geomproj=gpd.GeoSeries([tile_geom],crs='EPSG:4326').to_crs(crs).iloc[0]
 inside=geometry_mask([mapping(geomproj)],out_shape=nd.shape,transform=tr,invert=True)
 valid=inside & ~np.isin(scl10,[0,1,3,7,8,9,10,11]) & np.isfinite(nd) & (rr>=0)&(nr>=0)
 nd[~valid]=np.nan
 return nd,tr,crs,valid,float(100*valid.sum()/max(1,inside.sum())),q,offs

all_stats=[]; all_scenes=[]; cluster_summary=[]; season_delta_tifs=[]
for _,c in clusters.iterrows():
 cid=c.cluster_id; row=polys[polys.cluster_id.eq(cid)].iloc[0]; geom=row.geometry
 print('CLUSTER',cid,c.governorate,'cells',int(c.cells),'area_km2_approx',float(c.area_km2_approx),flush=True)
 cluster_dir=OUT/cid; cluster_dir.mkdir(exist_ok=True)
 # Search by exact polygon footprint for each seasonal window and retain best cloud scene per MGRS tile.
 selected={}
 for season,(start,end) in seasons.items():
  items=list(cat.search(collections=['sentinel-2-l2a'],intersects=mapping(geom),datetime=f'{start}T00:00:00Z/{end}T23:59:59Z',max_items=2000).items())
  items=[it for it in items if it.geometry and shape(it.geometry).intersects(geom) and it.properties.get('s2:mgrs_tile')]
  print(' CATALOG',season,'items',len(items),'tiles',len(set(i.properties['s2:mgrs_tile'] for i in items)),flush=True)
  for phase in phases:
   a,b=phase_dates(season,phase); cand=[i for i in items if a<=i.datetime.date().isoformat()<=b]
   bytile={}
   for it in cand:
    tile=it.properties['s2:mgrs_tile']; bytile.setdefault(tile,[]).append(it)
   selected[(season,phase)]={}
   for tile,arr in bytile.items():
    arr.sort(key=lambda i:i.properties.get('eo:cloud_cover',1000))
    selected[(season,phase)][tile]=arr[:12]
   print('  ',phase,'candidate_tiles',len(bytile),flush=True)
 # Freeze one geometry per MGRS tile so both seasons use an identical pixel grid.
 tile_geoms={}
 for key,cands in selected.items():
  for tile,candlist in cands.items():
   if tile not in tile_geoms and candlist:
    tile_geoms[tile]=geom.intersection(shape(candlist[0].geometry))
 # Per phase & tile best valid image; then paired pixelwise deltas across seasons.
 tile_phase={}
 for season in seasons:
  for phase in phases:
   for tile,cands in selected[(season,phase)].items():
    # only consider candidates intersecting geometry; choose best cloud scene with >=60% valid pixels within polygon part
    best=None
    for it in cands:
     try:
      nd,tr,crs,valid,vpct,q,offs=scene_ndvi(it,tile_geoms[tile])
      if vpct<60 or int(valid.sum())<100: continue
      best=(it,nd,tr,crs,valid,vpct,q,offs); break
     except Exception as e:
      print('   READ_ERROR',season,phase,tile,it.id,type(e).__name__,str(e)[:90],flush=True)
    if best is None:
     print('   NO_VALID_SCENE',season,phase,tile,'candidates',len(cands),flush=True); continue
    it,nd,tr,crs,valid,vpct,q,offs=best
    tile_phase[(season,phase,tile)]=best
    all_scenes.append({'cluster_id':cid,'governorate':c.governorate,'season':season,'phase':phase,'tile':tile,'date':it.datetime.date().isoformat(),'item_id':it.id,'catalogue_cloud_pct':float(it.properties.get('eo:cloud_cover',np.nan)),'valid_pct_inside_polygon':vpct,'valid_pixels':int(valid.sum()),'quantification':q,'offset_B04':offs.get(3,0),'offset_B08':offs.get(7,0)})
    print('   SELECT',season,phase,tile,it.datetime.date(),'valid%',round(vpct,1),'cloud',round(float(it.properties.get('eo:cloud_cover',999)),2),flush=True)
 # Compute paired per-pixel deltas by matching tile grids and mask intersection.
 phase_tile_deltas={}
 for phase in phases:
  for tile in sorted(set(k[2] for k in tile_phase if k[0]=='2023-24' and k[1]==phase and k[2] in [x[2] for x in tile_phase if x[0]=='2024-25' and x[1]==phase])):
   old=tile_phase[('2023-24',phase,tile)]; new=tile_phase[('2024-25',phase,tile)]
   oi,ond,otr,ocrs,ov,_,_,_=old; ni,nnd,ntr,ncrs,nv,_,_,_=new
   if ond.shape!=nnd.shape or otr!=ntr or ocrs!=ncrs:
    print('   GRID_MISMATCH',phase,tile,ond.shape,nnd.shape,flush=True); continue
   valid=np.isfinite(ond)&np.isfinite(nnd)&ov&nv
   delta=np.full(ond.shape,np.nan,dtype='float32'); delta[valid]=nnd[valid]-ond[valid]
   vals=delta[valid]
   if len(vals)<100: continue
   phase_tile_deltas[(phase,tile)]=(delta,otr,ocrs,valid)
   all_stats.append({'cluster_id':cid,'governorate':c.governorate,'phase':phase,'tile':tile,'paired_valid_pixels':int(len(vals)),'paired_coverage_pct':float(100*len(vals)/max(1,int((ov|nv).sum()))),'ndvi_delta_median':float(np.median(vals)),'ndvi_delta_q25':float(np.percentile(vals,25)),'ndvi_delta_q75':float(np.percentile(vals,75)),'fraction_delta_below_minus_0_05_pct':float(100*np.mean(vals<-.05)),'fraction_delta_below_minus_0_02_pct':float(100*np.mean(vals<-.02)),'fraction_delta_above_plus_0_02_pct':float(100*np.mean(vals>.02))})
 # write tile-level phase deltas
 for (phase,tile),(delta,tr,crs,valid) in phase_tile_deltas.items():
  path=cluster_dir/f'{cid}_{phase}_{tile}_NDVI_delta_2024_25_minus_2023_24.tif'
  with rasterio.open(path,'w',driver='GTiff',height=delta.shape[0],width=delta.shape[1],count=1,dtype='float32',crs=crs,transform=tr,nodata=-9999,compress='deflate',predictor=3) as dst:
   dst.write(np.where(np.isfinite(delta),delta,-9999).astype('float32'),1); dst.set_band_description(1,'NDVI change: 2024-25 minus 2023-24')
 # Season aggregate per tile: median delta across available phases, then collect cluster-wide stats
 for tile in sorted(set(t for _,t in phase_tile_deltas)):
  arrs=[phase_tile_deltas[(ph,tile)][0] for ph in phases if (ph,tile) in phase_tile_deltas]
  if not arrs: continue
  stack=np.stack(arrs); med=np.nanmedian(stack,axis=0).astype('float32'); med[~np.isfinite(med)]=np.nan
  ref=next(phase_tile_deltas[(ph,tile)] for ph in phases if (ph,tile) in phase_tile_deltas)
  tr,crs=ref[1],ref[2]
  path=cluster_dir/f'{cid}_seasonal_median_NDVI_delta_{tile}.tif'
  with rasterio.open(path,'w',driver='GTiff',height=med.shape[0],width=med.shape[1],count=1,dtype='float32',crs=crs,transform=tr,nodata=-9999,compress='deflate',predictor=3) as dst:
   dst.write(np.where(np.isfinite(med),med,-9999).astype('float32'),1); dst.set_band_description(1,'Median of paired phase NDVI changes')
  season_delta_tifs.append((cid,path))
 # cluster-wide seasonal summary pooling valid paired pixels from all tile phase deltas
 vals_by_phase={}
 for (ph,tile),(delta,tr,crs,valid) in phase_tile_deltas.items():
  vals=delta[np.isfinite(delta)]
  if len(vals): vals_by_phase.setdefault(ph,[]).append(vals)
 for ph,parts in vals_by_phase.items():
  vals=np.concatenate(parts)
  cluster_summary.append({'cluster_id':cid,'governorate':c.governorate,'cluster_cells':int(c.cells),'phase':ph,'tiles_paired':len(parts),'paired_valid_pixels':int(len(vals)),'ndvi_delta_median':float(np.median(vals)),'ndvi_delta_q25':float(np.percentile(vals,25)),'ndvi_delta_q75':float(np.percentile(vals,75)),'fraction_delta_below_minus_0_05_pct':float(100*np.mean(vals<-.05)),'fraction_delta_below_minus_0_02_pct':float(100*np.mean(vals<-.02)),'fraction_delta_above_plus_0_02_pct':float(100*np.mean(vals>.02))})
# Save all outputs
pd.DataFrame(all_scenes).to_csv(OUT/'syria_top3_full_polygon_selected_scenes.csv',index=False,encoding='utf-8-sig')
pd.DataFrame(all_stats).to_csv(OUT/'syria_top3_full_polygon_phase_tile_pixel_deltas.csv',index=False,encoding='utf-8-sig')
pd.DataFrame(cluster_summary).to_csv(OUT/'syria_top3_full_polygon_phase_summary.csv',index=False,encoding='utf-8-sig')
# summarize seasonal pixelwise median change from phase-level tile stats
ss=pd.DataFrame(cluster_summary)
if not ss.empty:
 rows=[]
 for cid,g in ss.groupby('cluster_id'):
  # equal-weight median across phase medians; pooled pixel quantiles are reported per phase above
  rows.append({'cluster_id':cid,'governorate':g.governorate.iloc[0],'phases_with_data':len(g),'median_of_phase_medians':float(g.ndvi_delta_median.median()),'min_phase_median':float(g.ndvi_delta_median.min()),'max_phase_median':float(g.ndvi_delta_median.max()),'median_fraction_pixels_delta_below_minus_0_02_pct':float(g.fraction_delta_below_minus_0_02_pct.median())})
 pd.DataFrame(rows).to_csv(OUT/'syria_top3_full_polygon_seasonal_summary.csv',index=False,encoding='utf-8-sig')
# Save metadata and chart
meta={'source':'Microsoft Planetary Computer public STAC Sentinel-2 L2A','target_clusters':clusters[['cluster_id','governorate','cells','area_km2_approx']].to_dict('records'),'seasons':seasons,'phase_windows':phases,'selection':'Per cluster, season, phase and MGRS tile, choose the lowest catalogue-cloud scene among up to 12 candidates that yields >=60% valid SCL pixels inside the cluster polygon.','reflectance':'(DN + BOA_ADD_OFFSET)/QUANTIFICATION_VALUE, parsed per item; B04 band_id 3 and B08 band_id 7.','cloud_mask':'SCL classes 0,1,3,7,8,9,10,11 excluded.','analysis_resolution_m':30,'paired_comparison':'Pixelwise NDVI difference for same MGRS tile, same phase, common 30 m grid, intersecting valid pixels only. Seasonal raster is median of available phase deltas per pixel.','limits':'Only matched tile-phase coverage is summarized. Phase dates are selected scenes, not full monthly composites; no inference about yield or causality.'}
(OUT/'syria_top3_full_polygon_metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf-8')
print('DONE scenes',len(all_scenes),'tile_phase_stats',len(all_stats),'cluster_phase_rows',len(cluster_summary),flush=True)
print(pd.DataFrame(cluster_summary).to_string(index=False),flush=True)
print('OUT',OUT,flush=True)
