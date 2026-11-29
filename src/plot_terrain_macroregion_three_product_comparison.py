from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
R=Path(__file__).resolve().parents[1]/'outputs/reports'; O=Path(__file__).resolve().parents[1]/'outputs/figures'; O.mkdir(exist_ok=True)
d=pd.read_csv(R/'terrain_macroregion_three_product_summary.csv')
s=pd.read_csv(R/'terrain_macroregion_imerg_interpolation_sensitivity.csv')
regions=['Western coastal and upland belt','Northern and northeastern interior','Southern highlands and Damascus basin']
pairs=['CHIRPS/IMERG','CHIRPS/MERRA-2','IMERG/MERRA-2']
fig,axs=plt.subplots(1,2,figsize=(14,6),gridspec_kw={'width_ratios':[1.2,1]})
ax=axs[0]; width=.23; x=range(len(regions))
for j,p in enumerate(pairs):
 z=d[d.pair==p].set_index('macro_region').reindex(regions)
 ax.bar([i+(j-1)*width for i in x],z.median_of_site_median_monthly_ratios,width,label=p)
ax.axhline(1,linewidth=1,linestyle='--'); ax.set_xticks(list(x),['West','North / NE','South / Damascus']); ax.set_ylabel('Median of site-level median monthly ratios'); ax.set_title('Three-product regional contrast'); ax.legend(frameon=False)
ax=axs[1]
variants=['nearest_lattice','bilinear_lattice','nearest_chirps_cell']; labels=['Nearest 0.5° lattice','Bilinear 0.5° lattice','Nearest CHIRPS cell']
for j,reg in enumerate(regions):
 z=s[s.macro_region==reg].set_index('imerg_sampling').reindex(variants)
 ax.plot(range(3),z.median_of_site_median_monthly_ratios,marker='o',label=['West','North / NE','South / Damascus'][j])
ax.axhline(1,linewidth=1,linestyle='--'); ax.set_xticks(range(3),labels,rotation=18,ha='right'); ax.set_ylabel('CHIRPS / IMERG median ratio'); ax.set_title('Sensitivity to IMERG spatial sampling'); ax.legend(frameon=False)
fig.suptitle('Syria: three precipitation products across 15 selected months (76 sites)',fontsize=14)
fig.tight_layout(); fig.savefig(O/'terrain_macroregion_three_product_comparison.png',dpi=220,bbox_inches='tight'); plt.close(fig)
