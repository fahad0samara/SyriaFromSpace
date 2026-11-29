from pathlib import Path
import pandas as pd, numpy as np
D=Path("outputs/reports")
d=pd.read_csv(D/"chirps_nasa_power_merra2_point_month_comparison.csv")
d["year"]=d.month.str[:4].astype(int); d["month_number"]=d.month.str[5:7].astype(int)
if set(d.month_number.unique()) != {1,2,3,4,10,11,12}: raise ValueError("Expected Oct-Apr CHIRPS coverage only")
if d.groupby("month").size().ne(76).any() or d.month.nunique()!=168: raise ValueError("Incomplete paired panel")
d["season_year"]=np.where(d.month_number>=10,d.year+1,d.year).astype(int)
s=d.groupby(["season_year","lon","lat"]).agg(n_months=("month","size"),chirps_total_mm=("chirps_mm","sum"),merra2_total_mm=("power_precip_mm","sum")).reset_index()
if s.n_months.ne(7).any() or s.season_year.nunique()!=24: raise ValueError("Incomplete wet season")
s["difference_mm"]=s.chirps_total_mm-s.merra2_total_mm; s["ratio"]=s.chirps_total_mm/s.merra2_total_mm.replace(0,np.nan)
s.to_csv(D/"chirps_merra2_wet_season_point_totals.csv",index=False)
rows=[]
for y,g in s.groupby("season_year"):
 rows.append({"season_year":y,"n_points":len(g),"pearson_r":g.chirps_total_mm.corr(g.merra2_total_mm),"spearman_r":g.chirps_total_mm.corr(g.merra2_total_mm,method="spearman"),"median_ratio":g.ratio.median(),"median_difference_mm":g.difference_mm.median(),"mean_difference_mm":g.difference_mm.mean(),"chirps_spatial_mean_mm":g.chirps_total_mm.mean(),"merra2_spatial_mean_mm":g.merra2_total_mm.mean()})
m=pd.DataFrame(rows); m.to_csv(D/"chirps_merra2_wet_season_metrics.csv",index=False)
print("seasons",len(m),"point-seasons",len(s),"Pearson median/range",m.pearson_r.median(),m.pearson_r.min(),m.pearson_r.max(),"Spearman median",m.spearman_r.median())
print("median seasonal ratio",s.ratio.median(),"median difference",s.difference_mm.median(),"CHIRPS higher share",(s.difference_mm>0).mean())
print(m.to_string(index=False))
