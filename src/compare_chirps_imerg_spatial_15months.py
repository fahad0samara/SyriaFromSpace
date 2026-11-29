import pandas as pd,numpy as np,h5py,calendar
from pathlib import Path
from rasterio.sample import sample_gen
import rasterio
from scipy.stats import spearmanr,pearsonr,mannwhitneyu
root=Path('.'); cells=pd.read_csv('outputs/reports/chirps_terrain_all_grid_cells.csv'); rows=[]
for f in sorted((root/'data/external/gpm_imerg_final_v07b').glob('*.HDF5')):
 month=f.stem.split('_')[1]; chirp=root/'data/processed/chirps_codab_monthly'/f'CHIRPS_{month}.tif'
 if not chirp.exists(): continue
 with rasterio.open(chirp) as ds:
  vals=np.array([v[0] for v in ds.sample(zip(cells.lon,cells.lat))],dtype=float)
  if ds.nodata is not None: vals[vals==ds.nodata]=np.nan
 with h5py.File(f,'r') as h:
  lons=h['Grid/lon'][:]; lats=h['Grid/lat'][:]; arr=h['Grid/precipitation'][0,:,:]; quality=h['Grid/gaugeRelativeWeighting'][0,:,:]
  # nearest IMERG cell index in global 0.1-degree grid
  ii=np.abs(lons[:,None]-cells.lon.to_numpy()[None,:]).argmin(axis=0); jj=np.abs(lats[:,None]-cells.lat.to_numpy()[None,:]).argmin(axis=0)
  rates=arr[ii,jj].astype(float); weights=quality[ii,jj].astype(float)
 imerg=rates*(calendar.monthrange(int(month[:4]),int(month[5:7]))[1]*24)
 for k,row in cells.iterrows():
  if np.isfinite(vals[k]) and np.isfinite(imerg[k]): rows.append({'month':month,'lon':row.lon,'lat':row.lat,'ever_chirps_ge500':row.ever_ge500,'months_chirps_ge500':row.months_ge500,'chirps_mm':vals[k],'imerg_mm':imerg[k],'chirps_minus_imerg_mm':vals[k]-imerg[k],'chirps_to_imerg_ratio':vals[k]/imerg[k] if imerg[k]>0 else np.nan,'imerg_gauge_relative_weight_pct':weights[k]})
d=pd.DataFrame(rows); d.to_csv('outputs/reports/chirps_imerg_spatial_comparison_15months.csv',index=False)
print('records',len(d),'months',d.month.nunique(),'cells',d[['lon','lat']].drop_duplicates().shape[0]); print('overall Pearson',pearsonr(d.chirps_mm,d.imerg_mm)); print('overall Spearman',spearmanr(d.chirps_mm,d.imerg_mm)); print('mean/median CHIRPS',d.chirps_mm.mean(),d.chirps_mm.median(),'IMERG',d.imerg_mm.mean(),d.imerg_mm.median()); print('ratios median',d.chirps_to_imerg_ratio.median(),'p90',d.chirps_to_imerg_ratio.quantile(.9));
for k,g in d.groupby('ever_chirps_ge500'): print('extreme?',k,'n',len(g),'CHIRPS mean',g.chirps_mm.mean(),'IMERG mean',g.imerg_mm.mean(),'median ratio',g.chirps_to_imerg_ratio.median(),'median diff',g.chirps_minus_imerg_mm.median(),'rho',spearmanr(g.chirps_mm,g.imerg_mm).statistic)
print('monthly top ratio'); print(d.groupby('month').agg(n=('chirps_mm','size'),chirps_mean=('chirps_mm','mean'),imerg_mean=('imerg_mm','mean'),ratio_median=('chirps_to_imerg_ratio','median')).to_string())
