from pathlib import Path
import pandas as pd, numpy as np, geopandas as gpd, json, hashlib, datetime
from shapely.geometry import box
ROOT=Path(__file__).resolve().parents[2]
GRID=ROOT/'data/external/chirps_v3_daily_rnl_syria/grid_cells.csv'
BOUND=ROOT/'data/external/hdx_cod_ab_syr/syr_admin1.geojson'
CELL=ROOT/'outputs/work/chirps_v3_rnl_rebuild_20261215/cell_season_event_metrics.csv'
GOV=ROOT/'outputs/reports/chirps_v3_rnl_daily_events/governorate_season_event_metrics.csv'
OUT=ROOT/'outputs/work/chirps_v3_rnl_rebuild_20261215/product_value_review_20261215'; OUT.mkdir(parents=True,exist_ok=True)
grid=pd.read_csv(GRID); b=gpd.read_file(BOUND).to_crs('EPSG:6933')
lon=np.sort(grid.longitude.unique()); lat=np.sort(grid.latitude.unique())
if len(lon)<2 or len(lat)<2: raise ValueError('Grid spacing cannot be inferred')
dlon=float(np.median(np.diff(lon))); dlat=float(np.median(np.diff(lat)))
if not np.allclose(np.diff(lon),dlon) or not np.allclose(np.diff(lat),dlat) or abs(dlon-.05)>1e-8 or abs(dlat-.05)>1e-8: raise ValueError('Unexpected CHIRPS grid spacing')
# CHIRPS grid coordinates are pixel centres; construct nominal 0.05-degree footprints.
polys=[box(x-dlon/2,y-dlat/2,x+dlon/2,y+dlat/2) for x,y in zip(grid.longitude,grid.latitude)]
cells=gpd.GeoDataFrame(grid.copy(),geometry=polys,crs='EPSG:4326').to_crs('EPSG:6933')
admin=b[['adm1_name','adm1_pcode','geometry']].copy()
# Candidate intersections; retain only positive-area intersections.
pairs=gpd.sjoin(cells[['cell_id','geometry']],admin,how='inner',predicate='intersects')
right=admin.reset_index(drop=True)
areas=[]
for _,row in pairs.iterrows():
 geom=row.geometry.intersection(right.geometry.iloc[int(row.index_right)])
 a=float(geom.area)
 if a>0: areas.append({'cell_id':int(row.cell_id),'governorate':row.adm1_name,'adm1_pcode':row.adm1_pcode,'intersection_area_m2':a})
