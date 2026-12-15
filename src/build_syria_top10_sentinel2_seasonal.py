from pathlib import Path
import re, json, calendar, warnings
import numpy as np, pandas as pd, pystac_client, planetary_computer, requests, rasterio, geopandas as gpd
from shapely.geometry import shape,Point
from rasterio.windows import from_bounds
from rasterio.warp import transform_bounds,reproject,Resampling
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path.cwd(); OUT=ROOT/'outputs'/'sentinel2_validation_2024_25'/'scaleup_top10'; OUT.mkdir(parents=True,exist_ok=True)
clusters=pd.read_csv(ROOT/'outputs/reports/syria_2024_25_cropland_contiguous_clusters.csv').sort_values('cells',ascending=False).head(10)
cells=pd.read_csv(ROOT/'outputs/reports/syria_2024_25_cropland_cluster_cells.csv')
cat=pystac_client.Client.open('https://planetarycomputer.microsoft.com/api/stac/v1')
seasons={'2023-24':('2023-10-01','2024-04-30'),'2024-25':('2024-10-01','2025-04-30')}
windows=[('Autumn',None,None),('Winter',None,None),('Spring',None,None)]
def metadata(item):
 txt=requests.get(item.assets['product-metadata'].href,timeout=60).text
 q=float(re.search(r'<BOA_QUANTIFICATION_VALUE[^>]*>(.*?)</BOA_QUANTIFICATION_VALUE>',txt).group(1))
 off={int(b):float(v) for b,v in re.findall(r'<BOA_ADD_OFFSET\s+band_id="(\d+)">(.*?)</BOA_ADD_OFFSET>',txt)}
 return q,off
def read(item,band,bbox):
 with rasterio.open(item.assets[band].href) as ds:
  bb=transform_bounds('EPSG:4326',ds.crs,*bbox,densify_pts=21); w=from_bounds(*bb,transform=ds.transform).round_offsets().round_lengths()
  return ds.read(1,window=w),ds.window_transform(w),ds.crs
def window_dates(season,start_mmdd,end_mmdd):
 y=int(season[:4]); a=f'{y}-{start_mmdd}'; b=f'{y}-{end_mmdd}'
 if start_mmdd[:2] in ['12'] or start_mmdd[:2] in ['10','11']:
  if int(start_mmdd[:2])>=10: pass
 else: a=f'{y+1}-{start_mmdd}'; b=f'{y+1}-{end_mmdd}'
 return a,b
sites=[]
for _,c in clusters.iterrows():
 sub=cells[cells.cluster_id.eq(c.cluster_id)].copy(); sub['d2']=(sub.longitude-float(c.centroid_lon))**2+(sub.latitude-float(c.centroid_lat))**2
 s=sub.sort_values(['d2','ndvi_anomaly']).iloc[0]
 sites.append({'cluster_id':c.cluster_id,'governorate':c.governorate,'cluster_cells':int(c.cells),'cluster_median_rain_anomaly_pct':float(c.median_rain_anomaly_pct),'cluster_median_MODIS_ndvi_anomaly':float(c.median_ndvi_anomaly),'site_cell_id':int(s.cell_id),'lon':float(s.longitude),'lat':float(s.latitude),'site_cell_rain_anomaly_pct':float(s.rainfall_anomaly_pct),'site_cell_MODIS_ndvi_anomaly':float(s.ndvi_anomaly)})
