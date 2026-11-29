"""Terrain-stratified CHIRPS?IMERG comparison on the available Copernicus DEM overlap.

This is explicitly a western-Syria subset: DEM terrain samples currently cover 712
of 7,428 matched CHIRPS grid cells. The script does not extrapolate beyond coverage.
"""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "outputs" / "reports"
FIGURES = ROOT / "web"
panel = pd.read_csv(REPORTS / "chirps_imerg_spatial_comparison_15months_full_syria.csv")
terrain = pd.read_csv(REPORTS / "chirps_terrain_all_grid_cells.csv")
keys = ["lon", "lat"]
terrain_cols = keys + ["elevation_m", "slope_deg"]
if terrain.duplicated(keys).any():
    raise ValueError("Terrain grid has duplicate coordinates")
matched = panel.merge(terrain[terrain_cols], on=keys, how="inner", validate="many_to_one")
all_cells = panel[keys].drop_duplicates()
terrain_cells = terrain[keys].drop_duplicates()
if len(matched[keys].drop_duplicates()) != len(terrain_cells):
    raise ValueError("Not all terrain records matched the precipitation panel")

# Cell-level metrics across the same 15 selected months.
cell = matched.groupby(keys + ["elevation_m", "slope_deg"], as_index=False).agg(
    chirps_max_mm=("chirps_mm", "max"), imerg_max_mm=("imerg_mm", "max"),
    median_difference_mm=("difference_mm", "median"),
    median_ratio=("ratio", "median"), mean_difference_mm=("difference_mm", "mean"),
    months_chirps_gt_imerg=("difference_mm", lambda x: int((x > 0).sum())),
    n_months=("month", "nunique"))
cell["max_difference_mm"] = cell.chirps_max_mm - cell.imerg_max_mm
cell["max_ratio"] = np.divide(cell.chirps_max_mm, cell.imerg_max_mm,
    out=np.full(len(cell), np.nan), where=cell.imerg_max_mm.to_numpy() > 0)
cell["terrain_scope"] = "Copernicus DEM overlap subset; western Syria"

# Stable quintile strata. Quantile edges are recorded so binning is reproducible.
strata_rows, edge_rows = [], []
for variable, label in [("elevation_m", "Elevation"), ("slope_deg", "Slope")]:
    q, edges = pd.qcut(cell[variable], q=5, labels=False, retbins=True, duplicates="drop")
    cell[f"{variable}_quintile"] = q + 1
    for i in range(len(edges)-1):
        edge_rows.append({"terrain_variable": label, "bin": i+1,
            "lower_edge": edges[i], "upper_edge": edges[i+1]})
    for b, d in cell.groupby(f"{variable}_quintile", observed=True):
        strata_rows.append({"terrain_variable": label, "bin": int(b), "cells": len(d),
            "elevation_median": d.elevation_m.median(), "slope_median_deg": d.slope_deg.median(),
            "CHIRPS_max_median_mm": d.chirps_max_mm.median(),
            "IMERG_max_median_mm": d.imerg_max_mm.median(),
            "max_difference_median_mm": d.max_difference_mm.median(),
            "max_ratio_median": d.max_ratio.median(),
            "median_monthly_difference_median_mm": d.median_difference_mm.median(),
            "fraction_CHIRPS_max_gt_IMERG_max": (d.max_difference_mm > 0).mean()})

threshold_rows=[]
for threshold in [200,250,300,350,400]:
    c = cell.chirps_max_mm >= threshold
    i = cell.imerg_max_mm >= threshold
    for var, name in [("elevation_m", "Elevation"), ("slope_deg", "Slope")]:
        for b, d in cell.groupby(f"{var}_quintile", observed=True):
            ix=d.index
            cc=cell.loc[ix,"chirps_max_mm"] >= threshold
            ii=cell.loc[ix,"imerg_max_mm"] >= threshold
            threshold_rows.append({"terrain_variable":name,"bin":int(b),"threshold_mm":threshold,
                "cells":len(d),"CHIRPS_only":int((cc & ~ii).sum()),"IMERG_only":int((ii & ~cc).sum()),
                "both":int((cc & ii).sum()),"neither":int((~cc & ~ii).sum()),
                "Jaccard":float((cc & ii).sum()/(cc | ii).sum()) if (cc | ii).sum() else np.nan,
                "CHIRPS_event_fraction":float(cc.mean()),"IMERG_event_fraction":float(ii.mean())})

corr=[]
for metric in ["max_difference_mm", "max_ratio", "median_difference_mm", "median_ratio"]:
    for terrain_var in ["elevation_m", "slope_deg"]:
        d=cell[[metric,terrain_var]].replace([np.inf,-np.inf],np.nan).dropna()
        rho,p=spearmanr(d[terrain_var],d[metric])
        corr.append({"metric":metric,"terrain_variable":terrain_var,"n_cells":len(d),
            "spearman_rho":rho,"nominal_p_not_inferential":p})

