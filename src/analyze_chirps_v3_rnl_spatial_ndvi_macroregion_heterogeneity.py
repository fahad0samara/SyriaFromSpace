"""Equal-governorate macroregional synthesis of cellwise rainfall-event/NDVI correlations.
Bootstrap unit: governorate (not grid cell), preserving regional group definitions.
"""
from pathlib import Path
import numpy as np,pandas as pd,geopandas as gpd,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'outputs/reports/chirps_v3_rnl_daily_events'
IN=OUT/'spatial_cellwise_temporal_ndvi_correlations.csv'; ADM=ROOT/'data/external/hdx_cod_ab_syr/syr_admin1.geojson'
SEED=20261201; B=5000
MACRO={'North/northeast':['Aleppo','Al-Hasakeh','Ar-Raqqa','Deir-ez-Zor'],'West/coastal/upland':['Lattakia','Tartous','Idleb','Hama','Homs'],'South/Damascus':['As-Sweida',"Dar'a",'Quneitra','Damascus','Rural Damascus']}
FIELDS={'wetday_spearman':'Wet-day frequency · raw','wetday_partial_precip_rank':'Wet-day frequency · precipitation-adjusted','dryspell_spearman':'Longest dry spell · raw','dryspell_partial_precip_rank':'Longest dry spell · precipitation-adjusted'}
def main():
 d=pd.read_csv(IN); mapping={g:r for r,gs in MACRO.items() for g in gs};
 adm=gpd.read_file(ADM)[['adm1_name','geometry']].rename(columns={'adm1_name':'governorate'})
 # normalize official names to analysis labels
 rename={'Al-Hasakeh':'Al-Hasakeh','Ar-Raqqa':'Ar-Raqqa','Deir-ez-Zor':'Deir-ez-Zor','As-Sweida':'As-Sweida','Dar’a':"Dar'a",'Dar\'a':"Dar'a",'Idleb':'Idleb','Lattakia':'Lattakia','Tartous':'Tartous','Rural Damascus':'Rural Damascus'}
 adm['governorate']=adm.governorate.replace(rename)
 gov=[]
 # Governorate assignment for grid cells is stored in the spatial cell lookup.
 lookup=OUT/'cell_governorate_lookup.csv'; lk=pd.read_csv(lookup)
 # accept source column spelling based on existing lookup schema
 if 'cell_id' not in lk or 'adm1_name' not in lk: raise ValueError(f'Unexpected lookup schema: {lk.columns.tolist()}')
 d=d.merge(lk[['cell_id','adm1_name']].rename(columns={'adm1_name':'governorate'}),on='cell_id',validate='one_to_one');d['macroregion']=d.governorate.map(mapping)
 if d.macroregion.isna().any(): raise ValueError('Unmapped governorates: '+str(d.loc[d.macroregion.isna(),'governorate'].unique()))
 for (region,name),g in d.groupby(['macroregion','governorate']):
  row={'macroregion':region,'governorate':name,'cells':len(g)}
  for f in FIELDS: row[f+'_median']=g[f].median(); row[f+'_positive_pct']=100*(g[f]>0).mean()
  gov.append(row)
 gd=pd.DataFrame(gov);gd.to_csv(OUT/'spatial_ndvi_governorate_heterogeneity.csv',index=False)
 rng=np.random.default_rng(SEED); summaries=[]
 for region,g in gd.groupby('macroregion',sort=False):
  for f,label in FIELDS.items():
   x=g[f+'_median'].to_numpy(); boot=np.median(rng.choice(x,size=(B,len(x)),replace=True),axis=1)
   summaries.append({'macroregion':region,'metric':f,'metric_label':label,'governorates':len(x),'cells_total':int(g.cells.sum()),'equal_governorate_median':float(np.median(x)),'governorate_median_min':float(x.min()),'governorate_median_max':float(x.max()),'bootstrap_2p5':float(np.quantile(boot,.025)),'bootstrap_97p5':float(np.quantile(boot,.975)),'positive_governorates':int((x>0).sum()),'negative_governorates':int((x<0).sum()),'positive_cell_share_macro_pct':float(np.average(g[f+'_positive_pct'],weights=g.cells)),'bootstrap_unit':'governorate','bootstrap_replicates':B})
 sd=pd.DataFrame(summaries);sd.to_csv(OUT/'spatial_ndvi_macroregion_heterogeneity.csv',index=False)
 # Sensitivity: exclude governorates represented by fewer than 30 matched cells.
 sens=[]
 for region,g in gd[gd.cells>=30].groupby('macroregion',sort=False):
  for f,label in FIELDS.items():
   x=g[f+'_median'].to_numpy(); boot=np.median(rng.choice(x,size=(B,len(x)),replace=True),axis=1)
   sens.append({'macroregion':region,'metric':f,'metric_label':label,'minimum_cells_per_governorate':30,'governorates':len(x),'equal_governorate_median':float(np.median(x)),'bootstrap_2p5':float(np.quantile(boot,.025)),'bootstrap_97p5':float(np.quantile(boot,.975)),'positive_governorates':int((x>0).sum()),'negative_governorates':int((x<0).sum())})
 pd.DataFrame(sens).to_csv(OUT/'spatial_ndvi_macroregion_heterogeneity_min30cells.csv',index=False)
 # Figure: four maps, same diverging scale per field; governorate median is unit of comparison.
 fig,axs=plt.subplots(2,2,figsize=(13,11),dpi=200); geo=adm.merge(gd,on='governorate',how='left');
 # match boundary spellings where necessary, then assert complete mapped set
 if geo[FIELDS.keys().__iter__().__next__()+'_median'].notna().sum()<10:
  print('Boundary names:',adm.governorate.tolist());print('Summary names:',gd.governorate.tolist())
 for ax,(f,label) in zip(axs.flat,FIELDS.items()):
  col=f+'_median'; vals=gd[col].abs().max(); geo.plot(column=col,ax=ax,cmap='RdBu_r',vmin=-vals,vmax=vals,edgecolor='#333333',linewidth=.45,legend=True,missing_kwds={'color':'#eeeeee','label':'No data'},legend_kwds={'shrink':.68,'label':'Governorate median Spearman rho'})
  ax.set_title(label,fontsize=10,weight='bold');ax.set_axis_off()
  for _,r in geo.iterrows():
   if r.geometry is not None and not r.geometry.is_empty:
    pt=r.geometry.representative_point(); ax.text(pt.x,pt.y,str(int(r.cells)) if pd.notna(r.cells) else '',ha='center',va='center',fontsize=5,color='black')
 fig.suptitle('Geographic heterogeneity in cellwise winter rainfall–NDVI associations',fontsize=14,weight='bold')
 fig.text(.5,.015,'Each governorate contributes one median across its matched 0.05° cells. Labels show matched cell counts. Macroregions are analytical groupings, not official physiographic regions.',ha='center',fontsize=8)
 fig.tight_layout(rect=[0,.035,1,.96]);fig.savefig(ROOT/'web/chirps-v3-rnl-spatial-ndvi-governorate-heterogeneity.png',bbox_inches='tight');plt.close(fig)
 print('\nMACROREGION SUMMARY\n',sd.to_string(index=False,float_format=lambda x:f'{x:.3f}'))
 print('\nGOVERNORATE COUNTS\n',gd[['macroregion','governorate','cells']].to_string(index=False))
if __name__=='__main__':main()
