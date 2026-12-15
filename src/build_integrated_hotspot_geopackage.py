import os,sqlite3,csv,json
import geopandas as gpd
src='outputs/reports/syria_2024_25_cropland_hotspots_HOT_OCHA_crosscheck.gpkg'
out='outputs/reports/syria_2024_25_cropland_hotspots_Sentinel2_HOT_OCHA.gpkg'
phasefile='outputs/sentinel2_validation_2024_25/full_polygon_top3/syria_top3_full_polygon_phase_summary.csv'
pixfile='outputs/sentinel2_validation_2024_25/full_polygon_top3/syria_top3_full_polygon_pixelwise_summary.csv'
with open(phasefile,encoding='utf-8-sig') as f: phases=list(csv.DictReader(f))
with open(pixfile,encoding='utf-8-sig') as f: pixels={r['cluster_id']:r for r in csv.DictReader(f)}
ph={r['cluster_id']+'|'+r['phase']:r for r in phases}
if os.path.exists(out): os.remove(out)
con=sqlite3.connect(src); layers=[r[0] for r in con.execute('select table_name from gpkg_contents').fetchall()]; con.close()
for i,layer in enumerate(layers):
 g=gpd.read_file(src,layer=layer)
 if layer=='hotspot_polygons':
  g['sentinel2_checked']=g.cluster_id.isin(pixels)
  for col in ['s2_valid_pixels','s2_median_delta','s2_q25_delta','s2_q75_delta','s2_pct_below_m002','s2_spring_median_delta','s2_spring_pct_below_m002']:
   g[col]=None
  for idx,r in g[g.sentinel2_checked].iterrows():
   p=pixels[r.cluster_id]; s=ph[r.cluster_id+'|Spring']
   g.at[idx,'s2_valid_pixels']=int(p['valid_pixels'])
   g.at[idx,'s2_median_delta']=float(p['median'])
   g.at[idx,'s2_q25_delta']=float(p['q25'])
   g.at[idx,'s2_q75_delta']=float(p['q75'])
   g.at[idx,'s2_pct_below_m002']=float(p['below_m002_pct'])
   g.at[idx,'s2_spring_median_delta']=float(s['ndvi_delta_median'])
   g.at[idx,'s2_spring_pct_below_m002']=float(s['fraction_delta_below_minus_0_02_pct'])
 g.to_file(out,layer=layer,driver='GPKG',mode='w' if i==0 else 'a',index=False)
check=sqlite3.connect(out); ll=check.execute('select table_name from gpkg_contents').fetchall(); check.close()
g=gpd.read_file(out,layer='hotspot_polygons')
print('OUTPUT',os.path.abspath(out)); print('LAYERS',json.dumps([x[0] for x in ll])); print('FEATURES',len(g),'S2_CHECKED',int(g.sentinel2_checked.sum()),'CRS',g.crs)
for _,r in g[g.sentinel2_checked].iterrows(): print(json.dumps({'cluster':r.cluster_id,'median':r.s2_median_delta,'spring':r.s2_spring_median_delta,'below':r.s2_pct_below_m002},ensure_ascii=True))
