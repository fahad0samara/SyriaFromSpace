from pathlib import Path
import geopandas as gpd,pandas as pd,matplotlib;matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1];G=ROOT/"data/external/hdx_cod_ab_syr/syr_admin1.geojson";D=ROOT/"outputs/reports/chirps_v3_rnl_daily_events/governorate_spatial_event_trend_concentration.csv";O=ROOT/"web/chirps-v3-rnl-governorate-trend-maps.png"
metrics=[("Top-event share","top_event_share_season_pct_area_weighted_mean","Top-event share slope (pp/decade)"),("Event count","event_count_area_weighted_mean","Event count slope (events/decade)"),("Longest dry spell","longest_dry_spell_days_area_weighted_mean","Longest dry spell slope (days/decade)")]
g=gpd.read_file(G);d=pd.read_csv(D);d=d[d.configuration=="t1_consecutive"]
fig,axs=plt.subplots(1,3,figsize=(15,7));
for ax,(label,key,legend) in zip(axs,metrics):
 v=d[d.metric==key].set_index("governorate").adjusted_slope_per_decade;g["slope"]=g.adm1_name.map(v);lim=max(abs(g.slope.min()),abs(g.slope.max()));g.plot(column="slope",ax=ax,cmap="RdBu_r",vmin=-lim,vmax=lim,edgecolor="#333333",linewidth=.45,legend=True,legend_kwds={"label":legend,"shrink":.7});ax.set_title(label);ax.axis("off")
fig.suptitle("Governorate maps of adjusted rainfall-event trend slopes (?1 mm/day)",fontsize=14);fig.text(.5,.015,"24 seasons (2001?02 to 2024?25); slopes per decade. Descriptive conditional estimates, not significance tests or gauge validation.",ha="center",fontsize=9);fig.tight_layout(rect=[0,.05,1,.92]);fig.savefig(O,dpi=240,bbox_inches="tight");plt.close(fig);print(O)

