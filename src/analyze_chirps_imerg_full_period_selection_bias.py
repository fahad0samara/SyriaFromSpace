"""Quantify how the previously selected 15 IMERG months differ from the full CHIRPS-available period."""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/"outputs/reports"; DOC=ROOT/"docs"; WEB=ROOT/"web"
SELECTED_MONTHS={"2002-10","2002-11","2002-12","2003-01","2003-02","2003-03","2003-04","2012-12","2018-10","2018-11","2018-12","2019-01","2019-02","2019-03","2019-04"}
SELECTED_SEASONS={"2002-03","2018-19"}
monthly=pd.read_csv(OUT/"chirps_imerg_full_period_native_0p1deg_monthly_metrics.csv")
seasons=pd.read_csv(OUT/"chirps_imerg_full_period_native_0p1deg_wet_season_metrics.csv")
monthly["selection_group"]=monthly.month.isin(SELECTED_MONTHS).map({True:"previously_selected_15_months",False:"remaining_153_months"})
seasons["selection_group"]=seasons.season.isin(SELECTED_SEASONS).map({True:"previously_selected_2_seasons",False:"remaining_22_seasons"})
rows=[]
for group,g in monthly.groupby("selection_group",sort=False):
 rows.append({"comparison_scale":"monthly","selection_group":group,"n_periods":len(g),"median_pearson_r":g.pearson_r.median(),"median_spearman_rho":g.spearman_rho.median(),"median_cell_difference_mm":g.median_difference_mm.median(),"median_cell_ratio":g.median_ratio.median(),"median_chirps_mean_mm":g.chirps_mean_mm.median(),"median_imerg_mean_mm":g.imerg_mean_mm.median()})
for group,g in seasons.groupby("selection_group",sort=False):
 rows.append({"comparison_scale":"wet_season","selection_group":group,"n_periods":len(g),"median_pearson_r":g.pearson_r.median(),"median_spearman_rho":g.spearman_rho.median(),"median_cell_difference_mm":g.median_difference_mm.median(),"median_cell_ratio":g.median_ratio.median(),"median_chirps_mean_mm":g.chirps_mean_mm.median(),"median_imerg_mean_mm":g.imerg_mean_mm.median()})
summary=pd.DataFrame(rows); summary.to_csv(OUT/"chirps_imerg_full_period_selection_bias_summary.csv",index=False)
# Visual comparison on common metrics, keeping monthly and seasonal units separate.
fig,axs=plt.subplots(2,2,figsize=(12,8))
for ax,scale,title in [(axs[0,0],"monthly","Monthly spatial correlation"),(axs[1,0],"wet_season","Wet-season spatial correlation")]:
 groups=["previously_selected_15_months" if scale=="monthly" else "previously_selected_2_seasons","remaining_153_months" if scale=="monthly" else "remaining_22_seasons"]
 g=summary[summary.comparison_scale==scale].set_index("selection_group").loc[groups]
 x=[0,1]; width=.34
 ax.bar([v-width/2 for v in x],g.median_pearson_r,width=width,label="Pearson r")
 ax.bar([v+width/2 for v in x],g.median_spearman_rho,width=width,label="Spearman rho")
 ax.set_xticks(x,["Selected","Remaining"]); ax.set_ylim(0,1); ax.set_title(title); ax.legend(fontsize=8); ax.grid(axis="y",alpha=.2)
for ax,scale,title in [(axs[0,1],"monthly","Monthly median cell difference"),(axs[1,1],"wet_season","Wet-season median cell difference")]:
 groups=["previously_selected_15_months" if scale=="monthly" else "previously_selected_2_seasons","remaining_153_months" if scale=="monthly" else "remaining_22_seasons"]
 g=summary[summary.comparison_scale==scale].set_index("selection_group").loc[groups]
 ax.bar(["Selected","Remaining"],g.median_cell_difference_mm); ax.axhline(0,linewidth=.8); ax.set_title(title+" (CHIRPS - IMERG)"); ax.set_ylabel("mm per month" if scale=="monthly" else "mm per season"); ax.grid(axis="y",alpha=.2)
fig.suptitle("Selection sensitivity: previously selected event months versus full available wet-season record")
fig.tight_layout(); fig.savefig(WEB/"chirps-imerg-full-period-selection-bias.png",dpi=190,bbox_inches="tight"); plt.close(fig)
lookup=summary.set_index(["comparison_scale","selection_group"])
def row(scale,group): return lookup.loc[(scale,group)]
report=["# Selection-bias audit: selected IMERG months versus the full wet-season record","","## Purpose","","The first CHIRPS-IMERG comparison used 15 months selected for two notable seven-month episodes (2002-03 and 2018-19) plus December 2012. This audit quantifies how those months differ from the remaining months in the full 168-month CHIRPS-available archive. It is not a new independent sample: the selected months were chosen because of prior extreme-event interest.","","## Monthly comparison","","| Group | Months | Median Pearson r | Median Spearman rho | Median cell difference (mm/month) | Median cell ratio |","|---|---:|---:|---:|---:|---:|"]
for group,label in [("previously_selected_15_months","Previously selected 15 months"),("remaining_153_months","Remaining 153 months")]:
 r=row("monthly",group); report.append(f"| {label} | {int(r.n_periods)} | {r.median_pearson_r:.3f} | {r.median_spearman_rho:.3f} | {r.median_cell_difference_mm:.2f} | {r.median_cell_ratio:.3f} |")
