import pandas as pd,numpy as np
from scipy.stats import pearsonr,spearmanr
p='outputs/reports/chirps_nasa_power_merra2_point_month_comparison.csv'; d=pd.read_csv(p)
selected=set(pd.read_csv('outputs/reports/chirps_imerg_monthly_group_summary_full_syria.csv').month.astype(str))
d['period']=np.where(d.month.isin(selected),'selected_extreme_periods','other_153_months')
# continuous point-level climatology and quantile strata
pt=d.groupby(['lon','lat']).agg(chirps_median=('chirps_mm','median'),power_median=('power_precip_mm','median'),chirps_mean=('chirps_mm','mean'),power_mean=('power_precip_mm','mean'),ratio_median=('ratio','median'),extreme_months=('chirps_mm',lambda x:int((x>=500).sum()))).reset_index()
pt['chirps_median_rank']=pt.chirps_median.rank(method='first',ascending=False)
cut=int(np.ceil(len(pt)*.2)); pt['top_chirps20pct']=pt.chirps_median_rank<=cut
pt.to_csv('outputs/reports/chirps_nasa_power_merra2_point_climatology.csv',index=False)
print('PERIOD\n',d.groupby('period').agg(n=('chirps_mm','size'),chirps_median=('chirps_mm','median'),power_median=('power_precip_mm','median'),ratio_median=('ratio','median'),diff_median=('difference_mm','median'),positive_share=('difference_mm',lambda x:(x>0).mean())).to_string(),flush=True)
print('POINT CLIMATOLOGY GROUP\n',pt.groupby('top_chirps20pct').agg(points=('lon','size'),chirps_median=('chirps_median','median'),power_median=('power_median','median'),ratio_median=('ratio_median','median'),mean_chirps=('chirps_mean','mean'),mean_power=('power_mean','mean')).to_string(),flush=True)
# monthly paired comparisons and correlation distribution
m=[]
for month,g in d.groupby('month'):
    ok=g[['chirps_mm','power_precip_mm']].dropna()
    if len(ok)<10: continue
    m.append({'month':month,'n_points':len(ok),'pearson_r':ok.chirps_mm.corr(ok.power_precip_mm),'spearman_r':ok.chirps_mm.corr(ok.power_precip_mm,method='spearman'),'median_ratio':g.ratio.median(),'median_difference_mm':g.difference_mm.median(),'positive_difference_share':(g.difference_mm>0).mean(),'selected_extreme_period':month in selected})
md=pd.DataFrame(m); md.to_csv('outputs/reports/chirps_nasa_power_merra2_monthly_metrics.csv',index=False)
print('MONTHLY MEDIANS',md[['pearson_r','spearman_r','median_ratio','median_difference_mm']].median().to_dict(),'n months',len(md),'median monthly Pearson selected',md[md.selected_extreme_period].pearson_r.median(),'other',md[~md.selected_extreme_period].pearson_r.median(),flush=True)
print('monthly positive median diff share',float((md.median_difference_mm>0).mean()),'ratio >1 share',float((md.median_ratio>1).mean()),flush=True)
