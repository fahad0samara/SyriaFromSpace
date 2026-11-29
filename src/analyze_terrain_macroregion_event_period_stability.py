from pathlib import Path
import pandas as pd, numpy as np
from scipy.stats import pearsonr, spearmanr
R=Path('outputs/reports'); d=pd.read_csv(R/'terrain_macroregion_three_product_15month_panel.csv')
periods={'2002-03 wet-season episode': [f'2002-{m:02d}' for m in range(10,13)]+[f'2003-{m:02d}' for m in range(1,5)],'December 2012 event':['2012-12'],'2018-19 wet-season episode':[f'2018-{m:02d}' for m in range(10,13)]+[f'2019-{m:02d}' for m in range(1,5)]}
d['event_period']=d.month.map({m:p for p,ms in periods.items() for m in ms})
assert d.event_period.notna().all() and d.groupby('event_period').month.nunique().to_dict()=={k:len(v) for k,v in periods.items()}
pairs=[('CHIRPS/IMERG','CHIRPS_mm','IMERG_mm'),('CHIRPS/MERRA-2','CHIRPS_mm','MERRA2_mm'),('IMERG/MERRA-2','IMERG_mm','MERRA2_mm')]
# Collapse months to one period median at each site before regional aggregation.
site=[]
for (period,reg,lon,lat),g in d.groupby(['event_period','macro_region','lon','lat']):
 row={'event_period':period,'macro_region':reg,'lon':lon,'lat':lat,'n_months':len(g)}
 for name,a,b in pairs:
  row[name+'_median_ratio']=np.nanmedian(g[a]/g[b].replace(0,np.nan))
  row[name+'_median_difference_mm']=np.nanmedian(g[a]-g[b])
 site.append(row)
s=pd.DataFrame(site); s.to_csv(R/'terrain_macroregion_three_product_event_period_site.csv',index=False)
summary=[]
for (period,reg),g in s.groupby(['event_period','macro_region']):
 for name,a,b in pairs:
  rc=name+'_median_ratio'; dc=name+'_median_difference_mm'
  summary.append({'event_period':period,'macro_region':reg,'n_sites':len(g),'n_months_in_period':int(g.n_months.max()),'pair':name,'median_of_site_period_median_ratios':g[rc].median(),'median_of_site_period_median_differences_mm':g[dc].median(),'share_sites_ratio_above_1':(g[rc]>1).mean()})
su=pd.DataFrame(summary); su.to_csv(R/'terrain_macroregion_three_product_event_period_summary.csv',index=False)
# Period-specific monthly spatial correlations, with explicit n and range.
monthly=[]
for (period,reg,month),g in d.groupby(['event_period','macro_region','month']):
 for name,a,b in pairs:
  x=g[a].to_numpy(); y=g[b].to_numpy(); ok=np.isfinite(x)&np.isfinite(y)
  monthly.append({'event_period':period,'macro_region':reg,'month':month,'pair':name,'n_sites':int(ok.sum()),'pearson_r':pearsonr(x[ok],y[ok]).statistic if ok.sum()>2 else np.nan,'spearman_rho':spearmanr(x[ok],y[ok]).statistic if ok.sum()>2 else np.nan})
m=pd.DataFrame(monthly); m.to_csv(R/'terrain_macroregion_three_product_event_period_monthly_correlations.csv',index=False)
# Consistency: same direction of site-level median ratios across all three periods.
cons=[]
for reg,g in s.groupby('macro_region'):
 for name,_,_ in pairs:
  z=g.groupby('event_period')[name+'_median_ratio'].median()
  vals=z.to_dict()
  cons.append({'macro_region':reg,'pair':name,**{f'ratio_{k}':v for k,v in vals.items()},'periods_ratio_above_1':sum(v>1 for v in vals.values()),'periods_total':len(vals),'direction_consistent_all_periods':len({v>1 for v in vals.values()})==1})
c=pd.DataFrame(cons); c.to_csv(R/'terrain_macroregion_three_product_event_period_consistency.csv',index=False)
print('PERIOD SUMMARY\n',su.to_string(index=False))
print('\nCONSISTENCY\n',c.to_string(index=False))
print('\nMONTHLY CORR RANGE/MEDIAN\n',m.groupby(['event_period','macro_region','pair']).pearson_r.agg(['median','min','max']).to_string())
