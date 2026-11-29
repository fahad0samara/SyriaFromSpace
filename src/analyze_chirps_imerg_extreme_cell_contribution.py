from pathlib import Path
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'outputs/reports'
PERIODS={
 '2002-03 wet-season episode':['2002-10','2002-11','2002-12','2003-01','2003-02','2003-03','2003-04'],
 'December 2012 event':['2012-12'],
 '2018-19 wet-season episode':['2018-10','2018-11','2018-12','2019-01','2019-02','2019-03','2019-04']}

def main():
    d=pd.read_csv(R/'chirps_imerg_spatial_comparison_15months_full_syria.csv')
    cells=pd.read_csv(R/'chirps_imerg_full_syria_regional_cell_summary.csv')[['lon','lat','macro_region','area_weight_coslat']]
    d=d.merge(cells,on=['lon','lat'],how='left',validate='many_to_one')
    if d.macro_region.isna().any(): raise RuntimeError('Unassigned grid cells')
    d['event_period']=d.month.map({m:p for p,months in PERIODS.items() for m in months})
    d['ever_chirps_ge500']=d.ever_chirps_ge500.astype(bool)
    rows=[]
    for (period,region,flag),g in d.groupby(['event_period','macro_region','ever_chirps_ge500'],sort=False):
        w=g.area_weight_coslat.to_numpy(); c=g.chirps_mm.to_numpy(); i=g.imerg_mm.to_numpy()
        rows.append({'event_period':period,'macro_region':region,'ever_ge500_full168m':flag,'n_cells':g[['lon','lat']].drop_duplicates().shape[0],'n_cell_months':len(g),'median_cell_month_ratio':(g.chirps_mm/g.imerg_mm.replace(0,np.nan)).median(),'median_cell_month_difference_mm':(g.chirps_mm-g.imerg_mm).median(),'ratio_of_area_weighted_mean_precip':np.average(c,weights=w)/np.average(i,weights=w),'chirps_area_weighted_total':float(np.sum(c*w)),'imerg_area_weighted_total':float(np.sum(i*w))})
    out=pd.DataFrame(rows)
    for col in ['chirps_area_weighted_total','imerg_area_weighted_total']:
        out[col.replace('_total','_fraction_of_region_total')]=out[col]/out.groupby(['event_period','macro_region'])[col].transform('sum')
    out.to_csv(R/'chirps_imerg_full_syria_extreme_cell_contribution.csv',index=False)
    print(out.to_string(index=False))
if __name__=='__main__': main()
