import pandas as pd, numpy as np
from pathlib import Path
d=pd.read_csv('outputs/reports/governorate_winter_anomalies.csv')
d=d.sort_values(['adm1_name','winter_season']).copy()
d['joint']=(d.ndvi_seasonal_zscore<=-1)&(d.precipitation_seasonal_zscore<=-1)
d['ndvi_flag']=d.ndvi_seasonal_zscore<=-1; d['rain_flag']=d.precipitation_seasonal_zscore<=-1
events=[]
for gov,g in d.groupby('adm1_name'):
    g=g.reset_index(drop=True); active=False; group=[]
    for _,r in g.iterrows():
        if bool(r.joint):
            group.append(r)
        elif group:
            events.append(group); group=[]
    if group: events.append(group)
records=[]
for group in events:
    start,end=group[0],group[-1]
    records.append({'governorate':start.adm1_name,'start_season':start.season_label,'end_season':end.season_label,'duration_seasons':len(group),'seasons':'; '.join(r.season_label for r in group),'mean_ndvi_z':round(float(np.mean([r.ndvi_seasonal_zscore for r in group])),3),'mean_rain_z':round(float(np.mean([r.precipitation_seasonal_zscore for r in group])),3),'minimum_ndvi_z':round(float(np.min([r.ndvi_seasonal_zscore for r in group])),3),'minimum_rain_z':round(float(np.min([r.precipitation_seasonal_zscore for r in group])),3),'method':'Consecutive governorate seasons with both z-scores <= -1; descriptive, not validated drought event'} )
out=pd.DataFrame(records).sort_values(['duration_seasons','start_season'],ascending=[False,True])
Path('outputs/reports/drought_joint_events.csv').parent.mkdir(exist_ok=True,parents=True)
out.to_csv('outputs/reports/drought_joint_events.csv',index=False)
# Publish the exact same generated catalogue at the URL consumed by Drought Watch.
public_path=Path('web/assets/drought_joint_events.csv')
public_path.parent.mkdir(exist_ok=True,parents=True)
out.to_csv(public_path,index=False)
print(out.to_string(index=False));print('count',len(out),'public_asset',public_path)
