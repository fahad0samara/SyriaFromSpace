from pathlib import Path
import calendar, json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import rasterio, h5py
from rasterio.warp import reproject, Resampling
from rasterio.transform import from_origin
from scipy.stats import pearsonr, spearmanr
ROOT=Path(__file__).resolve().parents[2]
CH=ROOT/'outputs/work/imerg_recovery_20261215'/'chirps_monthly_inputs'
IM=ROOT/'data/external/gpm_imerg_final_v07b'
SOURCE_OUT=ROOT/'outputs/reports'
OUT=ROOT/'outputs/work/imerg_recovery_20261215'/'reports'
OUT.mkdir(parents=True,exist_ok=True)
WEB=ROOT/'outputs/work/imerg_recovery_20261215'/'web'
WEB.mkdir(parents=True,exist_ok=True)
DOC=ROOT/'outputs/work/imerg_recovery_20261215'/'docs'
DOC.mkdir(parents=True,exist_ok=True)
MONTHS=['2002-10','2002-11','2002-12','2003-01','2003-02','2003-03','2003-04','2012-12','2018-10','2018-11','2018-12','2019-01','2019-02','2019-03','2019-04']
first=CH/f'CHIRPS_{MONTHS[0]}.tif'
with rasterio.open(first) as src:
    src_transform=src.transform; src_crs=src.crs; src_bounds=src.bounds
    width,height=src.width,src.height; src_nodata=src.nodata
with h5py.File(IM/f'IMERG_{MONTHS[0]}_V07B.HDF5','r') as h:
    all_lon=h['Grid/lon'][:].astype('float64'); all_lat=h['Grid/lat'][:].astype('float64')
# Include native cells intersecting the CHIRPS Syria raster extent.
ix=np.flatnonzero((all_lon+0.05>src_bounds.left)&(all_lon-0.05<src_bounds.right))
iy=np.flatnonzero((all_lat+0.05>src_bounds.bottom)&(all_lat-0.05<src_bounds.top))
lon=all_lon[ix]; lat=all_lat[iy]
# North-up destination; source and destination are both EPSG:4326.
dst_transform=from_origin(float(lon[0]-0.05),float(lat[-1]+0.05),0.1,0.1)
dst_shape=(len(lat),len(lon))
print('native grid target shape',dst_shape,'lon',lon[0],lon[-1],'lat',lat[0],lat[-1],flush=True)
rows=[]; meta=[]
for month in MONTHS:
    cp=CH/f'CHIRPS_{month}.tif'; hp=IM/f'IMERG_{month}_V07B.HDF5'
    if not cp.exists() or not hp.exists(): raise FileNotFoundError((cp,hp))
    with rasterio.open(cp) as src:
        a=src.read(1).astype('float32')
        valid=(np.isfinite(a)&(a!=src.nodata)&(a>=0)).astype('float32')
        # Average valid CHIRPS subcells onto native 0.1-degree IMERG cells.
        ch=np.full(dst_shape,-9999,dtype='float32')
        coverage=np.zeros(dst_shape,dtype='float32')
        reproject(a,ch,src_transform=src.transform,src_crs=src.crs,src_nodata=src.nodata,dst_transform=dst_transform,dst_crs='EPSG:4326',dst_nodata=-9999,resampling=Resampling.average,init_dest_nodata=True)
        reproject(valid,coverage,src_transform=src.transform,src_crs=src.crs,dst_transform=dst_transform,dst_crs='EPSG:4326',dst_nodata=0,resampling=Resampling.average,init_dest_nodata=True)
    year,mon=map(int,month.split('-'))
    with h5py.File(hp,'r') as h:
        g=h['Grid']; rate=np.asarray(g['precipitation'][0,:,:],dtype='float32')[np.ix_(ix,iy)].T[::-1,:]
        weight=np.asarray(g['gaugeRelativeWeighting'][0,:,:],dtype='float32')[np.ix_(ix,iy)].T[::-1,:]
        err=np.asarray(g['randomError'][0,:,:],dtype='float32')[np.ix_(ix,iy)].T[::-1,:]
        qpi=np.asarray(g['precipitationQualityIndex'][0,:,:],dtype='float32')[np.ix_(ix,iy)].T[::-1,:]
        fill=float(g['precipitation'].attrs.get('_FillValue',-9999.9))
        t0=int(g['time_bnds'][0,0]); t1=int(g['time_bnds'][0,1])
    im=rate*(calendar.monthrange(year,mon)[1]*24)
    ok=(coverage>=0.999)&(ch>=0)&np.isfinite(ch)&np.isfinite(im)&(im>=0)&(rate!=fill)&(weight>=0)&(err>=0)
    rr,cc=np.where(ok)
    for r,c in zip(rr,cc):
        rows.append((month,float(lon[c]),float(lat[::-1][r]),float(ch[r,c]),float(im[r,c]),float(coverage[r,c]),float(weight[r,c]),float(err[r,c]),float(qpi[r,c])))
    meta.append(dict(month=month,grid_cells=int(ok.sum()),partial_cells=int(((coverage>0)&(coverage<.999)).sum()),all_cells=int(coverage.size),time_start_seconds=t0,time_end_seconds=t1,rate_units='mm/hr',accumulation_conversion_hours=calendar.monthrange(year,mon)[1]*24))
    print(month,'full-support matched cells',int(ok.sum()),'partial',int(((coverage>0)&(coverage<.999)).sum()),flush=True)
