from pathlib import Path
import calendar, h5py, numpy as np, pandas as pd
from scipy.interpolate import RegularGridInterpolator
D=Path("outputs/reports"); CACHE=Path("data/external/gpm_imerg_final_v07b")
base=pd.read_csv(D/"chirps_nasa_power_merra2_point_month_comparison.csv")
pts=base[["lon","lat"]].drop_duplicates().sort_values(["lat","lon"]).reset_index(drop=True)
months=sorted(pd.read_csv(D/"chirps_imerg_spatial_comparison_15months_full_syria.csv",usecols=["month"]).month.unique()); rows=[]
for month in months:
 f=CACHE/f"IMERG_{month}_V07B.HDF5"
 if not f.exists(): continue
 year,mon=map(int,month.split("-")); days=calendar.monthrange(year,mon)[1]
 with h5py.File(f,"r") as h:
  g=h["Grid"]; lon=np.asarray(g["lon"][:],dtype="float64"); lat=np.asarray(g["lat"][:],dtype="float64")
  rate=np.asarray(g["precipitation"][0,:,:],dtype="float64")
  fill=float(g["precipitation"].attrs.get("_FillValue",-9999.9))
  rate[~np.isfinite(rate)|(rate==fill)|(rate<0)]=np.nan
  # Dataset dimensions are [longitude, latitude], as recorded in HDF5 DimensionNames.
  interp=RegularGridInterpolator((lon,lat),rate,method="linear",bounds_error=True)
  xy=pts[["lon","lat"]].to_numpy()
  bilinear=interp(xy)*days*24
  ix=np.abs(lon[:,None]-xy[:,0]).argmin(axis=0); iy=np.abs(lat[:,None]-xy[:,1]).argmin(axis=0)
  nearest=rate[ix,iy]*days*24
  # Reproduce the legacy nearest-cell sampling from the nearest CHIRPS pixel centre.
  ch=Path("data/processed/chirps_codab_monthly")/f"CHIRPS_{month}.tif"
  import rasterio
  with rasterio.open(ch) as ds:
   tr=ds.transform; cc=np.rint((xy[:,0]-tr.c)/tr.a-.5).astype(int); rr=np.rint((xy[:,1]-tr.f)/tr.e-.5).astype(int)
   centre_lon=tr.c+tr.a*(cc+.5); centre_lat=tr.f+tr.e*(rr+.5)
  ix2=np.abs(lon[:,None]-centre_lon).argmin(axis=0); iy2=np.abs(lat[:,None]-centre_lat).argmin(axis=0)
  legacy=rate[ix2,iy2]*days*24
 for j,pt in enumerate(pts.itertuples(index=False)):
  rows.append({"lon":pt.lon,"lat":pt.lat,"month":month,"imerg_nearest_lattice_mm":nearest[j],"imerg_bilinear_lattice_mm":bilinear[j],"imerg_nearest_chirps_cell_mm":legacy[j]})
d=pd.DataFrame(rows)
if len(d)!=len(pts)*len(months) or d.isna().any().any(): raise ValueError(f"Unexpected incomplete interpolation panel: {d.shape}, nulls={d.isna().sum().to_dict()}")
legacy=pd.read_csv(D/"chirps_imerg_merra2_three_product_point_month.csv",usecols=["lon","lat","month","IMERG_mm"]).rename(columns={"IMERG_mm":"imerg_mm"})
base=base.merge(d,on=["lon","lat","month"],validate="one_to_one").merge(legacy,on=["lon","lat","month"],validate="one_to_one")
base.to_csv(D/"chirps_imerg_merra2_imerg_interpolation_sensitivity.csv",index=False)
summary=[]
for method,col in [("nearest_at_0.5deg_sample","imerg_nearest_lattice_mm"),("bilinear_at_0.5deg_sample","imerg_bilinear_lattice_mm"),("nearest_at_CHIRPS_cell_centre","imerg_nearest_chirps_cell_mm")]:
 monthly=[]
 for month,g in base.groupby("month"):
  monthly.append({"month":month,"CHIRPS_IMERG_pearson":g.chirps_mm.corr(g[col]),"CHIRPS_IMERG_spearman":g.chirps_mm.corr(g[col],method="spearman"),"IMERG_MERRA2_pearson":g[col].corr(g.power_precip_mm),"IMERG_MERRA2_spearman":g[col].corr(g.power_precip_mm,method="spearman"),"CHIRPS_IMERG_median_ratio":np.median(g.chirps_mm/g[col].replace(0,np.nan)),"IMERG_MERRA2_median_ratio":np.median(g[col]/g.power_precip_mm.replace(0,np.nan))})
 q=pd.DataFrame(monthly)
 summary.append({"sampling_method":method,"n_months":len(q),"median_CHIRPS_IMERG_pearson":q.CHIRPS_IMERG_pearson.median(),"median_CHIRPS_IMERG_spearman":q.CHIRPS_IMERG_spearman.median(),"median_IMERG_MERRA2_pearson":q.IMERG_MERRA2_pearson.median(),"median_IMERG_MERRA2_spearman":q.IMERG_MERRA2_spearman.median(),"median_monthly_CHIRPS_IMERG_ratio":q.CHIRPS_IMERG_median_ratio.median(),"median_monthly_IMERG_MERRA2_ratio":q.IMERG_MERRA2_median_ratio.median(),"median_absolute_change_vs_legacy_mm":float(np.median(np.abs(base[col]-base.imerg_mm)))})
 q.to_csv(D/f"chirps_imerg_merra2_{method.replace('.','p')}_monthly_metrics.csv",index=False)
pd.DataFrame(summary).to_csv(D/"chirps_imerg_merra2_imerg_interpolation_sensitivity_summary.csv",index=False)
print("Panel",len(d),"months",len(months),"points",len(pts));print(pd.DataFrame(summary).to_string(index=False))
print("Bilinear vs legacy IMERG median abs diff",np.median(np.abs(base.imerg_bilinear_lattice_mm-base.imerg_mm)),"95th pct",np.quantile(np.abs(base.imerg_bilinear_lattice_mm-base.imerg_mm),.95))
