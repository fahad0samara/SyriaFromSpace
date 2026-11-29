from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import pearsonr, spearmanr

ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'outputs/reports'; R.mkdir(exist_ok=True)
base=pd.read_csv(R/'chirps_imerg_merra2_three_product_point_month.csv')
interp=pd.read_csv(R/'chirps_imerg_merra2_imerg_interpolation_sensitivity.csv')
regions=pd.read_csv(R/'terrain_precipitation_region_site_assignments.csv')[['lon','lat','macro_region','adm1_name']]
keys=['lon','lat']
base=base.merge(regions,on=keys,how='left',validate='many_to_one')
assert len(base)==1140 and base.macro_region.notna().all() and base.groupby(['lon','lat']).macro_region.nunique().max()==1
assert base.groupby(['lon','lat']).size().eq(15).all()
base['CHIRPS_IMERG_ratio']=base.CHIRPS_mm/base.IMERG_mm.replace(0,np.nan)
base['CHIRPS_MERRA2_ratio']=base.CHIRPS_mm/base.MERRA2_mm.replace(0,np.nan)
base['IMERG_MERRA2_ratio']=base.IMERG_mm/base.MERRA2_mm.replace(0,np.nan)
base['CHIRPS_IMERG_diff_mm']=base.CHIRPS_mm-base.IMERG_mm
base['CHIRPS_MERRA2_diff_mm']=base.CHIRPS_mm-base.MERRA2_mm
base['IMERG_MERRA2_diff_mm']=base.IMERG_mm-base.MERRA2_mm
base.to_csv(R/'terrain_macroregion_three_product_15month_panel.csv',index=False)

pairs=[('CHIRPS','IMERG','CHIRPS_mm','IMERG_mm'),('CHIRPS','MERRA-2','CHIRPS_mm','MERRA2_mm'),('IMERG','MERRA-2','IMERG_mm','MERRA2_mm')]
site_rows=[]
for (lon,lat,reg),g in base.groupby(['lon','lat','macro_region']):
 row={'lon':lon,'lat':lat,'macro_region':reg,'n_months':len(g)}
 for a,b,ca,cb in pairs:
  ratio=(g[ca]/g[cb].replace(0,np.nan)).replace([np.inf,-np.inf],np.nan)
  diff=g[ca]-g[cb]
  row[f'{a}_to_{b}_median_monthly_ratio']=ratio.median()
  row[f'{a}_minus_{b}_median_monthly_difference_mm']=diff.median()
 site_rows.append(row)
site=pd.DataFrame(site_rows); site.to_csv(R/'terrain_macroregion_three_product_site_summary.csv',index=False)

summary=[]
for reg,g in site.groupby('macro_region'):
 for a,b,ca,cb in pairs:
  rc=f'{a}_to_{b}_median_monthly_ratio'; dc=f'{a}_minus_{b}_median_monthly_difference_mm'
  summary.append({'macro_region':reg,'n_sites':len(g),'pair':f'{a}/{b}','median_of_site_median_monthly_ratios':g[rc].median(),'median_of_site_median_monthly_differences_mm':g[dc].median(),'share_sites_median_ratio_above_1':(g[rc]>1).mean()})
pd.DataFrame(summary).to_csv(R/'terrain_macroregion_three_product_summary.csv',index=False)

monthly=[]
for (reg,month),g in base.groupby(['macro_region','month']):
 for a,b,ca,cb in pairs:
  x=g[ca].to_numpy(); y=g[cb].to_numpy(); ok=np.isfinite(x)&np.isfinite(y)
  monthly.append({'macro_region':reg,'month':month,'pair':f'{a}/{b}','n_sites':int(ok.sum()),'pearson_r':pearsonr(x[ok],y[ok]).statistic if ok.sum()>2 else np.nan,'spearman_rho':spearmanr(x[ok],y[ok]).statistic if ok.sum()>2 else np.nan,'median_ratio':np.median(x[ok]/np.where(y[ok]==0,np.nan,y[ok])),'median_difference_mm':np.median(x[ok]-y[ok])})
pd.DataFrame(monthly).to_csv(R/'terrain_macroregion_three_product_monthly_metrics.csv',index=False)

# Repeat the CHIRPS/IMERG regional contrast for three explicitly distinct IMERG sampling schemes.
interp=interp.merge(regions,on=keys,how='left',validate='many_to_one')
variants={'nearest_lattice':'imerg_nearest_lattice_mm','bilinear_lattice':'imerg_bilinear_lattice_mm','nearest_chirps_cell':'imerg_nearest_chirps_cell_mm'}
sens=[]
for reg,g in interp.groupby('macro_region'):
 for name,col in variants.items():
  per_site=[]
  for (lon,lat),s in g.groupby(keys):
   rr=s.chirps_mm/s[col].replace(0,np.nan)
   per_site.append({'lon':lon,'lat':lat,'ratio':rr.median(),'difference':(s.chirps_mm-s[col]).median()})
  z=pd.DataFrame(per_site)
  sens.append({'macro_region':reg,'imerg_sampling':name,'n_sites':len(z),'median_of_site_median_monthly_ratios':z.ratio.median(),'median_of_site_median_monthly_differences_mm':z.difference.median(),'share_sites_median_ratio_above_1':(z.ratio>1).mean()})
pd.DataFrame(sens).to_csv(R/'terrain_macroregion_imerg_interpolation_sensitivity.csv',index=False)

# Spatial block bootstrap on one 15-month median ratio per site; sensitivity intervals, not population CIs.
rng=np.random.default_rng(20261129); blocks=[]
for reg,g in site.groupby('macro_region'):
 for pair in ['CHIRPS/IMERG','CHIRPS/MERRA-2','IMERG/MERRA-2']:
  col=pair.replace('/','_to_')+'_median_monthly_ratio'
  z=g[['lon','lat',col]].dropna().copy(); z['bx']=np.floor((z.lon-35.0)/1.0).astype(int); z['by']=np.floor((z.lat-32.0)/1.0).astype(int); z['block']=z.bx.astype(str)+'_'+z.by.astype(str)
  groups=[v[col].to_numpy() for _,v in z.groupby('block')]; n=len(groups)
  draws=np.empty(10000)
  for i in range(len(draws)):
   sampled=rng.integers(0,n,n); vals=np.concatenate([groups[j] for j in sampled]); draws[i]=np.median(vals)
  blocks.append({'macro_region':reg,'pair':pair,'block_width_deg':1.0,'n_sites':len(z),'n_spatial_blocks':n,'observed_median':z[col].median(),'bootstrap_2_5pct':np.quantile(draws,.025),'bootstrap_median':np.median(draws),'bootstrap_97_5pct':np.quantile(draws,.975),'replicates':len(draws),'seed':20261129,'method':'resample occupied 1-degree blocks; retain all sites in each sampled block; one site-level median across 15 selected months'})
pd.DataFrame(blocks).to_csv(R/'terrain_macroregion_three_product_spatial_block_sensitivity.csv',index=False)

print('PANEL',len(base),'sites',base[['lon','lat']].drop_duplicates().shape[0],'months',base.month.nunique())
print('\nREGIONAL SUMMARY\n',pd.DataFrame(summary).to_string(index=False))
print('\nINTERPOLATION\n',pd.DataFrame(sens).to_string(index=False))
print('\nBLOCKS\n',pd.DataFrame(blocks).to_string(index=False))
print('\nMONTHLY CORRELATION MEDIANS\n',pd.DataFrame(monthly).groupby(['macro_region','pair']).agg(median_r=('pearson_r','median'),min_r=('pearson_r','min'),max_r=('pearson_r','max')).to_string())

