from pathlib import Path
import geopandas as gpd
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import TwoSlopeNorm
from mpl_toolkits.axes_grid1.inset_locator import inset_axes

ROOT=Path('.')
OUT=ROOT/'outputs'/'figures'/'syria_precipitation_evidence_synthesis_20261215.png'
terrain=pd.read_csv(ROOT/'outputs/reports/chirps_imerg_fullgrid_terrain_cell_metrics.csv')
rec=pd.read_csv(ROOT/'outputs/reports/chirps_extreme_pixel_spatial_records.csv')
boot=pd.read_csv(ROOT/'outputs/reports/chirps_imerg_fullgrid_terrain_spatial_block_bootstrap.csv')
imerg=pd.read_csv(ROOT/'outputs/reports/imerg_chirps_extreme_pixel_comparison.csv')
bound=gpd.read_file(ROOT/'data/external/syria_boundary.geojson').to_crs(4326)

plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.titlesize':13,'axes.labelsize':10,'figure.titlesize':19})
fig,axs=plt.subplots(2,2,figsize=(17,13),constrained_layout=True)
fig.suptitle('SYRIA PRECIPITATION EVIDENCE | CHIRPS v3 × GPM IMERG Final V07B',fontweight='bold',y=1.02)

# A: nationwide median ratio across the selected 15-month comparison
ax=axs[0,0]
bound.boundary.plot(ax=ax,color='#30343b',linewidth=.75,zorder=3)
sc=ax.scatter(terrain.lon,terrain.lat,c=terrain.median_monthly_ratio,s=7,cmap='RdBu_r',norm=TwoSlopeNorm(vmin=.5,vcenter=1,vmax=1.5),linewidths=0,zorder=2)
ax.set_xlim(35.4,42.6); ax.set_ylim(32.1,37.5); ax.set_aspect('equal')
ax.set_title('A. Median CHIRPS / IMERG ratio | 7,428 cells')
ax.set_xlabel('Longitude (°E)'); ax.set_ylabel('Latitude (°N)')
cb=fig.colorbar(sc,ax=ax,fraction=.035,pad=.02); cb.set_label('Median cell ratio (15 selected months)')
ax.text(.02,.02,'Blue < 1: CHIRPS lower  |  Red > 1: CHIRPS higher',transform=ax.transAxes,fontsize=8,bbox=dict(facecolor='white',alpha=.85,edgecolor='none'))

# B: recurrence of >=500 mm/month over 168 months
ax=axs[0,1]
bound.boundary.plot(ax=ax,color='#333333',linewidth=.75,zorder=1)
sc=ax.scatter(rec.lon,rec.lat,c=rec.months_ge500,s=15+rec.months_ge500*3,cmap='magma',vmin=1,vmax=max(12,rec.months_ge500.max()),edgecolors='none',zorder=2)
ax.set_xlim(35.4,42.6); ax.set_ylim(32.1,37.5); ax.set_aspect('equal')
ax.set_title('B. CHIRPS cells exceeding 500 mm/month | 168 months')
ax.set_xlabel('Longitude (°E)'); ax.set_ylabel('Latitude (°N)')
cb=fig.colorbar(sc,ax=ax,fraction=.035,pad=.02); cb.set_label('Number of months ≥ 500 mm')
ax.text(.02,.02,'206 cells exceeded the threshold at least once',transform=ax.transAxes,fontsize=8,bbox=dict(facecolor='white',alpha=.85,edgecolor='none'))

# C: partial rank terrain association with spatial-block bootstrap CIs
ax=axs[1,0]
sub=boot[boot.response.isin(['max_difference_mm','max_ratio'])].copy()
widths=sorted(sub.block_width_deg.unique())
offsets={'max_difference_mm':-.012,'max_ratio':.012}
for response,label,marker in [('max_difference_mm','Max difference','o'),('max_ratio','Max ratio','s')]:
 d=sub[sub.response==response].sort_values('block_width_deg')
 x=np.array(d.block_width_deg)+offsets[response]
 y=d.observed_partial_spearman.to_numpy(); lo=d.partial_bootstrap_2_5pct.to_numpy(); hi=d.partial_bootstrap_97_5pct.to_numpy()
 ax.errorbar(x,y,yerr=[y-lo,hi-y],fmt=marker+'-',capsize=4,lw=1.7,markersize=6,label=label)
ax.axhline(0,color='#333333',lw=1,ls='--')
ax.set_title('C. Terrain signal after spatial controls')
ax.set_xlabel('Spatial block width (degrees)'); ax.set_ylabel('Partial Spearman ρ (95% block-bootstrap interval)')
ax.set_xticks(widths,labels=[f'{w:.2f}°' for w in widths]); ax.legend(frameon=False,loc='upper right')
ax.text(.02,.04,'All intervals cross zero (250 resamples per scale)',transform=ax.transAxes,fontsize=8,bbox=dict(facecolor='white',alpha=.85,edgecolor='none'))

# D: three selected extreme-cell cases
ax=axs[1,1]
labels=['Dec 2012','Winter 2002–03','Winter 2018–19']
x=np.arange(len(imerg)); w=.34
ax.bar(x-w/2,imerg.chirps_monthly_sum_mm,width=w,label='CHIRPS v3 (0.05°)')
ax.bar(x+w/2,imerg.imerg_nearest_cell_total_mm,width=w,label='IMERG Final V07B (0.1°)')
for i,r in imerg.reset_index(drop=True).iterrows():
 ax.text(i,max(r.chirps_monthly_sum_mm,r.imerg_nearest_cell_total_mm)+65,f'{r.chirps_to_imerg_ratio:.2f}×',ha='center',fontweight='bold',fontsize=10)
ax.set_xticks(x,labels); ax.set_ylabel('Accumulated precipitation (mm)')
ax.set_title('D. Three selected extreme-cell comparisons')
ax.legend(frameon=False,loc='upper left')
ax.text(.02,.02,'Nearest IMERG cell; different grid support. Case studies, not validation.',transform=ax.transAxes,fontsize=8,bbox=dict(facecolor='white',alpha=.9,edgecolor='none'))

fig.text(.5,-.015,'Interpretation: product differences are spatially structured, but not explained by a simple nationwide terrain gradient. Extreme CHIRPS cells are monitoring targets, not verified rainfall observations.',ha='center',fontsize=10)
fig.savefig(OUT,dpi=220,bbox_inches='tight',facecolor='white')
print('CREATED',OUT,'bytes',OUT.stat().st_size)
print('RECURRENCE',{'n_cells':len(rec),'max_months':int(rec.months_ge500.max()),'cells_ge5':int((rec.months_ge500>=5).sum()),'cells_ge10':int((rec.months_ge500>=10).sum())})
print('TERRAIN',boot[['block_width_deg','response','observed_partial_spearman','partial_bootstrap_2_5pct','partial_bootstrap_97_5pct']].to_dict('records'))
print('EXTREME_RATIOS',imerg.chirps_to_imerg_ratio.round(3).tolist())
