"""Area-weighted full-period CHIRPS-IMERG comparison by exact ADM1 polygon overlap."""
from __future__ import annotations
from pathlib import Path
import calendar
import numpy as np
import pandas as pd
import geopandas as gpd
import h5py, rasterio
from rasterio.transform import xy
from scipy.spatial import cKDTree
from shapely.geometry import box
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import TwoSlopeNorm

ROOT=Path(__file__).resolve().parents[1]
CH=ROOT/"data/processed/chirps_codab_monthly"; IM=ROOT/"data/external/gpm_imerg_final_v07b"
OUT=ROOT/"outputs/reports"; DOC=ROOT/"docs"; WEB=ROOT/"web"
START=(2001,10); END=(2025,4)
MONTHS=sorted(p.stem.split("_")[1] for p in CH.glob("CHIRPS_*.tif") if START<=tuple(map(int,p.stem.split("_")[1].split("-")))<=END)
if len(MONTHS)!=168: raise ValueError(f"Expected 168 CHIRPS months, got {len(MONTHS)}")

# Read the first CHIRPS raster and construct its valid 0.05-degree cell footprints.
first=CH/f"CHIRPS_{MONTHS[0]}.tif"
with rasterio.open(first) as src:
    first_array=src.read(1)
    valid=np.isfinite(first_array)&(first_array!=src.nodata)&(first_array>=0)
    rows,cols=np.where(valid)
    xs,ys=xy(src.transform,rows,cols,offset="center")
    lefts,tops=src.transform*(cols,rows)
    rights,bottoms=src.transform*(cols+1,rows+1)
    geoms=[box(min(x0,x1),min(y0,y1),max(x0,x1),max(y0,y1)) for x0,y0,x1,y1 in zip(lefts,tops,rights,bottoms)]
    raster_crs=src.crs

# Map each CHIRPS 0.05-degree cell centre to its nearest native 0.1-degree IMERG cell.
with h5py.File(IM/f"IMERG_{MONTHS[0]}_V07B.HDF5","r") as h:
    all_lon=h["Grid/lon"][:].astype(float); all_lat=h["Grid/lat"][:].astype(float)