report += ["","## Wet-season comparison","","| Group | Seasons | Median Pearson r | Median Spearman rho | Median cell difference (mm/season) | Median cell ratio |","|---|---:|---:|---:|---:|---:|"]
for group,label in [("previously_selected_2_seasons","Previously selected 2 seasons"),("remaining_22_seasons","Remaining 22 seasons")]:
 r=row("wet_season",group); report.append(f"| {label} | {int(r.n_periods)} | {r.median_pearson_r:.3f} | {r.median_spearman_rho:.3f} | {r.median_cell_difference_mm:.2f} | {r.median_cell_ratio:.3f} |")
report += ["","## Interpretation","","The selected 15 months have higher median spatial rank correlation than the remaining months, but their median cell-level difference is more negative. At the seasonal scale, the two selected event seasons show a much larger negative median CHIRPS-minus-IMERG difference and a lower median ratio than the other 22 seasons. This demonstrates that the selected-event subset is not representative of the full available wet-season record and should not be used to infer a national correction factor or climatological bias.","","The two selected seasons are only two observations; their summary is descriptive and highly sensitive to episode selection. The remaining 22 seasons are also temporally dependent, and the 1,788 spatial cells are not independent. No significance tests are reported. Neither product is ground truth; IMERG Final monthly estimates include gauge information.","","## Reproducibility","","- `src/analyze_chirps_imerg_full_period_selection_bias.py`","- `outputs/reports/chirps_imerg_full_period_selection_bias_summary.csv`","- `web/chirps-imerg-full-period-selection-bias.png`","- `docs/CHIRPS_IMERG_FULL_PERIOD_NATIVE_GRID.md` - parent full-period comparison report.",""]
(DOC/"CHIRPS_IMERG_FULL_PERIOD_SELECTION_BIAS.md").write_text("\n".join(report),encoding="utf-8")
# Insert the selection audit into the parent report before the wet-season section.
parent=DOC/"CHIRPS_IMERG_FULL_PERIOD_NATIVE_GRID.md"; text=parent.read_text(encoding="utf-8")
marker="## October-April wet-season comparison"
section=["## Selection sensitivity: previously selected months versus the full record","", "The original 15-month event-focused subset is compared with the remaining 153 months. The two previously selected seven-month seasons (2002-03 and 2018-19) are also compared with the other 22 complete wet seasons.","", "| Monthly group | Months | Median Pearson r | Median Spearman rho | Median cell difference (mm/month) | Median ratio |","|---|---:|---:|---:|---:|---:|"]
for group,label in [("previously_selected_15_months","Selected 15 months"),("remaining_153_months","Remaining 153 months")]:
 r=row("monthly",group); section.append(f"| {label} | {int(r.n_periods)} | {r.median_pearson_r:.3f} | {r.median_spearman_rho:.3f} | {r.median_cell_difference_mm:.2f} | {r.median_cell_ratio:.3f} |")
section += ["", "| Seasonal group | Seasons | Median Pearson r | Median Spearman rho | Median cell difference (mm/season) | Median ratio |","|---|---:|---:|---:|---:|---:|"]
for group,label in [("previously_selected_2_seasons","Selected 2 seasons"),("remaining_22_seasons","Remaining 22 seasons")]:
 r=row("wet_season",group); section.append(f"| {label} | {int(r.n_periods)} | {r.median_pearson_r:.3f} | {r.median_spearman_rho:.3f} | {r.median_cell_difference_mm:.2f} | {r.median_cell_ratio:.3f} |")
section += ["", "The selected subset has higher median monthly spatial correlation but more negative monthly cell differences. At the seasonal scale, the two selected seasons have a much more negative median difference and lower ratio than the other 22 seasons. This is direct evidence that the earlier event-focused subset is not representative of the full available wet-season record. The selected two seasons are only two observations; all values are descriptive and no correction factor or significance claim is supported.", "", '<img src="chirps-imerg-full-period-selection-bias.png" alt="Selection sensitivity comparing previously selected event months and remaining months">', "", "[Read the selection-bias audit](CHIRPS_IMERG_FULL_PERIOD_SELECTION_BIAS.md)", ""]
if marker in text and "Selection sensitivity: previously selected months" not in text:
 text=text.replace(marker,"\n".join(section)+"\n"+marker,1); parent.write_text(text,encoding="utf-8")
print(summary.to_string(index=False))
print("Wrote selection-bias audit and inserted it into the full-period report.")
