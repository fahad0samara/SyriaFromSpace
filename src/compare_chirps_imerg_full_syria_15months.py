from pathlib import Path
import calendar, numpy as np, pandas as pd, h5py, rasterio
from scipy.stats import pearsonr,spearmanr
ROOT=Path('.'); CH=ROOT/'data/processed/chirps_codab_monthly'; IM=ROOT/'data/external/gpm_imerg_final_v07b'; OUT=ROOT/'outputs/reports'; FIG=ROOT/'outputs/figures'
files=sorted(CH.glob('CHIRPS_*.tif'))
with rasterio.open(files[0]) as ds:
    H,W=ds.height,ds.width; tr=ds.transform; nodata=ds.nodata
    rr,cc=np.indices((H,W)); lon=(tr.c+tr.a*(cc+.5)+tr.b*(rr+.5)).ravel(); lat=(tr.f+tr.d*(cc+.5)+tr.e*(rr+.5)).ravel()
rec=np.zeros(H*W,dtype=np.uint16); valid=np.zeros(H*W,dtype=np.uint16)
for f in files:
    with rasterio.open(f) as ds: a=ds.read(1).ravel()
    ok=np.isfinite(a)
    if nodata is not None: ok &= a!=nodata
    ok &= a>=0
    valid+=ok; rec+=(ok&(a>=500))
mask=valid>0; ids=np.flatnonzero(mask); lon=lon[ids]; lat=lat[ids]; rec=rec[ids]
print('National CHIRPS grid cells',len(ids),'ever >=500 mm',int((rec>0).sum()),'rasters',len(files),flush=True)
rows=[]
for f in sorted(IM.glob('IMERG_*_V07B.HDF5')):
    month=f.name.split('_')[1]; y,m=map(int,month.split('-'))
    chirp=CH/f'CHIRPS_{month}.tif'
    if not chirp.exists(): continue
    with rasterio.open(chirp) as ds: cv=ds.read(1).ravel()[ids].astype('float64')
    if nodata is not None: cv[cv==nodata]=np.nan
    with h5py.File(f,'r') as h:
        g=h['Grid']; ilon=g['lon'][:]; ilat=g['lat'][:]
        ix=np.searchsorted(ilon,lon).clip(1,len(ilon)-1); ix-=((np.abs(ilon[ix-1]-lon)<=np.abs(ilon[ix]-lon))).astype(int)
        iy=np.searchsorted(ilat,lat).clip(1,len(ilat)-1); iy-=((np.abs(ilat[iy-1]-lat)<=np.abs(ilat[iy]-lat))).astype(int)
        rate=np.asarray(g['precipitation'][0,:,:],dtype='float64')[ix,iy]; weight=np.asarray(g['gaugeRelativeWeighting'][0,:,:],dtype='float64')[ix,iy]
    im=rate*(calendar.monthrange(y,m)[1]*24); ok=np.isfinite(cv)&(cv>=0)&np.isfinite(im)&(im>=0)
    ratio=np.full(len(cv),np.nan); np.divide(cv,im,out=ratio,where=im>0)
    rows.append(pd.DataFrame({'month':month,'lon':lon[ok],'lat':lat[ok],'ever_chirps_ge500':rec[ok]>0,'recurrence_count':rec[ok],'chirps_mm':cv[ok],'imerg_mm':im[ok],'difference_mm':cv[ok]-im[ok],'ratio':ratio[ok],'imerg_gauge_relative_weight_pct':weight[ok]}))
    print('processed',month,'valid cells',int(ok.sum()),flush=True)
d=pd.concat(rows,ignore_index=True); d.to_csv(OUT/'chirps_imerg_spatial_comparison_15months_full_syria.csv',index=False)
print('TOTAL',len(d),'months',d.month.nunique(),'unique cells',d[['lon','lat']].drop_duplicates().shape[0],flush=True)
print('GROUP SUMMARY\n',d.groupby('ever_chirps_ge500').agg(n=('chirps_mm','size'),chirps_mean=('chirps_mm','mean'),imerg_mean=('imerg_mm','mean'),ratio_median=('ratio','median'),diff_median=('difference_mm','median'),positive_share=('difference_mm',lambda x:(x>0).mean())).to_string(),flush=True)
print('CORR',pearsonr(d.chirps_mm,d.imerg_mm),spearmanr(d.chirps_mm,d.imerg_mm),flush=True)
m=d.groupby(['month','ever_chirps_ge500']).agg(n=('chirps_mm','size'),ratio_median=('ratio','median'),diff_median=('difference_mm','median'),chirps_mean=('chirps_mm','mean'),imerg_mean=('imerg_mm','mean')).reset_index(); m.to_csv(OUT/'chirps_imerg_monthly_group_summary_full_syria.csv',index=False)
p=m.pivot(index='month',columns='ever_chirps_ge500',values='ratio_median'); print('MONTHLY RATIO\n',p.to_string(),flush=True); print('months high group ratio higher',int((p[True]>p[False]).sum()),'of',len(p),flush=True)

