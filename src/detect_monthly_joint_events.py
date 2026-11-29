from pathlib import Path
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
src=ROOT/'outputs/reports/governorate_monthly_anomalies.csv'
df=pd.read_csv(src)
df['month']=pd.to_datetime(df['month'],format='%Y-%m')
df=df.sort_values(['adm1_name','month'])
rows=[]
for governorate,g in df.groupby('adm1_name'):
    g=g.sort_values('month').reset_index(drop=True)
    for threshold in [-0.8,-1.0,-1.2,-1.5]:
      for min_duration in [1,2,3]:
        mask=(g.ndvi_zscore<=threshold)&(g.precipitation_zscore<=threshold)
        run=[]
        def emit(run):
          if len(run)<min_duration:return
          a,b=run[0],run[-1]
          rows.append(dict(governorate=governorate,threshold=threshold,min_duration=min_duration,start=a['month'].strftime('%Y-%m'),end=b['month'].strftime('%Y-%m'),duration_months=len(run),months=';'.join(x['month'].strftime('%Y-%m') for x in run),ndvi_z_mean=sum(x['ndvi_zscore'] for x in run)/len(run),ndvi_z_min=min(x['ndvi_zscore'] for x in run),rain_z_mean=sum(x['precipitation_zscore'] for x in run)/len(run),rain_z_min=min(x['precipitation_zscore'] for x in run),joint_severity=sum(abs(x['ndvi_zscore'])+abs(x['precipitation_zscore']) for x in run),rule='Both monthly NDVI and precipitation z-scores <= threshold; consecutive calendar months; no gap-pooling'))
        for i,r in g.iterrows():
          if mask.iloc[i]:
            if run and (r['month']-run[-1]['month']).days>40:emit(run);run=[]
            run.append(r)
          elif run:emit(run);run=[]
        if run:emit(run)
out=pd.DataFrame(rows)
out=out.sort_values(['threshold','min_duration','governorate','start']) if len(out) else out
out.to_csv(ROOT/'outputs/reports/monthly_joint_drought_events_sensitivity.csv',index=False)
base=out[(out.threshold==-1.0)&(out.min_duration==2)].copy()
base.to_csv(ROOT/'outputs/reports/monthly_joint_drought_events.csv',index=False)
summary=base.groupby('governorate').agg(events=('start','count'),total_event_months=('duration_months','sum'),longest_event=('duration_months','max'),mean_ndvi_z=('ndvi_z_mean','mean'),mean_rain_z=('rain_z_mean','mean')).reset_index().sort_values('events',ascending=False)
summary.to_csv(ROOT/'outputs/reports/monthly_joint_drought_summary.csv',index=False)
print('rows all sensitivities',len(out),'baseline events',len(base));print(base.to_string(index=False));print('summary\n',summary.to_string(index=False))
