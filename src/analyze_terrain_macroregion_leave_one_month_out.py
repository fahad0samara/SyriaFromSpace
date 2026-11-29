from pathlib import Path
import pandas as pd, numpy as np
R=Path('outputs/reports'); d=pd.read_csv(R/'terrain_macroregion_three_product_15month_panel.csv')
periods={'2002-03 wet-season episode':[f'2002-{m:02d}' for m in range(10,13)]+[f'2003-{m:02d}' for m in range(1,5)],'December 2012 event':['2012-12'],'2018-19 wet-season episode':[f'2018-{m:02d}' for m in range(10,13)]+[f'2019-{m:02d}' for m in range(1,5)]}
d['event_period']=d.month.map({m:p for p,ms in periods.items() for m in ms})
pairs=[('CHIRPS/IMERG','CHIRPS_mm','IMERG_mm'),('CHIRPS/MERRA-2','CHIRPS_mm','MERRA2_mm'),('IMERG/MERRA-2','IMERG_mm','MERRA2_mm')]
rows=[]
for period,months in periods.items():
 if len(months)<2: continue
 for reg,g in d[d.event_period==period].groupby('macro_region'):
  for name,a,b in pairs:
   full=[]
   for (lon,lat),site in g.groupby(['lon','lat']):
    full.append(np.nanmedian(site[a]/site[b].replace(0,np.nan)))
   full_med=np.nanmedian(full)
   for omitted in months:
    reduced=[]
    for (lon,lat),site in g[g.month!=omitted].groupby(['lon','lat']):
     reduced.append(np.nanmedian(site[a]/site[b].replace(0,np.nan)))
    val=np.nanmedian(reduced)
    rows.append({'event_period':period,'macro_region':reg,'pair':name,'omitted_month':omitted,'n_months_retained':len(months)-1,'full_period_ratio':full_med,'leave_one_month_out_ratio':val,'change_from_full':val-full_med,'direction_above_1':val>1})
jack=pd.DataFrame(rows); jack.to_csv(R/'terrain_macroregion_event_period_leave_one_month_out.csv',index=False)
summ=[]
for (period,reg,pair),g in jack.groupby(['event_period','macro_region','pair']):
 vals=g.leave_one_month_out_ratio
 summ.append({'event_period':period,'macro_region':reg,'pair':pair,'full_period_ratio':g.full_period_ratio.iloc[0],'leave_one_month_out_min':vals.min(),'leave_one_month_out_max':vals.max(),'leave_one_month_out_median':vals.median(),'min_months_above_1':int(g.direction_above_1.sum()),'n_omissions':len(g),'direction_stable_all_omissions':bool(g.direction_above_1.all() or (~g.direction_above_1).all())})
s=pd.DataFrame(summ); s.to_csv(R/'terrain_macroregion_event_period_leave_one_month_out_summary.csv',index=False)
print(s.to_string(index=False))