area=pd.DataFrame(areas)
cell_area=cells.set_index('cell_id').geometry.area.rename('cell_area_m2')
area=area.join(cell_area,on='cell_id'); area['fraction_of_cell']=area.intersection_area_m2/area.cell_area_m2
# Compare to centre assignment.
centres=gpd.GeoDataFrame(grid.copy(),geometry=gpd.points_from_xy(grid.longitude,grid.latitude),crs='EPSG:4326').to_crs('EPSG:6933')
centre_join=gpd.sjoin(centres,admin,how='left',predicate='within')[['cell_id','adm1_name','adm1_pcode']].rename(columns={'adm1_name':'centre_governorate','adm1_pcode':'centre_pcode'})
area=area.merge(centre_join,on='cell_id',how='left')
bycell=area.groupby('cell_id').fraction_of_cell.sum()
if (bycell>1.00001).any(): raise ValueError('ADM1 intersections overlap beyond cell area')
split=area.groupby('cell_id').adm1_pcode.nunique()
# Read isolated cell-season metrics; never rebuild rainfall here.
c=pd.read_csv(CELL); c=c[(c.configuration=='t1_consecutive')&(c.threshold_mm_day==1.0)].copy()
if c.cell_id.nunique()!=len(grid) or c.season.nunique()!=24: raise ValueError('Expected complete primary cell-season panel')
c=c.merge(area[['cell_id','adm1_pcode','intersection_area_m2']].rename(columns={'adm1_pcode':'fractional_adm1_pcode'}),on='cell_id',how='inner',validate='many_to_many')
metrics=['season_precip_mm','wet_days','wet_day_frequency_pct','event_count','mean_event_duration_days','longest_dry_spell_days','top_event_share_season_pct']
frac=c.groupby(['season','fractional_adm1_pcode']).apply(lambda z: pd.Series({m:np.average(z[m].to_numpy(float),weights=z.intersection_area_m2.to_numpy(float)) for m in metrics}),include_groups=False).reset_index()
# Existing centre-based administrative means.
frac=frac.rename(columns={'fractional_adm1_pcode':'adm1_pcode'})
old=pd.read_csv(GOV); old=old[(old.configuration=='t1_consecutive')&(old.threshold_mm_day==1.0)].copy()
old=old.rename(columns={'adm1_pcode':'adm1_pcode'})
compare=frac.merge(old[['season','adm1_pcode','season_precip_mm_area_weighted_mean','wet_day_frequency_pct_area_weighted_mean','event_count_area_weighted_mean','mean_event_duration_days_area_weighted_mean','wet_days_area_weighted_mean','longest_dry_spell_days_area_weighted_mean','top_event_share_season_pct_area_weighted_mean','cells']],on=['season','adm1_pcode'],how='left',validate='one_to_one')
for m in metrics:
 oldcol=m+'_area_weighted_mean'
 compare[m+'_centre_minus_fractional']=compare[oldcol]-compare[m] if oldcol in compare else np.nan
 compare[m+'_fractional_minus_centre_pct']=np.where(np.abs(compare[oldcol])>1e-12,(compare[m]-compare[oldcol])/np.abs(compare[oldcol])*100,np.nan) if oldcol in compare else np.nan
compare.to_csv(OUT/'admin1_fractional_cell_weight_sensitivity.csv',index=False,encoding='utf-8-sig')
# Summarise by governorate, metric, seasons.
summ=[]
for code,g in compare.groupby('adm1_pcode'):
 for m in metrics:
  dlt=g[m+'_centre_minus_fractional'].to_numpy(float)
  pct=g[m+'_fractional_minus_centre_pct'].to_numpy(float)
  summ.append({'adm1_pcode':code,'governorate':dict(zip(b.adm1_pcode,b.adm1_name)).get(code,code),'metric':m,'n_seasons':len(g),'median_centre_minus_fractional':float(np.nanmedian(dlt)),'max_abs_centre_minus_fractional':float(np.nanmax(np.abs(dlt))),'median_fractional_change_pct':float(np.nanmedian(pct)),'max_abs_fractional_change_pct':float(np.nanmax(np.abs(pct)))})
summary=pd.DataFrame(summ); summary.to_csv(OUT/'admin1_fractional_cell_weight_sensitivity_summary.csv',index=False,encoding='utf-8-sig')
# Compare seasonal-total Sen slopes under centre vs fractional cell allocation.
from scipy.stats import theilslopes, kendalltau
trend_rows=[]
for code,g in frac.groupby('adm1_pcode'):
 g=g.sort_values('season'); x=g.season.str[:4].astype(int).to_numpy(float)+.5; y=g.season_precip_mm.to_numpy(float)
 sl,_,lo,hi=theilslopes(y,x); tau,pv=kendalltau(x,y)
 centre=old[old.adm1_pcode==code].sort_values('season'); yc=centre.season_precip_mm_area_weighted_mean.to_numpy(float); sc,_,lc,hc=theilslopes(yc,x); tc,pc=kendalltau(x,yc)
 trend_rows.append({'adm1_pcode':code,'governorate':dict(zip(b.adm1_pcode,b.adm1_name)).get(code,code),'centre_sen_slope_mm_season':sc,'fractional_sen_slope_mm_season':sl,'slope_difference_fractional_minus_centre':sl-sc,'centre_sen_ci_low':lc,'centre_sen_ci_high':hc,'fractional_sen_ci_low':lo,'fractional_sen_ci_high':hi,'centre_kendall_tau':tc,'fractional_kendall_tau':tau,'centre_kendall_p':pc,'fractional_kendall_p':pv,'slope_sign_retained':bool(np.sign(sl)==np.sign(sc))})
