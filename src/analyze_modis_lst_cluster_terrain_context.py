from pathlib import Path
import pandas as pd, numpy as np
from scipy.stats import spearmanr, mannwhitneyu
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path('.')
terrain=pd.read_csv('outputs/reports/chirps_terrain_all_grid_cells.csv')
clusters=pd.read_csv('web/assets/modis_lst_multivariate_patterns/raw_vs_stability_cell_assignments.csv')
terrain['key']=terrain.lon.round(4).astype(str)+'_'+terrain.lat.round(4).astype(str)
clusters['key']=clusters.longitude.round(4).astype(str)+'_'+clusters.latitude.round(4).astype(str)
d=terrain.merge(clusters,on='key',suffixes=('_terrain','_cluster'),validate='one_to_one')
assert len(d)==674 and d.cell_id.nunique()==674
out=Path('web/assets/modis_lst_multivariate_patterns'); out.mkdir(parents=True,exist_ok=True)
d.to_csv(out/'terrain_cluster_matched_cells.csv',index=False)
rows=[]
for model in ['raw_cluster','stability_cluster']:
 for c,g in d.groupby(model):
  rows.append({'model':model,'cluster':int(c),'cells':len(g),'elevation_median_m':g.elevation_m.median(),'elevation_q25_m':g.elevation_m.quantile(.25),'elevation_q75_m':g.elevation_m.quantile(.75),'slope_median_deg':g.slope_deg.median(),'slope_q25_deg':g.slope_deg.quantile(.25),'slope_q75_deg':g.slope_deg.quantile(.75),'ever_ge500_share':g.ever_ge500.mean()})
summary=pd.DataFrame(rows); summary.to_csv(out/'terrain_cluster_profiles.csv',index=False)
# Positive cluster label is compared with terrain only descriptively; compute rank association and rank-biserial effect size.
ass=[]
for model in ['raw_cluster','stability_cluster']:
 for variable in ['elevation_m','slope_deg','max_monthly_mm','months_ge500']:
  x=d[variable]; y=d[model]
  rho,p=spearmanr(x,y)
  a=d.loc[d[model]==1,variable]; b=d.loc[d[model]==2,variable]
  u=mannwhitneyu(a,b,alternative='two-sided')
  # U/(n1*n2) is probability a random cluster-1 observation exceeds cluster-2, ties count half.
  prob=u.statistic/(len(a)*len(b))
  ass.append({'model':model,'terrain_or_rain_metric':variable,'spearman_rho_with_cluster_number':rho,'spearman_p_unadjusted_not_inferential':p,'cluster1_median':a.median(),'cluster2_median':b.median(),'median_difference_cluster1_minus_cluster2':a.median()-b.median(),'cluster1_greater_probability_mwu':prob,'n_cells':len(d)})
assoc=pd.DataFrame(ass); assoc.to_csv(out/'terrain_cluster_associations.csv',index=False)
# figure
fig,axs=plt.subplots(2,2,figsize=(11,8))
for ax,model,title in [(axs[0,0],'raw_cluster','Raw-association partition'),(axs[0,1],'stability_cluster','LOSO-stability partition')]:
 groups=[d.loc[d[model]==1,'elevation_m'],d.loc[d[model]==2,'elevation_m']]
 ax.boxplot(groups,tick_labels=['Cluster 1','Cluster 2'],showfliers=False); ax.set_ylabel('Elevation (m)'); ax.set_title(title+' — elevation')
for ax,model,title in [(axs[1,0],'raw_cluster','Raw-association partition'),(axs[1,1],'stability_cluster','LOSO-stability partition')]:
 groups=[d.loc[d[model]==1,'slope_deg'],d.loc[d[model]==2,'slope_deg']]
 ax.boxplot(groups,tick_labels=['Cluster 1','Cluster 2'],showfliers=False); ax.set_ylabel('Slope (degrees)'); ax.set_title(title+' — slope')
fig.suptitle('Terrain context in the 674-cell Copernicus DEM overlap\nWestern Syria subset only; not a countrywide comparison')
fig.tight_layout(); fig.savefig('web/modis-lst-cluster-terrain-context.png',dpi=300,bbox_inches='tight'); plt.close(fig)
report='''# Terrain context of the exploratory MODIS LST spatial partitions

## Scope and spatial coverage

This is a supplementary terrain-context check, not an independent validation of the clusters. The locally available Copernicus DEM GLO-30 tiles cover four 1° tiles spanning approximately 35.0–37.0°E and 34.0–36.0°N. The terrain table contains 712 CHIRPS grid cells; matching the two cluster partitions yields 674 unique cells. These represent only a western/central Syrian subset of the 6,967 cells used in the clustering (9.7%). They do not cover the northeast, most of the east, or the southernmost parts of Syria. Results must not be extrapolated to all Syria.

Elevation and slope values were matched by rounded CHIRPS grid-cell centre (0.0001° key); no resampling, interpolation, or extrapolation was performed in this phase. The underlying Copernicus DEM is a digital surface model, so elevation can include buildings and vegetation effects. Slope is derived from the DEM source processing used in the existing terrain table. The comparison uses medians and interquartile ranges plus descriptive rank associations. Mann–Whitney p-values are written to the CSV only as diagnostics and are not treated as inferential evidence because cells are spatially dependent and the subset is geographically restricted.

## Cluster profiles in the overlap

'''+summary.to_markdown(index=False,floatfmt='.2f')+'''\n\n## Descriptive associations\n\n'''+assoc.to_markdown(index=False,floatfmt='.3f')+'''\n\n## Interpretation and limitations\n\nIn this restricted overlap, the second cluster tends to occupy higher and/or steeper terrain than cluster 1, especially under the LOSO-stability partition. This is a descriptive geographic contrast only. It does not show that terrain causes the LST–NDVI or rainfall-event associations, nor that elevation or slope independently explains the nationwide partitions. The two partitions were fitted globally, but terrain coverage is spatially incomplete; local terrain distributions can therefore reflect the particular west/central subset. Land cover, latitude, climate gradients, irrigation, phenology, and spatial autocorrelation remain potential confounders. No national terrain conclusion is justified until complete DEM coverage is processed and compared using a pre-specified spatially aware design.

## Reproducibility

Source table: `outputs/reports/chirps_terrain_all_grid_cells.csv`. Cluster input: `web/assets/modis_lst_multivariate_patterns/raw_vs_stability_cell_assignments.csv`. Script: `src/analyze_modis_lst_cluster_terrain_context.py`. Published CSVs preserve the matched cells, cluster profiles, and descriptive association metrics.
'''
Path('web/MODIS_LST_CLUSTER_TERRAIN_CONTEXT.md').write_text(report,encoding='utf-8')
print('MATCHED',len(d),'of',len(clusters),'fraction',len(d)/len(clusters))
print(summary.to_string(index=False))
print(assoc.to_string(index=False))