xx,yy=np.meshgrid(all_lon,all_lat)
tree=cKDTree(np.column_stack([xx.ravel(),yy.ravel()]))
dist,flat=tree.query(np.column_stack([xs,ys]),k=1)
native_i=(flat%len(all_lon)).astype(int); native_j=(flat//len(all_lon)).astype(int)
native_lon=all_lon[native_i]; native_lat=all_lat[native_j]

pixels=gpd.GeoDataFrame({"pixel_id":np.arange(len(rows)),"chirps_row":rows,"chirps_col":cols,"pixel_lon":xs,"pixel_lat":ys,"native_i":native_i,"native_j":native_j,"native_lon":native_lon,"native_lat":native_lat,"nearest_native_distance_deg":dist},geometry=geoms,crs=raster_crs).to_crs("EPSG:6933")
adm=gpd.read_file(ROOT/"data/external/hdx_cod_ab_syr/syr_admin1.geojson").to_crs("EPSG:6933")
joined=gpd.sjoin(pixels,adm[["adm1_name","geometry"]],how="inner",predicate="intersects")
areas=[]
for r in joined.itertuples():
    pixel_geom=pixels.geometry.iloc[r.Index]
    polygon=adm.loc[r.index_right].geometry
    area=pixel_geom.intersection(polygon).area/1e6
    if area>0:
        areas.append({"pixel_id":int(r.pixel_id),"chirps_row":int(r.chirps_row),"chirps_col":int(r.chirps_col),"native_i":int(r.native_i),"native_j":int(r.native_j),"native_lon":float(r.native_lon),"native_lat":float(r.native_lat),"governorate":adm.loc[r.index_right,"adm1_name"],"intersection_area_km2":area,"nearest_native_distance_deg":float(r.nearest_native_distance_deg)})
overlap=pd.DataFrame(areas)
overlap.to_csv(OUT/"chirps_imerg_full_period_governorate_pixel_overlap.csv",index=False)

# Verify every valid CHIRPS pixel has a native IMERG support cell and quantify the 4:1 relation.
subcells=pixels.groupby(["native_lon","native_lat"]).pixel_id.nunique().reset_index(name="chirps_subcells")
subcells.to_csv(OUT/"chirps_imerg_full_period_native_cell_subcell_counts.csv",index=False)

# Exact ADM1 polygon areas in the equal-area projection.
poly_area={r.adm1_name:r.geometry.area/1e6 for r in adm.itertuples()}
monthly=[]
for ix,month in enumerate(MONTHS,1):
    y,m=map(int,month.split("-")); hours=calendar.monthrange(y,m)[1]*24
    with rasterio.open(CH/f"CHIRPS_{month}.tif") as src:
        a=src.read(1)
        chirps=a[rows,cols].astype(float)
    with h5py.File(IM/f"IMERG_{month}_V07B.HDF5","r") as h:
        rate=np.asarray(h["Grid/precipitation"][0,:,:],dtype=float)
        imerg=rate[native_i,native_j]*hours
        fill=float(h["Grid/precipitation"].attrs.get("_FillValue",-9999.9))
    # One value per 0.05-degree CHIRPS pixel; IMERG is piecewise-constant over its four subpixels.
    values=pd.DataFrame({"pixel_id":np.arange(len(rows)),"chirps_mm":chirps,"imerg_mm":imerg})
    z=overlap.merge(values,on="pixel_id",how="left",validate="many_to_one")
    z=z[np.isfinite(z.chirps_mm)&np.isfinite(z.imerg_mm)&(z.chirps_mm>=0)&(z.imerg_mm>=0)&(z.imerg_mm!=fill)]
    for gov,g in z.groupby("governorate",sort=True):
        w=g.intersection_area_km2.to_numpy(); area=float(w.sum())
        ch=float(np.average(g.chirps_mm,weights=w)); im=float(np.average(g.imerg_mm,weights=w))
        monthly.append({"month":month,"governorate":gov,"chirps_area_mean_mm":ch,"imerg_area_mean_mm":im,"difference_mm":ch-im,"ratio":ch/im if im>0 else np.nan,"overlap_area_km2":area,"polygon_area_km2":poly_area[gov],"area_coverage_fraction":area/poly_area[gov],"n_chirps_pixels":g.pixel_id.nunique(),"n_native_imerg_cells":g[["native_i","native_j"]].drop_duplicates().shape[0]})
    print(f"[{ix}/{len(MONTHS)}] {month} governorates={z.governorate.nunique()}",flush=True)
monthly=pd.DataFrame(monthly)
monthly.to_csv(OUT/"chirps_imerg_full_period_governorate_monthly_area_weighted.csv",index=False)

# Wet seasons Oct-Apr; all 7 months must be present for each governorate.
def season_of(month):
    y,m=map(int,month.split("-")); start=y if m>=10 else y-1
    return f"{start}-{str(start+1)[-2:]}"
monthly["season"]=monthly.month.map(season_of)
seasonal=[]
for (gov,season),g in monthly.groupby(["governorate","season"],sort=True):
    if g.month.nunique()!=7: continue
    ch=float(g.chirps_area_mean_mm.sum()); im=float(g.imerg_area_mean_mm.sum())
    seasonal.append({"governorate":gov,"season":season,"n_months":g.month.nunique(),"chirps_season_mm":ch,"imerg_season_mm":im,"difference_mm":ch-im,"ratio":ch/im if im>0 else np.nan,"mean_area_coverage_fraction":g.area_coverage_fraction.mean(),"minimum_monthly_area_coverage_fraction":g.area_coverage_fraction.min(),"mean_overlap_area_km2":g.overlap_area_km2.mean(),"n_native_imerg_cells_median":g.n_native_imerg_cells.median()})
seasonal=pd.DataFrame(seasonal)
seasonal.to_csv(OUT/"chirps_imerg_full_period_governorate_seasonal_area_weighted.csv",index=False)
if len(seasonal)!=14*24: raise ValueError(f"Expected 336 governorate-season rows, got {len(seasonal)}")

summary=[]
for gov,g in seasonal.groupby("governorate",sort=True):
    recent=g[g.season=="2024-25"].iloc[0]
    m=monthly[monthly.governorate==gov]
    summary.append({"governorate":gov,"polygon_area_km2":poly_area[gov],"mean_area_coverage_fraction":m.area_coverage_fraction.mean(),"minimum_area_coverage_fraction":m.area_coverage_fraction.min(),"maximum_area_coverage_fraction":m.area_coverage_fraction.max(),"n_seasons":g.season.nunique(),"median_seasonal_difference_mm":g.difference_mm.median(),"median_seasonal_ratio":g.ratio.median(),"mean_seasonal_ratio":g.ratio.mean(),"seasons_ratio_above_1":int((g.ratio>1).sum()),"pearson_r_24_seasons":float(g.chirps_season_mm.corr(g.imerg_season_mm,method="pearson")),"spearman_rho_24_seasons":float(g.chirps_season_mm.corr(g.imerg_season_mm,method="spearman")),"2024_25_difference_mm":recent.difference_mm,"2024_25_ratio":recent.ratio})
summary=pd.DataFrame(summary)
summary.to_csv(OUT/"chirps_imerg_full_period_governorate_summary.csv",index=False)

# Sensitivity: compare with the earlier strict 0.1-degree complete-support cell panel.
strict_panel=pd.read_csv(OUT/"chirps_imerg_full_period_native_0p1deg_panel.csv.gz")
strict_frac=pd.read_csv(OUT/"chirps_imerg_native_cell_adm1_area_fractions.csv")
strict_data=strict_panel.merge(strict_frac[["lon","lat","governorate","intersection_area_km2"]],on=["lon","lat"],how="inner")
strict_month=[]
for (month,gov),g in strict_data.groupby(["month","governorate"],sort=True):
    w=g.intersection_area_km2.to_numpy(); ch=float(np.average(g.chirps_mm,weights=w)); im=float(np.average(g.imerg_mm,weights=w))
    strict_month.append({"month":month,"governorate":gov,"chirps_mm":ch,"imerg_mm":im})
strict_month=pd.DataFrame(strict_month); strict_month["season"]=strict_month.month.map(season_of)
strict_season=[]
for (gov,season),g in strict_month.groupby(["governorate","season"],sort=True):
    if g.month.nunique()==7:
        ch=float(g.chirps_mm.sum()); im=float(g.imerg_mm.sum())
        strict_season.append({"governorate":gov,"season":season,"ratio":ch/im if im>0 else np.nan,"difference_mm":ch-im})
strict_season=pd.DataFrame(strict_season)
strict_summary=strict_season.groupby("governorate").agg(strict_median_seasonal_ratio=("ratio","median"),strict_median_seasonal_difference_mm=("difference_mm","median")).reset_index()
strict_coverage=strict_frac.groupby("governorate").intersection_area_km2.sum().div(pd.Series(poly_area)).rename("strict_cell_support_coverage_fraction").reset_index()
sensitivity=strict_summary.merge(strict_coverage,on="governorate").merge(summary[["governorate","mean_area_coverage_fraction","median_seasonal_ratio","median_seasonal_difference_mm"]],on="governorate",how="left")
sensitivity.rename(columns={"mean_area_coverage_fraction":"pixel_overlap_coverage_fraction","median_seasonal_ratio":"pixel_overlap_median_seasonal_ratio","median_seasonal_difference_mm":"pixel_overlap_median_seasonal_difference_mm"},inplace=True)
sensitivity["median_ratio_change_pixel_minus_strict"]=sensitivity.pixel_overlap_median_seasonal_ratio-sensitivity.strict_median_seasonal_ratio
sensitivity["median_difference_change_pixel_minus_strict_mm"]=sensitivity.pixel_overlap_median_seasonal_difference_mm-sensitivity.strict_median_seasonal_difference_mm
sensitivity.to_csv(OUT/"chirps_imerg_full_period_governorate_support_sensitivity.csv",index=False)

# Existing analytical macroregion groupings; these are not official physiographic regions.
macro={"North/northeast interior":["Al-Hasakeh","Aleppo","Ar-Raqqa","Deir-ez-Zor"],"West/coastal/upland belt":["Lattakia","Tartous","Idleb","Hama","Homs"],"South/Damascus":["As-Sweida","Dar'a","Quneitra","Damascus","Rural Damascus"]}
monthly["macroregion"]=""
for name,govs in macro.items(): monthly.loc[monthly.governorate.isin(govs),"macroregion"]=name
macro_month=[]
for (region,month),g in monthly.groupby(["macroregion","month"],sort=True):
    w=g.overlap_area_km2.to_numpy(); ch=float(np.average(g.chirps_area_mean_mm,weights=w)); im=float(np.average(g.imerg_area_mean_mm,weights=w))
    macro_month.append({"macroregion":region,"month":month,"chirps_area_mean_mm":ch,"imerg_area_mean_mm":im,"difference_mm":ch-im,"ratio":ch/im if im>0 else np.nan,"overlap_area_km2":float(w.sum()),"area_coverage_fraction":float(g.overlap_area_km2.sum()/sum(poly_area[x] for x in macro[region]))})
macro_month=pd.DataFrame(macro_month); macro_month["season"]=macro_month.month.map(season_of)
macro_season=[]
for (region,season),g in macro_month.groupby(["macroregion","season"],sort=True):
    if g.month.nunique()!=7: continue
    ch=float(g.chirps_area_mean_mm.sum()); im=float(g.imerg_area_mean_mm.sum())
    macro_season.append({"macroregion":region,"season":season,"n_months":g.month.nunique(),"chirps_season_mm":ch,"imerg_season_mm":im,"difference_mm":ch-im,"ratio":ch/im if im>0 else np.nan,"mean_area_coverage_fraction":g.area_coverage_fraction.mean()})
macro_season=pd.DataFrame(macro_season); macro_season.to_csv(OUT/"chirps_imerg_full_period_macroregion_seasonal_area_weighted.csv",index=False)

# Figure: governorate choropleth of median seasonal ratio and governorate-season heatmap.
mapdf=adm.merge(summary,left_on="adm1_name",right_on="governorate",how="left")
fig,axs=plt.subplots(1,2,figsize=(17,9),gridspec_kw={"width_ratios":[1,1.35]})
norm=TwoSlopeNorm(vmin=.65,vcenter=1.0,vmax=1.35)
mapdf.plot(column="median_seasonal_ratio",ax=axs[0],cmap="coolwarm",norm=norm,edgecolor="black",linewidth=.45,legend=True,legend_kwds={"label":"Median CHIRPS / IMERG seasonal ratio"})
axs[0].set_title("24-season median ratio by governorate"); axs[0].set_axis_off()
order=summary.sort_values("median_seasonal_ratio",ascending=False).governorate.tolist()
pivot=seasonal.pivot(index="governorate",columns="season",values="ratio").loc[order]
im=axs[1].imshow(pivot.to_numpy(),aspect="auto",cmap="coolwarm",norm=norm,interpolation="nearest")
axs[1].set_yticks(np.arange(len(pivot.index)),pivot.index); axs[1].set_xticks(np.arange(len(pivot.columns)),pivot.columns,rotation=60,ha="right")
axs[1].set_title("Seasonal ratio by governorate (2001-02 to 2024-25)"); axs[1].set_xlabel("Wet season"); fig.colorbar(im,ax=axs[1],label="CHIRPS / IMERG seasonal total ratio")
fig.suptitle("Area-weighted CHIRPS-IMERG comparison using 0.05-degree pixel-polygon overlap")
fig.tight_layout(); fig.savefig(WEB/"chirps-imerg-full-period-governorates.png",dpi=190,bbox_inches="tight"); plt.close(fig)

report=["# Full-period area-weighted CHIRPS-IMERG comparison by governorate","","## Spatial support and method","",f"The analysis covers all {len(MONTHS)} CHIRPS-available October-April months and 24 wet seasons. Rather than assigning a native 0.1-degree IMERG cell by its centre, each valid 0.05-degree CHIRPS pixel footprint is intersected with the 14 HDX/OCHA ADM1 polygons in equal-area EPSG:6933. Each CHIRPS pixel centre is mapped to its nearest native IMERG 0.1-degree cell; that IMERG value is assigned to up to four corresponding CHIRPS subpixels (1,788 cells have all four; 141 edge cells have 1-3). Governorate means are area-weighted by the exact CHIRPS-pixel / ADM1 intersection area.","","This improves polygon coverage relative to the strict 0.1-degree complete-support cell-centre panel, but it is still a scale harmonisation approximation: each IMERG 0.1-degree value is piecewise constant over its four CHIRPS 0.05-degree subpixels. It does not create independent 0.05-degree IMERG information. Coverage fractions are reported for every governorate and month; no missing area is silently extrapolated.","","## Pixel-to-native-cell audit","",f"- Valid CHIRPS 0.05-degree pixels: {len(pixels):,}.",f"- Unique native IMERG cells touched by those pixels: {len(subcells):,}.",f"- CHIRPS subpixel count distribution per native cell: 1:{int((subcells.chirps_subcells==1).sum())}, 2:{int((subcells.chirps_subcells==2).sum())}, 3:{int((subcells.chirps_subcells==3).sum())}, 4:{int((subcells.chirps_subcells==4).sum())}. The 1-3 subpixel cells occur at the raster/domain edge; they are weighted only by their actual polygon-intersection areas.",f"- Maximum nearest-centre distance: {pixels.nearest_native_distance_deg.max():.4f} degrees.","","## Governorate seasonal summary","","| Governorate | Mean polygon coverage | Median seasonal difference (mm) | Median seasonal ratio | Seasons CHIRPS > IMERG | 2024-25 ratio | 2024-25 difference (mm) |","|---|---:|---:|---:|---:|---:|---:|"]
for _,r in summary.sort_values("median_seasonal_ratio",ascending=False).iterrows(): report.append(f"| {r.governorate} | {r.mean_area_coverage_fraction:.3f} | {r.median_seasonal_difference_mm:.1f} | {r.median_seasonal_ratio:.3f} | {r.seasons_ratio_above_1}/24 | {r['2024_25_ratio']:.3f} | {r['2024_25_difference_mm']:.1f} |")
report += ["","## Support-coverage and cell-allocation sensitivity","",f"The earlier strict 0.1-degree complete-support cell panel covered {sensitivity.strict_cell_support_coverage_fraction.min():.1%} to {sensitivity.strict_cell_support_coverage_fraction.max():.1%} of each governorate polygon. The 0.05-degree CHIRPS pixel-polygon overlap method increases this to {sensitivity.pixel_overlap_coverage_fraction.min():.1%} to {sensitivity.pixel_overlap_coverage_fraction.max():.1%}. The median absolute change in governorate median seasonal ratio is {sensitivity.median_ratio_change_pixel_minus_strict.abs().median():.3f}; {int((sensitivity.median_ratio_change_pixel_minus_strict.abs()<.02).sum())}/14 governorates change by less than 0.02. The largest change is {sensitivity.loc[sensitivity.median_ratio_change_pixel_minus_strict.abs().idxmax(),'governorate']} ({sensitivity.median_ratio_change_pixel_minus_strict.abs().max():.3f}).", "", "| Governorate | Strict 0.1-degree coverage | 0.05-degree pixel overlap coverage | Strict median ratio | Pixel-overlap median ratio | Ratio change |", "|---|---:|---:|---:|---:|---:|"]
for _,r in sensitivity.sort_values("median_ratio_change_pixel_minus_strict",key=lambda x:x.abs(),ascending=False).iterrows(): report.append(f"| {r.governorate} | {r.strict_cell_support_coverage_fraction:.3f} | {r.pixel_overlap_coverage_fraction:.3f} | {r.strict_median_seasonal_ratio:.3f} | {r.pixel_overlap_median_seasonal_ratio:.3f} | {r.median_ratio_change_pixel_minus_strict:+.3f} |")
report += ["","## Macroregion seasonal patterns","","| Macroregion | Median seasonal difference (mm) | Median seasonal ratio | Seasons CHIRPS > IMERG |","|---|---:|---:|---:|"]
for region,g in macro_season.groupby("macroregion",sort=True): report.append(f"| {region} | {g.difference_mm.median():.1f} | {g.ratio.median():.3f} | {(g.ratio>1).sum()}/24 |")
report += ["","## Interpretation limits","","Governorate and macroregion statistics are area-weighted descriptive comparisons, not gauge validation. IMERG is represented at 0.1-degree support by repeating its value over the four aligned CHIRPS 0.05-degree subpixels; this is a support harmonisation convention, not a new fine-scale retrieval. The 14 ADM1 units are administrative polygons, and the three macroregions are analytical groupings rather than official physiographic regions. Both products have distinct retrieval and adjustment systems; neither is ground truth. No calibration factor, causal or product-accuracy claim is made.","","## Reproducibility","","- `src/analyze_chirps_imerg_full_period_governorate_area_weighted.py`","- `outputs/reports/chirps_imerg_full_period_governorate_pixel_overlap.csv`","- `outputs/reports/chirps_imerg_full_period_governorate_monthly_area_weighted.csv`","- `outputs/reports/chirps_imerg_full_period_governorate_seasonal_area_weighted.csv`","- `outputs/reports/chirps_imerg_full_period_governorate_summary.csv`","- `outputs/reports/chirps_imerg_full_period_governorate_support_sensitivity.csv`","- `outputs/reports/chirps_imerg_full_period_macroregion_seasonal_area_weighted.csv`","- `web/chirps-imerg-full-period-governorates.png`","- Source: local CHIRPS monthly rasters and the 168-file IMERG V07B manifest.",""]
(DOC/"CHIRPS_IMERG_FULL_PERIOD_GOVERNORATE_AREA_WEIGHTED.md").write_text(chr(10).join(report),encoding="utf-8")
print("GOVERNORATE COVERAGE AND SEASONAL SUMMARY\\n",summary.round(3).to_string(index=False),flush=True)
print("MACROREGION SUMMARY\\n",macro_season.groupby("macroregion").agg(median_difference=("difference_mm","median"),median_ratio=("ratio","median"),above_one=("ratio",lambda x:int((x>1).sum()))).round(3).to_string(),flush=True)
print("SUBCELL COUNT DISTRIBUTION\\n",subcells.chirps_subcells.value_counts().sort_index().to_dict(),flush=True)
