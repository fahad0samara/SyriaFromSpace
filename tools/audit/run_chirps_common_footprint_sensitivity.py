from pathlib import Path
import sys,json,time
import numpy as np,pandas as pd
from scipy.stats import spearmanr, wilcoxon
sys.path.insert(0,str(Path.cwd()/'src'))
from analyze_chirps_v3_rnl_event_spatial_ndvi import partial_rank_association, METRICS
oldp=Path('outputs/reports/chirps_v3_rnl_daily_events/spatial_cellwise_temporal_ndvi_correlations.csv')
newdir=Path('outputs/work/chirps_v3_rnl_rebuild_20261215')
out=newdir/'common_footprint_sensitivity_20261215'; out.mkdir(parents=True,exist_ok=True)
old=pd.read_csv(oldp); new=pd.read_csv(newdir/'spatial_cellwise_temporal_ndvi_correlations.csv')
oldids=set(old.cell_id.astype(int)); newids=set(new.cell_id.astype(int)); common=oldids&newids
only_old=oldids-newids; only_new=newids-oldids
if len(common)<7000: raise RuntimeError(f'Unexpected common support: {len(common)}')
a=old[old.cell_id.isin(common)].copy(); b=new[new.cell_id.isin(common)].copy()
paired=a.merge(b,on='cell_id',suffixes=('_historic','_codab'),validate='one_to_one')
# Confirm coordinates are identical for matched CHIRPS grid cells.
coord_delta=max(float((paired.longitude_historic-paired.longitude_codab).abs().max()),float((paired.latitude_historic-paired.latitude_codab).abs().max()))
metrics=['wetday_spearman','wetday_partial_precip_rank','dryspell_spearman','dryspell_partial_precip_rank']
rows=[]
for m in metrics:
 q=paired.set_index('cell_id')[[m+'_historic',m+'_codab']].dropna(); x=q[m+'_historic']; y=q[m+'_codab']
 ok=x.notna()&y.notna(); x=x[ok]; y=y[ok]
 rho=float(spearmanr(x,y).statistic) if len(x)>2 else float('nan')
 diff=y.to_numpy()-x.to_numpy()
 try: p=float(wilcoxon(diff).pvalue) if np.any(diff!=0) else 1.0
 except Exception: p=float('nan')
 rows.append({'metric':m,'matched_cells':len(x),'historic_median':float(x.median()),'codab_median':float(y.median()),'median_paired_change_codab_minus_historic':float(np.median(diff)),'mean_paired_change':float(np.mean(diff)),'same_sign_pct':float((np.sign(x.to_numpy())==np.sign(y.to_numpy())).mean()*100),'paired_cell_spearman_r':rho,'wilcoxon_p_descriptive':p})
pd.DataFrame(rows).to_csv(out/'paired_cellwise_historic_vs_codab.csv',index=False,float_format='%.8f')
# New COD-AB panel: full footprint vs historical common-cell footprint.
panel=pd.read_csv(newdir/'spatial_rainfall_ndvi_cell_panel.csv')
panel=panel[(panel.configuration=='t1_consecutive')&(panel.class_code==0)&panel.mean_ndvi.notna()].copy()
full_cells=panel.cell_id.nunique(); panel_common=panel[panel.cell_id.isin(common)].copy()
res=[]; t=time.time()
for label,z in [('codab_full_support',panel),('codab_common_historic_support',panel_common)]:
 for metric in METRICS:
  raw=partial_rank_association(z,metric,'mean_ndvi',control_precip=False)
  adj=partial_rank_association(z,metric,'mean_ndvi',control_precip=True)
  res.append({'sample':label,'metric':metric,'cell_season_pairs':len(z),'unique_cells':z.cell_id.nunique(),'seasons':z.season.nunique(),'partial_rank_rho_two_way_fe':raw,'partial_rank_rho_controlling_season_precip':adj})
 print('SENSITIVITY_DONE',label,'rows',len(z),'elapsed',round(time.time()-t,1),flush=True)
pd.DataFrame(res).to_csv(out/'codab_full_vs_common_support_fixed_effects.csv',index=False,float_format='%.8f')
summary={'status':'COMPLETED_ISOLATED_SENSITIVITY','historic_cell_count':len(oldids),'codab_cell_count':len(newids),'common_cell_count':len(common),'historic_only_cell_count':len(only_old),'codab_only_cell_count':len(only_new),'common_share_of_historic_pct':len(common)/len(oldids)*100,'common_share_of_codab_pct':len(common)/len(newids)*100,'max_coordinate_difference_degrees':coord_delta,'historic_cells_missing_in_codab':sorted(only_old),'codab_cells_not_in_historic':sorted(only_new),'paired_cellwise_metrics':rows,'new_codab_panel_full_cells':full_cells,'new_codab_panel_common_cells':panel_common.cell_id.nunique(),'new_codab_panel_full_pairs':int(len(panel)),'new_codab_panel_common_pairs':int(len(panel_common)),'method':'Paired comparison of per-cell 24-season correlations on identical CHIRPS cell IDs; new-panel two-way fixed-effect partial-rank associations rerun on full and historic-common footprints. Historic cell-season panel is not present locally, so no direct historic fixed-effect rerun is claimed.','limitations':['Cellwise correlations are spatially dependent and descriptive; Wilcoxon p-values are not spatially adjusted.','Common-cell analysis tests support sensitivity, not MODIS raster pixel equivalence.','Historic cellwise correlation file is the archived comparison product; its source rasters are not available for pixel-level recomputation in this step.','No causal interpretation.'],'production_outputs_modified':False}
(out/'common_footprint_sensitivity.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in summary.items() if k not in ['historic_cells_missing_in_codab','codab_cells_not_in_historic','paired_cellwise_metrics']},ensure_ascii=False,indent=2))
print('\nPAIRED');print(pd.DataFrame(rows).to_string(index=False))
print('\nFE');print(pd.DataFrame(res).to_string(index=False))
