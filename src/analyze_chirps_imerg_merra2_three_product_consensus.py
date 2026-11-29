from pathlib import Path
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
from scipy.stats import spearmanr
D=Path("outputs/reports")
im=pd.read_csv(D/"chirps_imerg_spatial_comparison_15months_full_syria.csv")
po=pd.read_csv(D/"chirps_nasa_power_merra2_point_month_comparison.csv")
# Map each 0.5-degree POWER/CHIRPS sampling coordinate to its nearest CHIRPS grid-cell centre.
pts=po[["lon","lat"]].drop_duplicates().sort_values(["lat","lon"]).reset_index(drop=True)
cells=im[["lon","lat"]].drop_duplicates().reset_index(drop=True)
dist,ix=cKDTree(cells[["lon","lat"]].to_numpy()).query(pts[["lon","lat"]].to_numpy())
pts["chirps_lon"]=cells.lon.iloc[ix].to_numpy(); pts["chirps_lat"]=cells.lat.iloc[ix].to_numpy(); pts["nearest_cell_distance_deg"]=dist
if len(pts)!=76 or dist.max()>0.05: raise ValueError("Unexpected common grid geometry")
# Join on exact CHIRPS cell coordinates and month; verify CHIRPS is identical in both source tables.
p=po.merge(pts,on=["lon","lat"],validate="many_to_one")
i=im.merge(pts,left_on=["lon","lat"],right_on=["chirps_lon","chirps_lat"],validate="many_to_one")
z=p.merge(i[["month","chirps_lon","chirps_lat","imerg_mm","chirps_mm"]],on=["month","chirps_lon","chirps_lat"],suffixes=("_power","_imerg"),validate="one_to_one")
if len(z)!=1140 or z.month.nunique()!=15 or z[["lon","lat"]].drop_duplicates().shape[0]!=76: raise ValueError("Expected 76 x 15 common triple-product panel")
if not np.allclose(z.chirps_mm_power,z.chirps_mm_imerg,rtol=0,atol=1e-10): raise ValueError("CHIRPS values differ across source tables")
z=z.rename(columns={"chirps_mm_power":"CHIRPS_mm","imerg_mm":"IMERG_mm","power_precip_mm":"MERRA2_mm"})
# Pairwise spatial rank/linear association per month and pairwise relative differences.
pairs=[("CHIRPS","IMERG","CHIRPS_mm","IMERG_mm"),("CHIRPS","MERRA2","CHIRPS_mm","MERRA2_mm"),("IMERG","MERRA2","IMERG_mm","MERRA2_mm")]
month_rows=[]
for month,g in z.groupby("month"):
 row={"month":month,"n_locations":len(g)}
 for a,b,ca,cb in pairs:
  row[f"{a}_{b}_pearson_r"]=g[ca].corr(g[cb]); row[f"{a}_{b}_spearman_r"]=g[ca].corr(g[cb],method="spearman")
  row[f"{a}_{b}_median_ratio"]=np.median(g[ca]/g[cb].replace(0,np.nan)); row[f"{a}_{b}_median_difference_mm"]=np.median(g[ca]-g[cb])
 month_rows.append(row)
monthly=pd.DataFrame(month_rows); monthly.to_csv(D/"chirps_imerg_merra2_three_product_monthly_metrics.csv",index=False)
# Product-relative spatial anomalies; identify locations where all products place rain above/below their own monthly spatial median.
for prod,col in [("CHIRPS","CHIRPS_mm"),("IMERG","IMERG_mm"),("MERRA2","MERRA2_mm")]:
 z[f"{prod}_relative_to_spatial_median"]=z.groupby("month")[col].transform(lambda x:x/x.median() if x.median()!=0 else np.nan)
 z[f"{prod}_above_spatial_median"]=z[f"{prod}_relative_to_spatial_median"]>1
flags=z[["CHIRPS_above_spatial_median","IMERG_above_spatial_median","MERRA2_above_spatial_median"]]
z["consensus_class"]=np.select([flags.all(axis=1),(~flags).all(axis=1)], ["all_three_above_monthly_median","all_three_below_or_equal_monthly_median"],default="mixed_product_spatial_signal")
z["relative_spread_max_min"]=z[["CHIRPS_relative_to_spatial_median","IMERG_relative_to_spatial_median","MERRA2_relative_to_spatial_median"]].max(axis=1)-z[["CHIRPS_relative_to_spatial_median","IMERG_relative_to_spatial_median","MERRA2_relative_to_spatial_median"]].min(axis=1)
z.to_csv(D/"chirps_imerg_merra2_three_product_point_month.csv",index=False)
# Location-level summaries over the 15 selected months.
loc=z.groupby(["lon","lat"]).agg(months=("month","nunique"),all_three_above_count=("consensus_class",lambda x:(x=="all_three_above_monthly_median").sum()),all_three_below_count=("consensus_class",lambda x:(x=="all_three_below_or_equal_monthly_median").sum()),mixed_count=("consensus_class",lambda x:(x=="mixed_product_spatial_signal").sum()),median_relative_spread=("relative_spread_max_min","median"),median_chirps=("CHIRPS_mm","median"),median_imerg=("IMERG_mm","median"),median_merra2=("MERRA2_mm","median")).reset_index()
loc.to_csv(D/"chirps_imerg_merra2_three_product_location_summary.csv",index=False)
# Overall descriptive summaries; repeated locations/months are not independent.
summary=[]
for prod in ["CHIRPS","IMERG","MERRA2"]:
 summary.append({"product":prod,"n_point_months":len(z),"median_monthly_mm":z[f"{prod}_mm"].median(),"mean_monthly_mm":z[f"{prod}_mm"].mean()})
pd.DataFrame(summary).to_csv(D/"chirps_imerg_merra2_three_product_value_summary.csv",index=False)
print("PANEL",len(z),"locations",z[["lon","lat"]].drop_duplicates().shape[0],"months",z.month.nunique(),"nearest max deg",dist.max())
print("CHIRPS cross-table max abs diff",float((z.CHIRPS_mm-z.chirps_mm_imerg).abs().max()))
print("MONTHLY PAIRWISE MEDIAN CORRELATIONS")
for a,b,_,_ in pairs: print(a,b,"Pearson",monthly[f"{a}_{b}_pearson_r"].median(),"Spearman",monthly[f"{a}_{b}_spearman_r"].median(),"range Pearson",monthly[f"{a}_{b}_pearson_r"].min(),monthly[f"{a}_{b}_pearson_r"].max(),"median ratio",monthly[f"{a}_{b}_median_ratio"].median())
print("Consensus counts",z.consensus_class.value_counts().to_dict())
print("Consensus shares",z.consensus_class.value_counts(normalize=True).to_dict())
print("Location median relative spread",loc.median_relative_spread.describe().to_dict())
print("Product medians",{k:float(z[k+"_mm"].median()) for k in ["CHIRPS","IMERG","MERRA2"]})
