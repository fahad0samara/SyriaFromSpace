from pathlib import Path
import pandas as pd,matplotlib;matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.stats import spearmanr
ROOT=Path(__file__).resolve().parents[1];D=ROOT/"outputs/reports/chirps_v3_rnl_daily_events/governorate_trend_slope_matrix.csv";O=ROOT/"web/chirps-v3-rnl-governorate-trend-coupling.png"
d=pd.read_csv(D,index_col=0);keys=list(d.columns);labels=["Events","Longest dry spell","Top-event share","Wet-day frequency","Mean event duration"];m=pd.DataFrame(index=keys,columns=keys,dtype=float)
for a in keys:
 for b in keys:m.loc[a,b]=spearmanr(d[a],d[b]).statistic
fig,ax=plt.subplots(figsize=(8,7));im=ax.imshow(m.values,vmin=-1,vmax=1,cmap="RdBu_r");ax.set_xticks(range(5),labels,rotation=35,ha="right");ax.set_yticks(range(5),labels);
for i in range(5):
 for j in range(5):ax.text(j,i,f"{m.iloc[i,j]:.2f}",ha="center",va="center",fontsize=10)
fig.colorbar(im,ax=ax,label="Spearman rank correlation across 14 governorates");ax.set_title("Co-movement of governorate trend slopes");fig.tight_layout();fig.savefig(O,dpi=240,bbox_inches="tight");plt.close(fig);print(O)