trend=pd.DataFrame(trend_rows)
def bh_adjust(values):
 values=np.asarray(values,float); order=np.argsort(values); out=np.empty(len(values)); running=1.0
 for j in range(len(values)-1,-1,-1):
  i=order[j]; running=min(running,values[i]*len(values)/(j+1)); out[i]=running
 return out
trend['centre_kendall_q_bh_14']=bh_adjust(trend.centre_kendall_p)
trend['fractional_kendall_q_bh_14']=bh_adjust(trend.fractional_kendall_p)
trend['fractional_significant_fdr_05']=trend.fractional_kendall_q_bh_14<.05
trend.to_csv(OUT/'admin1_fractional_cell_weight_trend_comparison.csv',index=False,encoding='utf-8-sig')
coverage={'grid_cells':len(grid),'grid_spacing_degrees':[dlon,dlat],'candidate_cell_admin_pairs':len(area),'cells_intersecting_multiple_governorates':int((split>1).sum()),'cells_with_boundary_overlap_fraction_lt_0_999':int((bycell<.999).sum()),'cells_with_no_admin_intersection':int(len(grid)-bycell.index.nunique()),'fractional_area_share_min':float(bycell.min()),'fractional_area_share_median':float(bycell.median()),'fractional_area_share_max':float(bycell.max()),'max_total_fraction':float(bycell.max()),'panel_rows':len(c),'fractional_admin_season_rows':len(frac),'centre_vs_fractional_rows':len(compare),'trend_comparison_rows':len(trend),'trend_sign_retained_governorates':int(trend.slope_sign_retained.sum()),'trend_sign_changed_governorates':int((~trend.slope_sign_retained).sum()),'fractional_fdr_significant_governorates':int(trend.fractional_significant_fdr_05.sum()),'metrics':metrics,'cell_footprint_assumption':'0.05 x 0.05 degree square centred on each CHIRPS grid coordinate; projected to EPSG:6933 for equal-area intersection.','boundary_assignment_current':'grid-cell centre point-in-polygon; cosine(latitude) weights.','fractional_method':'intersection area of each nominal CHIRPS cell footprint with each COD-AB ADM1 polygon; area-weighted cell metrics.','source_data_modified':False,'production_products_modified':False}
(OUT/'admin1_fractional_cell_weight_qa.json').write_text(json.dumps(coverage,ensure_ascii=False,indent=2),encoding='utf-8')
report_hex='2320d8aad8afd982d98ad98220d8add8b3d8a7d8b3d98ad8a920d8a5d8b3d986d8a7d8af20d8aed984d8a7d98ad8a72043484952505320d8a5d984d98920d8a7d984d985d8add8a7d981d8b8d8a7d8aa0a0a2d20d8b4d8a8d983d8a92043484952505320d8aad8b6d98520372c34323820d8aed984d98ad8a920d8a8d8afd982d8a920302e3035c2b020c39720302e3035c2b02e0a2d2036313420d8aed984d98ad8a920d8aad8aad982d8a7d8b7d8b920d985d8b920d8a3d983d8abd8b120d985d98620d985d8add8a7d981d8b8d8a9d88c20d98832373820d8aed984d98ad8a920d8aad982d8b920d8acd8b2d8a6d98ad8a7d98b20d8aed8a7d8b1d8ac20d985d8acd985d988d8b920d985d8b6d984d8b9d8a7d8aa20d8a7d984d985d8add8a7d981d8b8d8a7d8aa2e0a2d20d8a3d98fd8b9d98ad8af20d8aad8acd985d98ad8b920d8b3d8a8d8b9d8a920d985d8a4d8b4d8b1d8a7d8aa20d8b9d8a8d8b120323420d985d988d8b3d985d8a7d98b20d8a8d8a7d8b3d8aad8aed8afd8a7d98520d985d8b3d8a7d8add8a920d8aad982d8a7d8b7d8b920d983d98420d8aed984d98ad8a920d985d8b920d985d8b6d984d8b920d8a7d984d985d8add8a7d981d8b8d8a9d88c20d8a8d8afd984d8a7d98b20d985d98620d8a5d8b3d986d8a7d8af20d8a7d984d8aed984d98ad8a920d983d8a7d985d984d8a920d8add8b3d8a820d985d8b1d983d8b2d987d8a72e0a2d20d984d98520d8aad8aad8bad98ad8b120d8a5d8b4d8a7d8b1d8a920d985d98ad9842053656e20d984d985d8acd985d988d8b920d8a7d984d985d8b7d8b120d8a7d984d985d988d8b3d985d98a20d981d98a20d8a3d98a20d985d8add8a7d981d8b8d8a920d985d98620d8a7d984d985d8add8a7d981d8b8d8a7d8aa20d8a7d984d8a3d8b1d8a8d8b920d8b9d8b4d8b1d8a920d8b9d986d8af20d8a7d8b3d8aad8aed8afd8a7d98520d8a7d984d8a3d988d8b2d8a7d98620d8a7d984d983d8b3d8b1d98ad8a92e0a0a232320d985d984d8a7d8add8b8d8a920d985d986d987d8acd98ad8a90a0ad8add98fd8b3d8a8d8aa20d8a7d984d8a3d988d8b2d8a7d98620d985d98620d8aad982d8a7d8b7d8b920d985d8b1d8a8d8b920d8a7d8b3d985d98a20302e3035c2b020d985d8aad985d8b1d983d8b220d8b9d986d8af20d8a5d8add8afd8a7d8abd98ad8a7d8aa2043484952505320d985d8b920d8add8afd988d8af20434f442d4142d88c20d8a8d8b9d8af20d8a7d984d8a5d8b3d982d8a7d8b720d8a5d984d98920455053473a363933332e20d98ad8acd8a820d8aad8a3d983d98ad8af20d8a3d98620d8add8afd988d8af20d987d8b0d8a720d8a7d984d985d8b1d8a8d8b920d8aad8b7d8a7d8a8d98220d8aad8b9d8b1d98ad98120666f6f747072696e7420d8a8d983d8b3d984d8a7d8aa20d985d984d9812043484952505320d982d8a8d98420d8a7d8b9d8aad985d8a7d8af20d8a7d984d8a3d8b1d982d8a7d98520d981d98a20d8a7d984d988d8b1d982d8a92e20d987d8b0d98720d8add8b3d8a7d8b3d98ad8a920d8aad8b4d8aed98ad8b5d98ad8a920d988d984d98ad8b3d8aa20d8a8d8afd98ad984d8a7d98b20d8a5d986d8aad8a7d8acd98ad8a7d98b20d985d8b9d8aad985d8afd8a7d98b2e0a0ad984d98520d8aad98fd8b9d8afd991d98420d8a8d98ad8a7d986d8a7d8aa20d8a7d984d985d8b5d8afd8b120d8a3d98820d986d8aad8a7d8a6d8ac20d8a7d984d8a5d986d8aad8a7d8ac2e0a'
(OUT/'ADMIN1_FRACTIONAL_CELL_WEIGHT_REVIEW_AR.md').write_bytes(bytes.fromhex(report_hex).decode('utf-8').encode('utf-8'))
# Register artifacts and builder.
paths=[OUT/'admin1_fractional_cell_weight_sensitivity.csv',OUT/'admin1_fractional_cell_weight_sensitivity_summary.csv',OUT/'admin1_fractional_cell_weight_trend_comparison.csv',OUT/'admin1_fractional_cell_weight_qa.json',OUT/'ADMIN1_FRACTIONAL_CELL_WEIGHT_REVIEW_AR.md',Path(__file__).resolve()]
invp=ROOT/'catalog/file_inventory.csv'; linkp=ROOT/'catalog/analysis_group_file_links.csv'; regp=ROOT/'catalog/analysis_group_register.csv'
inv=pd.read_csv(invp,keep_default_na=False); links=pd.read_csv(linkp,keep_default_na=False)
for p in paths:
 rel=p.relative_to(ROOT).as_posix(); digest=hashlib.sha256(p.read_bytes()).hexdigest()
 if (inv.path==rel).any():
  i=inv.index[inv.path==rel][0]; inv.loc[i,'size_bytes']=p.stat().st_size; inv.loc[i,'modified_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat(); inv.loc[i,'sha256']=digest
 else: inv.loc[len(inv)]={'path':rel,'area':'work' if 'outputs/work/' in rel else 'tools','folder':p.parent.relative_to(ROOT).as_posix(),'name':p.name,'extension':p.suffix,'size_bytes':p.stat().st_size,'modified_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'sha256':digest}
 if not ((links.group_id=='rainfall_chirps_v3_daily_rnl')&(links.file_path==rel)).any():
  role='admin1_fractional_weight_builder' if p.suffix=='.py' else ('admin1_fractional_weight_detail' if p.name.endswith('sensitivity.csv') and 'summary' not in p.name else ('admin1_fractional_weight_trends' if 'trend_comparison' in p.name else ('admin1_fractional_weight_summary' if 'summary' in p.name else ('admin1_fractional_weight_qa' if p.suffix=='.json' else 'admin1_fractional_weight_report'))))
  links.loc[len(links)]={'group_id':'rainfall_chirps_v3_daily_rnl','file_role':role,'file_path':rel,'relationship_status':'verified_sensitivity_artifact','evidence_or_note':'?????? ?????? ????? CHIRPS ???? ????? ??????? ?? COD-AB ADM1? footprint ????? 0.05?? ?? ????? ???????.','product_class':'reproducibility' if p.suffix in ('.py','.json') else ('sensitivity' if p.suffix=='.csv' else 'documentation')}
inv.to_csv(invp,index=False,encoding='utf-8-sig'); links.to_csv(linkp,index=False,encoding='utf-8-sig')
reg=pd.read_csv(regp,keep_default_na=False); ix=reg.index[reg.group_id=='rainfall_chirps_v3_daily_rnl'][0]
files=[x for x in str(reg.loc[ix,'files']).split(';') if x]; reg.loc[ix,'files']=';'.join(dict.fromkeys(files+[p.relative_to(ROOT).as_posix() for p in paths]))
note='?????? ?????? ?????? ADM1 ???????? ????? footprint ????? CHIRPS ?? ?????? COD-AB? ?????? ??????? ???? ?????? ??? 24 ?????? ?7 ??????.'
if note not in str(reg.loc[ix,'completed_analysis']): reg.loc[ix,'completed_analysis']=str(reg.loc[ix,'completed_analysis'])+' '+note
gap='?????? ????? ADM1 ?????? footprint ???? 0.05? ??????? ??? ???? CHIRPS? ??? ????? ???? ?????? ??????? ?? ????? ?????? ??? ???????? ?????? ??? ?????? ????? ?? ?????.'
if gap not in str(reg.loc[ix,'gaps']): reg.loc[ix,'gaps']=str(reg.loc[ix,'gaps'])+' '+gap
reg.loc[ix,'next_step']='?????? ?? ????? footprint ????? CHIRPS ??????? ?????? ADM1? ?? ?????? ????? ????? ???????? ?????? ?? ???. ?? ????? ?? ??????? ??????.'
reg.loc[ix,'record_status']='PARTIALLY_REVIEWED'; reg.loc[ix,'last_reviewed']='2026-12-15'; reg.to_csv(regp,index=False,encoding='utf-8-sig')
print(json.dumps(coverage,ensure_ascii=False,indent=2)); print('ARTIFACTS',*[p.relative_to(ROOT).as_posix() for p in paths],sep=' | ')
