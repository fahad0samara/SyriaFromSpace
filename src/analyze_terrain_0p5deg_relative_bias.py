from pathlib import Path
import numpy as np,pandas as pd
from scipy.stats import spearmanr,rankdata
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
ROOT=Path(__file__).resolve().parents[1]; R=ROOT/'outputs'/'reports'; F=ROOT/'outputs'/'figures'
loc=pd.read_csv(R/'chirps_merra2_location_median_by_elevation.csv')[['lon','lat','median_ratio','median_difference_mm','median_chirps_mm','median_merra2_mm']]
loc['mean_precip_median_mm']=(loc.median_chirps_mm+loc.median_merra2_mm)/2
loc['relative_difference_pct']=100*(loc.median_chirps_mm-loc.median_merra2_mm)/loc.mean_precip_median_mm
loc['ratio_of_medians']=loc.median_chirps_mm/loc.median_merra2_mm
metrics=['slope_median_deg','slope_p90_deg','tri_median_m','tri_p90_m','elevation_relief_p90_p10_m']
rows=[]; quartiles=[]
for product in ['copernicus','nasadem']:
    d=pd.read_csv(R/f'terrain_0p5deg_cell_syria_{product}.csv').merge(loc,on=['lon','lat'],validate='one_to_one')
    if len(d)!=76: raise RuntimeError(f'{product}: expected 76 sites')
    for metric in metrics:
        for response in ['median_ratio','ratio_of_medians','relative_difference_pct','median_difference_mm','mean_precip_median_mm']:
            rho=spearmanr(d[metric],d[response]).statistic
            partial=np.nan
            if response=='median_difference_mm':
                rx=rankdata(d[metric]); ry=rankdata(d[response]); rz=rankdata(d.mean_precip_median_mm)
                design=np.column_stack([np.ones(len(d)),rz])
                ex=rx-design@np.linalg.lstsq(design,rx,rcond=None)[0]
                ey=ry-design@np.linalg.lstsq(design,ry,rcond=None)[0]
                partial=float(np.corrcoef(ex,ey)[0,1])
            rows.append({'dem_product':product,'terrain_metric':metric,'response':response,'n_locations':len(d),'spearman_rho':rho,'partial_spearman_control_mean_precip':partial})
    d['slope_quartile']=pd.qcut(d.slope_median_deg,4,labels=['Q1_low','Q2','Q3','Q4_high'])
    for group,g in d.groupby('slope_quartile',observed=True):
        quartiles.append({'dem_product':product,'slope_quartile':str(group),'n_locations':len(g),'median_slope_deg':g.slope_median_deg.median(),'median_ratio_of_medians':g.ratio_of_medians.median(),'median_of_seasonal_ratios':g.median_ratio.median(),'median_relative_difference_pct':g.relative_difference_pct.median(),'median_mean_precip_mm':g.mean_precip_median_mm.median(),'median_absolute_difference_mm':g.median_difference_mm.median()})
summary=pd.DataFrame(rows); summary.to_csv(R/'terrain_0p5deg_cell_relative_bias_partial_associations.csv',index=False)
q=pd.DataFrame(quartiles); q.to_csv(R/'terrain_0p5deg_cell_slope_quartiles.csv',index=False)
# Scatter shows both DEM summaries and the ratio of long-run median seasonal totals.
fig,ax=plt.subplots(figsize=(8.2,5.6))
for product,label in [('copernicus','Copernicus DEM GLO-30'),('nasadem','NASADEM')]:
    d=pd.read_csv(R/f'terrain_0p5deg_cell_syria_{product}.csv').merge(loc,on=['lon','lat'])
    ax.scatter(d.slope_median_deg,d.ratio_of_medians,s=36,alpha=.72,label=label)
ax.axhline(1,linestyle='--',linewidth=1); ax.set_xlabel('Median slope in Syria-clipped 0.5° footprint (degrees; 250 m DEM)')
ax.set_ylabel('Median CHIRPS seasonal total / median MERRA-2 seasonal total')
ax.set_title('Relative precipitation-product difference versus cell-scale slope (76 sites)')
ax.legend(frameon=False); ax.grid(alpha=.2); fig.tight_layout(); fig.savefig(F/'terrain_0p5deg_cell_relative_bias_vs_slope.png',dpi=300); plt.close(fig)
print('PARTIAL ASSOCIATIONS\n',summary[(summary.terrain_metric=='slope_median_deg')].to_string(index=False))
print('SLOPE QUARTILES\n',q[q.dem_product=='copernicus'].to_string(index=False))