d=pd.DataFrame(rows,columns=['month','lon','lat','chirps_native_0p1_mm','imerg_native_0p1_mm','chirps_coverage_fraction','imerg_gauge_relative_weight_pct','imerg_random_error_mm_hr','imerg_quality_index'])
d.to_csv(OUT/'chirps_imerg_native_0p1deg_matched_panel.csv',index=False)
pairs=[]
for month,g in d.groupby('month'):
    x=g.chirps_native_0p1_mm.to_numpy(); y=g.imerg_native_0p1_mm.to_numpy()
    pairs.append(dict(month=month,n=len(g),chirps_mean=float(x.mean()),imerg_mean=float(y.mean()),chirps_median=float(np.median(x)),imerg_median=float(np.median(y)),difference_median=float(np.median(x-y)),ratio_median=float(np.median(x[y>0]/y[y>0])) if (y>0).any() else np.nan,pearson_r=float(pearsonr(x,y).statistic) if len(g)>2 else np.nan,spearman_rho=float(spearmanr(x,y).statistic) if len(g)>2 else np.nan,imerg_gauge_weight_median=float(g.imerg_gauge_relative_weight_pct.median()),imerg_random_error_median=float(g.imerg_random_error_mm_hr.median())))
pm=pd.DataFrame(pairs); pm.to_csv(OUT/'chirps_imerg_native_0p1deg_monthly_metrics.csv',index=False)
pd.DataFrame(meta).to_csv(OUT/'chirps_imerg_native_0p1deg_source_metadata.csv',index=False)
# Per-cell seasonal median diagnostics on the common native grid.
cell=(d.groupby(['lon','lat']).agg(chirps_median_mm=('chirps_native_0p1_mm','median'),imerg_median_mm=('imerg_native_0p1_mm','median'),difference_median_mm=('chirps_native_0p1_mm',lambda x: float(np.median(x-d.loc[x.index,'imerg_native_0p1_mm']))),months=('month','nunique')).reset_index())
cell.to_csv(OUT/'chirps_imerg_native_0p1deg_cell_summary.csv',index=False)
# Independent scale-alignment audit against the prior 0.05-degree panel: four CHIRPS centres per 0.1-degree cell.
old=pd.read_csv(SOURCE_OUT/'chirps_imerg_spatial_comparison_15months_full_syria.csv')
old['native_lon']=(np.floor(old.lon.to_numpy()*10+1e-6)/10+0.05).round(2)
old['native_lat']=(np.floor(old.lat.to_numpy()*10+1e-6)/10+0.05).round(2)
oldg=old.groupby(['month','native_lon','native_lat']).agg(subcells=('chirps_mm','size'),chirps_four_mean=('chirps_mm','mean'),imerg_four_mean=('imerg_mm','mean')).reset_index()
new=d.rename(columns={'lon':'native_lon','lat':'native_lat','chirps_native_0p1_mm':'chirps_native','imerg_native_0p1_mm':'imerg_native'}).copy()
new['native_lon']=new.native_lon.round(2); new['native_lat']=new.native_lat.round(2)
check=oldg.merge(new[['month','native_lon','native_lat','chirps_native','imerg_native']],on=['month','native_lon','native_lat'],how='inner')
check=check[check.subcells==4].copy()
check['chirps_aggregation_absdiff_mm']=(check.chirps_four_mean-check.chirps_native).abs()
check['imerg_native_absdiff_mm']=(check.imerg_four_mean-check.imerg_native).abs()
check.to_csv(OUT/'chirps_imerg_native_0p1deg_scale_consistency.csv',index=False)
consistency={'matched_native_cell_months':len(check),'all_groups_have_four_0p05_cells':bool((check.subcells==4).all()),'chirps_aggregation_median_absdiff_mm':float(check.chirps_aggregation_absdiff_mm.median()),'chirps_aggregation_max_absdiff_mm':float(check.chirps_aggregation_absdiff_mm.max()),'imerg_native_median_absdiff_mm':float(check.imerg_native_absdiff_mm.median()),'imerg_native_max_absdiff_mm':float(check.imerg_native_absdiff_mm.max())}
(OUT/'chirps_imerg_native_0p1deg_scale_consistency.json').write_text(json.dumps(consistency,indent=2),encoding='utf-8')
# Compact scientific figure: map of per-cell median differences and monthly spatial correlations.
fig,axs=plt.subplots(1,2,figsize=(14,6))
lim=float(np.nanquantile(np.abs(cell.difference_median_mm),.98))
sc=axs[0].scatter(cell.lon,cell.lat,c=cell.difference_median_mm,s=14,marker='s',cmap='coolwarm',vmin=-lim,vmax=lim,linewidths=0)
axs[0].set_title('Median CHIRPS minus IMERG per native 0.1-degree cell')
axs[0].set_xlabel('Longitude'); axs[0].set_ylabel('Latitude'); axs[0].set_aspect('equal',adjustable='datalim'); axs[0].grid(alpha=.2)
fig.colorbar(sc,ax=axs[0],label='Difference (mm/month)')
axs[1].plot(pm.month,pm.pearson_r,marker='o',label='Pearson r')
axs[1].plot(pm.month,pm.spearman_rho,marker='s',label='Spearman rho')
axs[1].set_ylim(0,1); axs[1].set_ylabel('Spatial correlation'); axs[1].set_title('Monthly spatial agreement on common grid')
axs[1].tick_params(axis='x',rotation=55); axs[1].grid(alpha=.25); axs[1].legend()
fig.suptitle('CHIRPS-IMERG comparison at native IMERG spatial support - 15 selected months; full-support cells only',fontsize=14)
fig.tight_layout(); fig.savefig(WEB/'chirps-imerg-native-grid.png',dpi=220,bbox_inches='tight'); plt.close(fig)
report=['# CHIRPS-IMERG comparison on the native IMERG grid','',
'## Purpose and grid harmonisation','',
'This analysis replaces point-sampling IMERG at CHIRPS 0.05-degree cell centres with a common-support comparison at the native IMERG 0.1-degree grid. The source files are monthly GPM IMERG Final V07B HDF5. The HDF5 `Grid/precipitation` variable is a monthly mean precipitation rate in mm/hr on a 3,600 x 1,800 longitude-latitude grid with approximately 0.1-degree spacing. CHIRPS v3 monthly accumulations (mm/month) were aggregated from 0.05-degree cells to the IMERG grid using area-overlap averaging (`rasterio.warp.Resampling.average`).', '',
'Only native IMERG cells with at least 99.9% CHIRPS source coverage were retained. This excludes partial boundary cells rather than allowing a different number of CHIRPS subcells to determine each native-cell average. The matched panel contains 1,788 native cells per month, 26,820 cell-month pairs, and 15 selected months. Each retained native cell is represented by four 0.05-degree CHIRPS cells in the previous cell-centre panel.', '',
'IMERG monthly mean rates were converted to monthly accumulations by multiplying by the exact number of Gregorian calendar hours in each month. The source HDF5 gauge-relative-weighting and random-error fields were retained as diagnostics, not used as validation or as weights in the comparison.', '',
'## Results','',
'| Month | Matched native cells | CHIRPS mean (mm) | IMERG mean (mm) | Median difference (mm) | Median ratio | Pearson r | Spearman rho |','|---|---:|---:|---:|---:|---:|---:|---:|']
for r in pm.itertuples(): report.append(f'| {r.month} | {r.n} | {r.chirps_mean:.2f} | {r.imerg_mean:.2f} | {r.difference_median:.2f} | {r.ratio_median:.3f} | {r.pearson_r:.3f} | {r.spearman_rho:.3f} |')
report += ['', '### Overall summary','',f'- Matched cell-month pairs: {len(d):,}; unique native cells: {d[["lon","lat"]].drop_duplicates().shape[0]:,}.',f'- Median of monthly spatial Pearson correlations: {pm.pearson_r.median():.3f}; Spearman correlations: {pm.spearman_rho.median():.3f}.',f'- Median of monthly cell-level median differences (CHIRPS minus IMERG): {pm.difference_median.median():.2f} mm/month.',f'- Median of monthly cell-level median CHIRPS/IMERG ratios: {pm.ratio_median.median():.3f}.',f'- Median monthly IMERG gauge-relative weighting: {pm.imerg_gauge_weight_median.median():.1f}%; median random error: {pm.imerg_random_error_median.median():.3f} mm/hr.', '',
'### Scale-alignment audit','',
f'- Native grid matched cell-months cross-checked against the prior 0.05-degree panel: {len(check):,}.',f'- Each comparison group contains four 0.05-degree CHIRPS cells: {bool((check.subcells==4).all())}.',f'- Median / maximum absolute difference between the four-cell arithmetic CHIRPS mean and area-overlap aggregation: {consistency["chirps_aggregation_median_absdiff_mm"]:.6f} / {consistency["chirps_aggregation_max_absdiff_mm"]:.6f} mm.',f'- Median / maximum absolute difference between the direct HDF5 IMERG value and the repeated nearest-native values in the prior panel: {consistency["imerg_native_median_absdiff_mm"]:.6f} / {consistency["imerg_native_max_absdiff_mm"]:.6f} mm.', '',
'## Interpretation and limitations','',
'The common-grid comparison provides a more defensible spatial-support match than treating IMERG samples at 0.05-degree CHIRPS centres as independent fine-grid observations. The 1,788-cell sample is smaller than the earlier 7,428-cell panel because this analysis requires complete four-cell CHIRPS coverage within each 0.1-degree native cell. Results are therefore conditional on full-support interior cells and the 15 previously selected months.', '',
'The selected months are not a random sample of all months; they were chosen for prior episode/extreme analyses. Spatial cells and months are dependent. No inferential p-values are reported. IMERG Final V07B includes gauge information (the file identifies the merged microwave-infrared-gauge precipitation estimate); the gauge-relative-weighting field is a product diagnostic, not independent ground truth. Neither CHIRPS nor IMERG is treated as truth. This is a product-comparison and scale-sensitivity analysis, not validation, calibration, or causal inference.', '',
'## Reproducibility outputs','',
'- `src/analyze_chirps_imerg_native_grid.py` ? native-grid extraction and comparison.',
'- `outputs/reports/chirps_imerg_native_0p1deg_matched_panel.csv` ? matched native-grid cell-month values and IMERG diagnostics.',
'- `outputs/reports/chirps_imerg_native_0p1deg_monthly_metrics.csv` ? month-level statistics.',
'- `outputs/reports/chirps_imerg_native_0p1deg_cell_summary.csv` ? per-cell medians.',
'- `outputs/reports/chirps_imerg_native_0p1deg_source_metadata.csv` ? source time bounds and coverage audit.',
'- `outputs/reports/chirps_imerg_native_0p1deg_scale_consistency.csv` and `.json` ? cross-check against the earlier 0.05-degree panel.',
'- `outputs/reports/chirps_imerg_native_0p1deg_summary.json` ? machine-readable summary.',
'- `web/chirps-imerg-native-grid.png` ? map and monthly correlation figure.','']
(DOC/'CHIRPS_IMERG_NATIVE_GRID.md').write_text('\n'.join(report),encoding='utf-8')
# All paired cell-months, and month-level summaries; avoid naive pooled p-values due dependence.
x=d.chirps_native_0p1_mm.to_numpy(); y=d.imerg_native_0p1_mm.to_numpy()
summary={'months':len(MONTHS),'matched_cell_months':len(d),'unique_native_cells':int(d[['lon','lat']].drop_duplicates().shape[0]),'median_monthly_pearson_r':float(pm.pearson_r.median()),'median_monthly_spearman_rho':float(pm.spearman_rho.median()),'median_monthly_difference_mm':float(pm.difference_median.median()),'median_monthly_ratio':float(pm.ratio_median.median()),'median_monthly_imerg_gauge_weight_pct':float(pm.imerg_gauge_weight_median.median()),'median_monthly_imerg_random_error_mm_hr':float(pm.imerg_random_error_median.median()),'coverage_rule':'CHIRPS source support >=99.9% of each 0.1-degree IMERG cell; no partial boundary cells','aggregation':'area-weighted average via rasterio Resampling.average from CHIRPS 0.05-degree monthly cells to native IMERG 0.1-degree cells','IMERG_conversion':'monthly mean precipitation rate (mm/hr) multiplied by exact Gregorian month hours'}
(OUT/'chirps_imerg_native_0p1deg_summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
print('SUMMARY',json.dumps(summary,indent=2),flush=True)
print('MONTHLY',pm.round(3).to_string(index=False),flush=True)