monthly=[]; selected=[]
for site in sites:
 lon,lat=site['lon'],site['lat']; bbox=[lon-.026,lat-.026,lon+.026,lat+.026]; point=Point(lon,lat)
 print('SITE',site['cluster_id'],site['governorate'],'cell',site['site_cell_id'],flush=True)
 for season,(start,end) in seasons.items():
  items=list(cat.search(collections=['sentinel-2-l2a'],bbox=bbox,datetime=f'{start}T00:00:00Z/{end}T23:59:59Z',max_items=500).items())
  items=[it for it in items if it.geometry and shape(it.geometry).covers(point)]
  print(' CATALOG',season,'covering',len(items),flush=True)
  for phase,sm,em in windows:
   # windows crossing calendar years are explicit
   y=int(season[:4])
   if phase=='Autumn': a,b=f'{y}-10-01',f'{y}-11-30'
   elif phase=='Winter': a,b=f'{y}-12-01',f'{y+1}-02-29'
   else: a,b=f'{y+1}-03-01',f'{y+1}-04-30'
   cand=[it for it in items if a<=it.datetime.date().isoformat()<=b]
   cand.sort(key=lambda it:it.properties.get('eo:cloud_cover',1000))
   if not cand:
    print('  NO_CANDIDATE',season,phase,flush=True); continue
   chosen=None
   for c in cand[:8]:
    it=planetary_computer.sign(c)
    try:
     red,tr,crs=read(it,'B04',bbox); nir,ntr,ncrs=read(it,'B08',bbox); scl,strans,scrs=read(it,'SCL',bbox)
     scl10=np.zeros(red.shape,dtype=np.uint8)
     reproject(source=scl,destination=scl10,src_transform=strans,src_crs=scrs,dst_transform=tr,dst_crs=crs,resampling=Resampling.nearest)
     valid=~np.isin(scl10,[0,1,3,7,8,9,10,11])
     q,offs=metadata(it)
     redref=(red.astype('float32')+offs.get(3,0))/q; nirref=(nir.astype('float32')+offs.get(7,0))/q
     den=nirref+redref; nd=np.divide(nirref-redref,den,out=np.full(red.shape,np.nan,dtype='float32'),where=den>0)
     valid &= np.isfinite(nd)&(redref>=0)&(nirref>=0); vals=nd[valid]
     clear=100*float(valid.mean())
     if clear<65 or len(vals)<100: continue
     chosen={'item':it,'ndvi_median':float(np.median(vals)),'q25':float(np.percentile(vals,25)),'q75':float(np.percentile(vals,75)),'valid_pct':clear,'valid_pixels':int(len(vals)),'total_pixels':int(valid.size),'quantification':q,'offset_B04':offs.get(3,0),'offset_B08':offs.get(7,0)}; break
    except Exception as e:
     print('  CANDIDATE_ERROR',phase,c.id,type(e).__name__,str(e)[:100],flush=True)
   if chosen is None:
    print('  NO_USABLE',season,phase,'candidates',len(cand),flush=True); continue
   it=chosen['item']; row={**site,'season':season,'phase':phase,'acquisition_date':it.datetime.date().isoformat(),'item_id':it.id,'mgrs_tile':it.properties.get('s2:mgrs_tile'),'catalogue_cloud_cover_pct':it.properties.get('eo:cloud_cover'),**{k:v for k,v in chosen.items() if k!='item'}}
   row.pop('item',None); monthly.append(row); selected.append({k:row[k] for k in ['cluster_id','season','phase','acquisition_date','item_id','catalogue_cloud_cover_pct','valid_pct','ndvi_median','offset_B04','offset_B08']})
   pd.DataFrame(monthly).to_csv(OUT/'syria_top10_sentinel2_phase_scene_metrics.csv',index=False,encoding='utf-8-sig')
   print('  PICK',season,phase,it.datetime.date(),'cloud',round(float(it.properties.get('eo:cloud_cover',999)),2),'clear',round(chosen['valid_pct'],1),'NDVI',round(chosen['ndvi_median'],4),flush=True)

