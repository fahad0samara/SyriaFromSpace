from pathlib import Path
import calendar, h5py, numpy as np, pandas as pd
from scipy.interpolate import RegularGridInterpolator
import rasterio
ROOT=Path.cwd(); R=ROOT/'outputs/reports'; CACHE=ROOT/'data/external/gpm_imerg_final_v07b'
panel=pd.read_csv(R/'chirps_imerg_full_syria_regional_15month_panel.csv')
coords=panel[['lon','lat']].drop_duplicates().sort_values(['lat','lon']).reset_index(drop=True)
months=sorted(panel.month.unique()); out=[]
for month in months:
 f=CACHE/f'IMERG_{month}_V07B.HDF5'; year,mon=map(int,month.split('-')); days=calendar.monthrange(year,mon)[1]
 with h5py.File(f,'r') as h:
  g=h['Grid']; lon=np.asarray(g['lon'][:],dtype=float); lat=np.asarray(g['lat'][:],dtype=float); a=np.asarray(g['precipitation'][0,:,:],dtype=float); fill=float(g['precipitation'].attrs.get('_FillValue',-9999.9)); a[(~np.isfinite(a))|(a==fill)|(a<0)]=np.nan
  # Bilinear on original grid, dimensions lon then lat
  interp=RegularGridInterpolator((lon,lat),a,method='linear',bounds_error=True)
  xy=coords[['lon','lat']].to_numpy(); bil=interp(xy)*days*24
  ix=np.abs(lon[:,None]-xy[:,0]).argmin(axis=0); iy=np.abs(lat[:,None]-xy[:,1]).argmin(axis=0); near=a[ix,iy]*days*24
 for j,row in enumerate(coords.itertuples(index=False)): out.append({'month':month,'lon':row.lon,'lat':row.lat,'imerg_bilinear_mm':bil[j],'imerg_nearest_native_mm':near[j]})
vals=pd.DataFrame(out); panel=panel.merge(vals,on=['month','lon','lat'],validate='one_to_one');
assert panel[['imerg_bilinear_mm','imerg_nearest_native_mm']].notna().all().all()
panel.to_csv(R/'chirps_imerg_full_syria_interpolation_sensitivity_panel.csv',index=False)
summary=[]
for method in ['imerg_mm','imerg_nearest_native_mm','imerg_bilinear_mm']:
 panel['ratio']=panel.chirps_mm/panel[method].replace(0,np.nan)
 for (region,episode),g in panel.groupby(['macro_region','event_period']):
  summary.append({'method':method,'macro_region':region,'event_period':episode,'n_cells':g[['lon','lat']].drop_duplicates().shape[0],'median_cell_month_ratio':g.ratio.median(),'median_difference_mm':(g.chirps_mm-g[method]).median(),'ratio_of_area_weighted_mean':np.average(g.chirps_mm,weights=g.area_weight_coslat)/np.average(g[method],weights=g.area_weight_coslat),'monthly_spatial_median_pearson':g.groupby('month').apply(lambda z:z.chirps_mm.corr(z[method])).median(),'median_absolute_change_vs_legacy_mm':np.median(np.abs(g[method]-g.imerg_mm))})
s=pd.DataFrame(summary); s.to_csv(R/'chirps_imerg_full_syria_interpolation_sensitivity_summary.csv',index=False)
print(s.to_string(index=False)); print('\nAbs difference across full grid:',panel.groupby('month').apply(lambda g:np.median(np.abs(g.imerg_bilinear_mm-g.imerg_mm))).describe().to_string())
