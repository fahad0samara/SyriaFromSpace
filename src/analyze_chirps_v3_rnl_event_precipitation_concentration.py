from pathlib import Path
import pandas as pd, numpy as np
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'outputs/reports/chirps_v3_rnl_daily_events'
CAT=OUT/'event_catalogue.csv'
rows=[]
for chunk in pd.read_csv(CAT,chunksize=250000):
 chunk=chunk[(chunk.configuration=='t1_consecutive') & (chunk.threshold_mm_day==1)]
 if chunk.empty:continue
 for keys,g in chunk.groupby(['season','cell_id','adm1_name','adm1_pcode'],sort=False):
  vals=g.event_precip_mm.to_numpy(dtype=float); total=float(g.season_precip_mm.iloc[0]); shares=vals/total if total>0 else np.zeros(len(vals)); sorted_sh=np.sort(shares)[::-1]
  # record aggregates (event list may split across chunk boundaries, but cell-season small and grouping should not split in CSV's ordering)
  rows.append((keys[0],keys[1],keys[2],keys[3],total,len(vals),sorted_sh[:1].sum(),sorted_sh[:3].sum(),np.sum(shares**2),float(-np.sum(np.where(shares>0,shares*np.log(shares),0)))))
# merge group fragments robustly across chunks
raw=pd.DataFrame(rows,columns=['season','cell_id','governorate','pcode','season_total','event_count','top1_share','top3_share','hhi','entropy'])
d=raw.groupby(['season','cell_id','governorate','pcode'],as_index=False).agg(season_total=('season_total','first'),event_count=('event_count','sum'),top1_share=('top1_share','max'),top3_share=('top3_share','max'),hhi=('hhi','max'),entropy=('entropy','max'))
# create regional and national weighted spatial season summaries from cells; lat-area weights from cell lookup
lookup=pd.read_csv(OUT/'cell_governorate_lookup.csv'); coords=pd.read_csv(ROOT/'data/external/chirps_v3_daily_rnl_syria/grid_cells.csv') if (ROOT/'data/external/chirps_v3_daily_rnl_syria/grid_cells.csv').exists() else None
if coords is not None and 'latitude' in coords.columns:
 lat=coords[['cell_id','latitude']]
else:
 # lookup may include coordinates
 lat=lookup[['cell_id','latitude']]
d=d.merge(lat,on='cell_id',how='left'); d['weight']=np.cos(np.deg2rad(d.latitude))
macro={'North/northeast':['Aleppo','Al-Hasakeh','Ar-Raqqa','Deir-ez-Zor'],'West/coastal/upland':['Lattakia','Tartous','Idleb','Hama','Homs'],'South/Damascus':['As-Sweida',"Dar'a",'Quneitra','Damascus','Rural Damascus']}
d['macroregion']=d.governorate.map({gov:reg for reg,gs in macro.items() for gov in gs})
metrics=['top1_share','top3_share','hhi','entropy','event_count']
# region weighted spatial averages each season
out=[]
for group,gg in d.groupby(['season','macroregion'],dropna=False):
 for m in metrics:
  out.append({'season':group[0],'macroregion':group[1],'metric':m,'weighted_mean':np.average(gg[m],weights=gg.weight),'weighted_median':gg[m].median(),'cells':len(gg)})
for season,gg in d.groupby('season'):
 for m in metrics:
  out.append({'season':season,'macroregion':'National','metric':m,'weighted_mean':np.average(gg[m],weights=gg.weight),'weighted_median':gg[m].median(),'cells':len(gg)})
result=pd.DataFrame(out);result.to_csv(OUT/'event_precipitation_concentration_spatial_seasonal.csv',index=False)
print('cell seasons',len(d),'regional rows',len(result));print(result[result.metric.isin(['top1_share','top3_share','hhi'])].groupby(['macroregion','metric']).weighted_mean.median().to_string())
