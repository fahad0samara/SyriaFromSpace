from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
R=Path('outputs/reports'); O=Path('outputs/figures'); O.mkdir(exist_ok=True)
d=pd.read_csv(R/'terrain_macroregion_three_product_event_period_summary.csv')
regions=['Western coastal and upland belt','Northern and northeastern interior','Southern highlands and Damascus basin']
periods=['2002-03 wet-season episode','December 2012 event','2018-19 wet-season episode']
pairs=['CHIRPS/IMERG','CHIRPS/MERRA-2','IMERG/MERRA-2']
labels=['2002-03 (7 months)','Dec 2012 (1 month)','2018-19 (7 months)']
fig,axs=plt.subplots(1,3,figsize=(15,5),sharey=True)
for ax,reg,title in zip(axs,regions,['West coast / uplands','North / northeast','South / Damascus']):
 z=d[d.macro_region==reg]
 for pair in pairs:
  q=z[z.pair==pair].set_index('event_period').reindex(periods)
  ax.plot(range(3),q.median_of_site_period_median_ratios,marker='o',linewidth=2,label=pair)
 ax.axhline(1,linestyle='--',linewidth=1); ax.set_xticks(range(3),labels,rotation=25,ha='right'); ax.set_title(title); ax.grid(axis='y',alpha=.2)
axs[0].set_ylabel('Median of site-level period median ratios')
axs[-1].legend(frameon=False,loc='best')
fig.suptitle('Regional three-product ratios vary across selected rainfall episodes',fontsize=14)
fig.text(.5,.01,'Selected CHIRPS-extreme periods only; December 2012 is a single month, not a seasonal composite.',ha='center',fontsize=9)
fig.tight_layout(rect=[0,.05,1,.92]); fig.savefig(O/'terrain_macroregion_event_period_stability.png',dpi=220,bbox_inches='tight'); plt.close(fig)
