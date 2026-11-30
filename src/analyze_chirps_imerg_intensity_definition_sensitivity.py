"""Sensitivity of IMERG randomError/disagreement association to intensity definition."""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.stats import rankdata, spearmanr
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"outputs/reports"; DOC=ROOT/"docs"; WEB=ROOT/"web"
d=pd.read_csv(OUT/"chirps_imerg_native_0p1deg_matched_panel.csv")
d["absolute_difference_mm"]=(d.chirps_native_0p1_mm-d.imerg_native_0p1_mm).abs()
d["mean_intensity_mm"]=(d.chirps_native_0p1_mm+d.imerg_native_0p1_mm)/2
d["relative_absolute_difference"]=d.absolute_difference_mm/(d.mean_intensity_mm+1.0)
intensities={"IMERG":"imerg_native_0p1_mm","CHIRPS":"chirps_native_0p1_mm","Two-product mean":"mean_intensity_mm"}
metrics=["absolute_difference_mm","relative_absolute_difference"]
def partial_rank(g, intensity_col, metric):
    x=rankdata(g.imerg_random_error_mm_hr.to_numpy())
    y=rankdata(g[metric].to_numpy())
    z=rankdata(np.log1p(g[intensity_col].to_numpy()))
    m=pd.get_dummies(g.month,drop_first=True,dtype=float).to_numpy()
    X=np.column_stack([np.ones(len(g)),z,m])
    rx=x-X@np.linalg.lstsq(X,x,rcond=None)[0]
    ry=y-X@np.linalg.lstsq(X,y,rcond=None)[0]
    return float(np.corrcoef(rx,ry)[0,1])
partial=[]
for label,col in intensities.items():
    for metric in metrics:
        partial.append({"intensity_definition":label,"metric":metric,"n":len(d),
          "partial_rank_correlation":partial_rank(d,col,metric)})
partial=pd.DataFrame(partial)
partial.to_csv(OUT/"chirps_imerg_intensity_definition_partial_rank.csv",index=False)
edges=[-0.001,25,50,100,200,np.inf]; labels=["0-25","25-50","50-100","100-200",">200"]
strata=[]
for label,col in intensities.items():
    groups=pd.cut(d[col],edges,labels=labels)
    for b in labels:
        g=d.loc[groups==b]
        if len(g)<3: continue
        for metric in metrics:
            strata.append({"intensity_definition":label,"stratum_mm":b,"n":len(g),"metric":metric,
              "spearman_rho":spearmanr(g.imerg_random_error_mm_hr,g[metric]).statistic,
              "median_random_error_mm_hr":g.imerg_random_error_mm_hr.median(),"median_metric":g[metric].median()})
strata=pd.DataFrame(strata)
strata.to_csv(OUT/"chirps_imerg_intensity_definition_strata.csv",index=False)
cell=d[["lon","lat"]].drop_duplicates(); boot=[]
for width in [0.5,1.0]:
    c=cell.copy(); c["block"]=np.floor(c.lon/width).astype(str)+"_"+np.floor(c.lat/width).astype(str)
    mapping=c.set_index(["lon","lat"]).block
    dd=d.copy(); dd["block"]=[mapping.loc[(x,y)] for x,y in zip(dd.lon,dd.lat)]
    blocks=np.array(sorted(dd.block.unique())); rng=np.random.default_rng(20261202+int(width*10))
    for label,col in intensities.items():
        for metric in metrics:
            vals=[]
            for _ in range(60):
                chosen=rng.choice(blocks,size=len(blocks),replace=True)
                pieces=[]
                for b in chosen:
                    part=dd.loc[dd.block==b].copy()
                    pieces.append(part)
                sample=pd.concat(pieces,ignore_index=True)
                if len(sample)>100 and sample.imerg_random_error_mm_hr.nunique()>1:
                    v=partial_rank(sample,col,metric)
                    if np.isfinite(v): vals.append(v)
            point=partial_rank(dd,col,metric)
            boot.append({"block_width_deg":width,"intensity_definition":label,"metric":metric,
              "n_blocks":len(blocks),"n_bootstrap":len(vals),"partial_rank_correlation":point,
              "interval_95_low":float(np.quantile(vals,.025)),"interval_95_high":float(np.quantile(vals,.975))})
boot=pd.DataFrame(boot)
boot.to_csv(OUT/"chirps_imerg_intensity_definition_spatial_bootstrap.csv",index=False)
fig,axs=plt.subplots(1,2,figsize=(12,4.8)); order=list(intensities)
for ax,width in zip(axs,[0.5,1.0]):
    sub=boot[(boot.block_width_deg==width)&(boot.metric=="absolute_difference_mm")].set_index("intensity_definition").loc[order]
    x=np.arange(len(order)); y=sub.partial_rank_correlation.to_numpy()
    lo=y-sub.interval_95_low.to_numpy(); hi=sub.interval_95_high.to_numpy()-y
    ax.errorbar(x,y,yerr=[lo,hi],fmt="o",capsize=5); ax.axhline(0,linewidth=.8)
    ax.set_xticks(x,order,rotation=12); ax.set_ylabel("Partial rank correlation")
    ax.set_title(f"{width:.1f}° spatial blocks")
    ax.set_ylim(min(-.05,sub.interval_95_low.min()-.03),sub.interval_95_high.max()+.03)
