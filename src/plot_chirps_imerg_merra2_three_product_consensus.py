import pandas as pd, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from pathlib import Path
D=Path("outputs/reports"); F=Path("outputs/figures")
m=pd.read_csv(D/"chirps_imerg_merra2_three_product_monthly_metrics.csv")
l=pd.read_csv(D/"chirps_imerg_merra2_three_product_location_summary.csv")
fig,ax=plt.subplots(2,1,figsize=(12,9),sharex=True)
for name,color,marker in [("CHIRPS_IMERG","tab:blue","o"),("CHIRPS_MERRA2","tab:orange","s"),("IMERG_MERRA2","tab:green","^")]:
 ax[0].plot(m.month,m[name+"_pearson_r"],label=name.replace("_"," / "),marker=marker,linewidth=1.8,markersize=5)
ax[0].set_ylabel("Pearson spatial correlation"); ax[0].set_ylim(0,1.02); ax[0].grid(alpha=.25); ax[0].legend(ncol=3,loc="lower left")
for name,color,marker in [("CHIRPS_IMERG","tab:blue","o"),("CHIRPS_MERRA2","tab:orange","s"),("IMERG_MERRA2","tab:green","^")]:
 ax[1].plot(m.month,m[name+"_median_ratio"],label=name.replace("_"," / "),marker=marker,linewidth=1.8,markersize=5)
ax[1].axhline(1,color="black",linestyle="--",linewidth=1); ax[1].set_ylabel("Median product ratio"); ax[1].set_xlabel("Selected month"); ax[1].grid(alpha=.25); ax[1].tick_params(axis="x",rotation=45); ax[1].legend(ncol=3)
fig.suptitle("Three-product precipitation comparison at 76 common Syria sample locations",fontsize=14); fig.tight_layout(); fig.savefig(F/"chirps_imerg_merra2_three_product_monthly_agreement.png",dpi=300); plt.close(fig)
# Dominant monthly spatial-median consensus class by location.
fig,ax=plt.subplots(figsize=(9,8))
classes=[("all_three_above_monthly_median","All three above monthly median","tab:green"),("all_three_below_or_equal_monthly_median","All three at/below monthly median","tab:blue"),("mixed_product_spatial_signal","Mixed product signal","tab:orange")]
for code,label,color in classes:
 sub=l[l[["all_three_above_count","all_three_below_count","mixed_count"]].idxmax(axis=1).map({"all_three_above_count":"all_three_above_monthly_median","all_three_below_count":"all_three_below_or_equal_monthly_median","mixed_count":"mixed_product_spatial_signal"})==code]
 ax.scatter(sub.lon,sub.lat,s=35+sub.mixed_count*2,c=color,label=label,edgecolors="black",linewidths=.35,alpha=.85)
ax.set_xlabel("Longitude (degrees east)"); ax.set_ylabel("Latitude (degrees north)"); ax.set_title("Most frequent three-product spatial signal (15 selected months)"); ax.grid(alpha=.25); ax.legend(loc="best",fontsize=8); ax.set_xlim(35,43); ax.set_ylim(32,38); ax.set_aspect("equal",adjustable="box"); fig.tight_layout(); fig.savefig(F/"chirps_imerg_merra2_three_product_spatial_consensus.png",dpi=300); plt.close(fig)