m=pd.DataFrame(monthly)
# Per season median of phase-level NDVI medians: no pixelwise stacking across differently aligned UTM grids.
seasonal=m.groupby(['cluster_id','governorate','season'],as_index=False).agg(usable_phases=('phase','count'),phases_used=('phase',lambda x:','.join(x)),seasonal_ndvi_median=('ndvi_median','median'),median_valid_pixel_pct=('valid_pct','median'),median_scene_cloud_pct=('catalogue_cloud_cover_pct','median'))
base=pd.DataFrame(sites)
seasonal=seasonal.merge(base,on=['cluster_id','governorate'],how='left')
seasonal.to_csv(OUT/'syria_top10_sentinel2_seasonal_metrics.csv',index=False,encoding='utf-8-sig')
wide=seasonal.pivot_table(index=['cluster_id','governorate','site_cell_id','lon','lat','site_cell_rain_anomaly_pct','site_cell_MODIS_ndvi_anomaly','cluster_cells','cluster_median_rain_anomaly_pct','cluster_median_MODIS_ndvi_anomaly'],columns='season',values='seasonal_ndvi_median').reset_index()
if '2023-24' in wide.columns and '2024-25' in wide.columns: wide['sentinel2_ndvi_change_2024_25_vs_2023_24']=wide['2024-25']-wide['2023-24']
wide.to_csv(OUT/'syria_top10_sentinel2_seasonal_comparison.csv',index=False,encoding='utf-8-sig')
# Paired seasonal small-multiple chart; each row is one hotspot sample site.
fig,axs=plt.subplots(len(sites),1,figsize=(12,2.4*len(sites)),sharex=True,constrained_layout=True)
for ax,site in zip(axs,sites):
 sub=m[m.cluster_id.eq(site['cluster_id'])]
 for season in ['2023-24','2024-25']:
  ss=sub[sub.season.eq(season)].set_index('phase').reindex(['Autumn','Winter','Spring'])
  ax.plot(['Autumn','Winter','Spring'],ss.ndvi_median.values,marker='o',label=season)
 ax.set_title(f"{site['governorate']} | {site['cluster_id']} | cell {site['site_cell_id']} | MODIS anomaly {site['site_cell_MODIS_ndvi_anomaly']:.3f}",loc='left',fontsize=9)
 ax.set_ylabel('S2 NDVI'); ax.grid(True,alpha=.25); ax.legend(loc='upper left',ncol=2,fontsize=8)
fig.suptitle('Top 10 Syria cropland hotspots | Sentinel-2 L2A phase medians | BOA offset corrected',fontsize=14)
fig.savefig(OUT/'syria_top10_sentinel2_phase_comparison.png',dpi=170,bbox_inches='tight'); plt.close(fig)
# Cross-sensor summary table
summary=wide.copy()
summary['rain_deficit_cluster_pct']=summary.cluster_median_rain_anomaly_pct
summary['MODIS_ndvi_cluster_anomaly']=summary.cluster_median_MODIS_ndvi_anomaly
summary.to_csv(OUT/'syria_top10_sentinel2_cross_sensor_summary.csv',index=False,encoding='utf-8-sig')
meta={'source':'Microsoft Planetary Computer public STAC Sentinel-2 L2A','seasons':seasons,'phase_windows':{'Autumn':'Oct-Nov','Winter':'Dec-Feb','Spring':'Mar-Apr'},'scene_selection':'Best catalogue-cloud scene per phase among up to eight candidates, requiring >=65% SCL-valid pixels in sample window.','reflectance_formula':'(DN + BOA_ADD_OFFSET) / BOA_QUANTIFICATION_VALUE parsed from each scene product metadata; B04 band_id 3, B08 band_id 7.','cloud_mask':'SCL classes 0,1,3,7,8,9,10,11 excluded; class 2 retained.','site_selection':'For each of the ten largest clusters, choose the actual member cell nearest the cluster centroid. One representative cell per cluster; not a full cluster-wide spatial validation.','seasonal_statistic':'Median of three phase-level spatial median NDVI values (Autumn, Winter, Spring). No pixelwise compositing across differing UTM grid origins.','interpretation':'Independent Sentinel-2 cross-sensor check only; not yield loss, crop-failure or causal proof.','sites':sites,'selected_scenes':selected}
(OUT/'syria_top10_sentinel2_validation_metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf-8')
print('DONE scenes',len(m),'seasonal_rows',len(seasonal),'paired_rows',len(wide),flush=True)
print(seasonal[['governorate','season','usable_phases','seasonal_ndvi_median','median_valid_pixel_pct']].to_string(index=False),flush=True)
print('OUTPUT',OUT,flush=True)
