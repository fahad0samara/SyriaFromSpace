import pandas as pd, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from pathlib import Path
D=Path("outputs/reports"); F=Path("outputs/figures")
s=pd.read_csv(D/"chirps_imerg_merra2_imerg_interpolation_sensitivity_summary.csv")
fig,ax=plt.subplots(1,2,figsize=(12,5))
labels=["Nearest at sample grid","Bilinear at sample grid","Nearest at CHIRPS cell"]
ax[0].plot(labels,s.median_CHIRPS_IMERG_pearson,marker="o",label="CHIRPS-IMERG")
ax[0].plot(labels,s.median_IMERG_MERRA2_pearson,marker="s",label="IMERG-MERRA-2")
ax[0].set_ylim(0,1); ax[0].set_ylabel("Median monthly spatial Pearson r"); ax[0].tick_params(axis="x",rotation=20); ax[0].grid(alpha=.25); ax[0].legend()
ax[1].plot(labels,s.median_monthly_CHIRPS_IMERG_ratio,marker="o",label="CHIRPS / IMERG")
ax[1].plot(labels,s.median_monthly_IMERG_MERRA2_ratio,marker="s",label="IMERG / MERRA-2")
ax[1].axhline(1,color="black",linestyle="--",linewidth=1); ax[1].set_ylabel("Median of monthly median ratios"); ax[1].tick_params(axis="x",rotation=20); ax[1].grid(alpha=.25); ax[1].legend()
fig.suptitle("IMERG spatial sampling sensitivity across 15 selected months",fontsize=13); fig.tight_layout(); fig.savefig(F/"imerg_interpolation_sensitivity_three_product.png",dpi=300); plt.close(fig)