fig.suptitle("IMERG randomError vs absolute CHIRPS–IMERG difference\nAlternative precipitation-intensity controls")
fig.tight_layout(); fig.savefig(WEB/"chirps-imerg-intensity-definition-sensitivity.png",dpi=190,bbox_inches="tight"); plt.close(fig)
lines=["# Sensitivity to the definition of precipitation intensity","",
"## Purpose and data","",
"This analysis tests whether the weak residual association between IMERG randomError and absolute CHIRPS–IMERG disagreement depends on using IMERG itself to define precipitation intensity. It uses the same native 0.1° matched panel: 1,788 complete-support cells in each of 15 previously selected months (26,820 cell-month records).","",
"Three intensity controls are compared: IMERG monthly precipitation; CHIRPS monthly precipitation; and the arithmetic mean of CHIRPS and IMERG monthly precipitation. The two-product mean is a symmetric descriptive control, not an independent reference. Neither precipitation product is ground truth.","",
"## Partial rank correlations","",
"Both the randomError diagnostic and disagreement metric are ranked. Their ranks are residualized against ranked log(1 + monthly precipitation under the stated intensity definition) and month fixed effects; the correlation between residuals is reported. Relative absolute difference is |CHIRPS−IMERG| divided by the two-product mean plus 1 mm.","",
"| Intensity definition | Metric | n | Partial rank correlation |","|---|---|---:|---:|"]
for r in partial.itertuples(index=False): lines.append(f"| {r.intensity_definition} | {r.metric} | {r.n:,} | {r.partial_rank_correlation:.3f} |")
lines += ["","## Within-stratum associations","",
"All three intensity definitions use common bins (0–25, 25–50, 50–100, 100–200, >200 mm/month). Bin membership changes with the intensity definition. These are descriptive pooled cell-month correlations, not independent samples.","",
"| Intensity definition | Bin (mm/month) | n | Metric | Spearman rho |","|---|---|---:|---|---:|"]
for r in strata.itertuples(index=False): lines.append(f"| {r.intensity_definition} | {r.stratum_mm} | {r.n:,} | {r.metric} | {r.spearman_rho:.3f} |")
lines += ["","## Spatial-block sensitivity","",
"Geographic blocks were resampled with replacement while retaining monthly records for each sampled cell. Each estimate uses 60 bootstrap draws when valid. Intervals are exploratory spatial sensitivity ranges, not formal inferential confidence intervals; block counts are limited, especially at 1°.","",
"| Block width | Intensity definition | Metric | Blocks | Valid draws | Partial rho | 95% resampling interval |","|---:|---|---|---:|---:|---:|---:|"]
for r in boot.itertuples(index=False): lines.append(f"| {r.block_width_deg:.1f}° | {r.intensity_definition} | {r.metric} | {r.n_blocks} | {r.n_bootstrap} | {r.partial_rank_correlation:.3f} | {r.interval_95_low:.3f} to {r.interval_95_high:.3f} |")
lines += ["","## Interpretation and limitations","",
"The CHIRPS-only control avoids using the same IMERG precipitation field for both randomError and intensity adjustment, but CHIRPS is itself one side of the disagreement outcome and is not statistically independent. The arithmetic mean is symmetric but includes both products and is likewise not independent.",
"",
"These controls do not remove storm-regime, retrieval, spatial, or other confounding. IMERG randomError is an internal product estimate, not observed error; it is not an accuracy score. The 15 months were selected for prior event/extreme analyses and are not a representative climatological sample. Cell-month records are spatially and temporally dependent. No causal, calibration, or product-accuracy inference is warranted.","",
"## Reproducibility","",
"- src/analyze_chirps_imerg_intensity_definition_sensitivity.py",
"- outputs/reports/chirps_imerg_intensity_definition_partial_rank.csv",
"- outputs/reports/chirps_imerg_intensity_definition_strata.csv",
"- outputs/reports/chirps_imerg_intensity_definition_spatial_bootstrap.csv",
"- web/chirps-imerg-intensity-definition-sensitivity.png",""]
(DOC/"CHIRPS_IMERG_INTENSITY_STRATIFICATION_SENSITIVITY.md").write_text("\n".join(lines),encoding="utf-8")
print("PARTIAL\n",partial.to_string(index=False))
print("\nSTRATA ABSOLUTE\n",strata[strata.metric=="absolute_difference_mm"].to_string(index=False))
print("\nBOOTSTRAP ABSOLUTE\n",boot[boot.metric=="absolute_difference_mm"].to_string(index=False))