# Partial rank associations: residualise ranked slope and outcome against ranked
# elevation, longitude and latitude. These are descriptive full-sample estimates;
# no naive cell-level p-values are used because spatial dependence is substantial.
from scipy.stats import rankdata
partial_rows=[]
for metric in ["max_difference_mm", "max_ratio", "median_difference_mm", "median_ratio"]:
    d=cell[[metric,"slope_deg","elevation_m","lon","lat"]].replace([np.inf,-np.inf],np.nan).dropna().copy()
    controls=np.column_stack([np.ones(len(d)), rankdata(d.elevation_m), rankdata(d.lon), rankdata(d.lat)])
    sx=rankdata(d.slope_deg); sy=rankdata(d[metric])
    rx=sx-controls@np.linalg.lstsq(controls,sx,rcond=None)[0]
    ry=sy-controls@np.linalg.lstsq(controls,sy,rcond=None)[0]
    partial_rows.append({"metric":metric,"n_cells":len(d),"partial_spearman_rho":float(np.corrcoef(rx,ry)[0,1]),
        "controls":"rank elevation, longitude, latitude","spatial_block_CI":"not estimated"})

cell.to_csv(REPORTS / "chirps_imerg_terrain_cell_metrics.csv",index=False)
pd.DataFrame(strata_rows).to_csv(REPORTS / "chirps_imerg_terrain_quintile_summary.csv",index=False)
pd.DataFrame(threshold_rows).to_csv(REPORTS / "chirps_imerg_terrain_threshold_overlap.csv",index=False)
pd.DataFrame(corr).to_csv(REPORTS / "chirps_imerg_terrain_rank_associations.csv",index=False)
pd.DataFrame(edge_rows).to_csv(REPORTS / "chirps_imerg_terrain_quintile_edges.csv",index=False)
pd.DataFrame(partial_rows).to_csv(REPORTS / "chirps_imerg_terrain_partial_rank_associations.csv",index=False)

# A compact two-panel figure: cell-level rank association and terrain-stratified maximum bias.
fig, axes = plt.subplots(1,2,figsize=(12,4.8))
axes[0].scatter(cell.slope_deg,cell.max_difference_mm,s=12,alpha=.45)
axes[0].set_xlabel("Copernicus DEM slope (degrees)")
axes[0].set_ylabel("Cell maximum: CHIRPS ? IMERG (mm)")
axes[0].set_title("Maximum-rainfall difference vs slope")
for var, label, color in [("elevation_m","Elevation quintile","#286090"),("slope_deg","Slope quintile","#b45f06")]:
    d=pd.DataFrame(strata_rows); d=d[d.terrain_variable==("Elevation" if var=="elevation_m" else "Slope")]
    axes[1].plot(d["bin"],d["max_difference_median_mm"],marker="o",label=label)
axes[1].axhline(0,linewidth=.8)
axes[1].set_xlabel("Terrain quintile (1 = lower; 5 = higher)")
axes[1].set_ylabel("Median cell-maximum difference (mm)")
axes[1].set_title("Stratified median difference")
axes[1].legend(frameon=False)
fig.suptitle("CHIRPS?IMERG terrain comparison | DEM-covered western Syria subset",fontsize=12)
fig.tight_layout()
fig.savefig(FIGURES / "chirps-imerg-terrain-stratification.png",dpi=220,bbox_inches="tight")

summary={"all_panel_cells":int(len(all_cells)),"terrain_grid_cells":int(len(terrain_cells)),
 "matched_cells":int(cell.shape[0]),"matched_share":float(len(cell)/len(all_cells)),
 "matched_month_cell_pairs":int(len(matched)),"months":int(matched.month.nunique()),
 "extent_lon":[float(cell.lon.min()),float(cell.lon.max())],"extent_lat":[float(cell.lat.min()),float(cell.lat.max())],
 "elevation_range_m":[float(cell.elevation_m.min()),float(cell.elevation_m.max())],
 "slope_range_deg":[float(cell.slope_deg.min()),float(cell.slope_deg.max())]}
print("COVERAGE",summary)
print("RANK ASSOCIATIONS\n",pd.DataFrame(corr).to_string(index=False))
print("QUINTILES\n",pd.DataFrame(strata_rows).to_string(index=False))
print("THRESHOLDS 250\n",pd.DataFrame(threshold_rows).query('threshold_mm == 250').to_string(index=False))
print("PARTIAL RANK ASSOCIATIONS\n",pd.DataFrame(partial_rows).to_string(index=False))
