from pathlib import Path
import json,calendar,numpy as np,pandas as pd,rasterio
from scipy.stats import pearsonr,spearmanr
CH=Path('data/processed/chirps_codab_monthly'); CACHE=Path('data/external/nasa_power_merra2_monthly_syria')
power=pd.read_csv('outputs/reports/nasa_power_merra2_monthly_syria_grid.csv')
points=power[['lon','lat']].drop_duplicates().sort_values(['lat','lon'])
# CHIRPS recurrence at each matched coarse grid point, calculated across all available months.
rec={(float(r.lon),float(r.lat)):0 for r in points.itertuples()}; validn=rec.copy(); sampled=[]
files=sorted(CH.glob('CHIRPS_*.tif'))
for f in files:
    month=f.stem.replace('CHIRPS_','')
    with rasterio.open(f) as ds:
      vals=np.array([x[0] for x in ds.sample([(float(x.lon),float(x.lat)) for x in points.itertuples()])],dtype='float64')
      nodata=ds.nodata
    for (pt,v) in zip(points.itertuples(index=False),vals):
      key=(float(pt.lon),float(pt.lat))
      if not np.isfinite(v) or (nodata is not None and v==nodata) or v<0: continue
      validn[key]+=1; rec[key]+=int(v>=500)
      sampled.append({'lon':key[0],'lat':key[1],'month':month,'chirps_mm':float(v)})
c=pd.DataFrame(sampled); c['ever_chirps_ge500']=[rec[(r.lon,r.lat)]>0 for r in c.itertuples()]; c['chirps_ge500_month_count']=[rec[(r.lon,r.lat)] for r in c.itertuples()]
d=c.merge(power,on=['lon','lat','month'],how='inner'); d['difference_mm']=d.chirps_mm-d.power_precip_mm; d['ratio']=np.where(d.power_precip_mm>0,d.chirps_mm/d.power_precip_mm,np.nan)
print('points',len(points),'matched point-months',len(d),'months',d.month.nunique(),'extreme points',int(points.apply(lambda r:rec[(float(r.lon),float(r.lat))]>0,axis=1).sum()),'total CHIRPS months',len(files),flush=True)
print('CORR Pearson',pearsonr(d.chirps_mm,d.power_precip_mm),'Spearman',spearmanr(d.chirps_mm,d.power_precip_mm),flush=True)
print('GROUP\n',d.groupby('ever_chirps_ge500').agg(points=('lon',lambda x:len(set(zip(x,d.loc[x.index,'lat'])))),n=('chirps_mm','size'),chirps_median=('chirps_mm','median'),power_median=('power_precip_mm','median'),ratio_median=('ratio','median'),diff_median=('difference_mm','median'),positive_share=('difference_mm',lambda x:(x>0).mean())).to_string(),flush=True)
monthly=d.groupby(['month','ever_chirps_ge500']).agg(n=('chirps_mm','size'),ratio_median=('ratio','median'),diff_median=('difference_mm','median')).reset_index(); p=monthly.pivot(index='month',columns='ever_chirps_ge500',values='ratio_median').dropna(); print('monthly group contrast months',len(p),'extreme higher',int((p[True]>p[False]).sum()),'median gap',float((p[True]-p[False]).median()),flush=True)
OUT=Path('outputs/reports'); d.to_csv(OUT/'chirps_nasa_power_merra2_point_month_comparison.csv',index=False); monthly.to_csv(OUT/'chirps_nasa_power_merra2_monthly_group_summary.csv',index=False)
