from pathlib import Path
import pandas as pd,json,math
df=pd.read_csv('outputs/reports/governorate_winter_anomalies.csv')
geo=json.loads(Path('data/external/hdx_cod_ab_syr/syr_admin1.geojson').read_text(encoding='utf-8'))
df['combined_signal']=['Vegetation & rainfall deficit' if (pd.notna(n) and pd.notna(p) and n<=-1 and p<=-1) else 'Vegetation deficit only' if pd.notna(n) and n<=-1 else 'Rainfall deficit only' if pd.notna(p) and p<=-1 else 'Neither standardized anomaly <= -1' for n,p in zip(df.ndvi_seasonal_zscore,df.precipitation_seasonal_zscore)]
out={'records':df.where(pd.notna(df),None).to_dict(orient='records'),'geojson':geo,'seasons':sorted(df.season_label.dropna().unique().tolist()),'method':'Governorate seasonal anomaly z-scores; -1 exploratory flag, not formal drought classification'}
def clean(x):
 if isinstance(x,dict): return {k:clean(v) for k,v in x.items()}
 if isinstance(x,list): return [clean(v) for v in x]
 if isinstance(x,float) and not math.isfinite(x): return None
 return x
out=clean(out)
Path('web/assets/drought_watch.json').write_text(json.dumps(out,allow_nan=False),encoding='utf-8')
print(df.shape,df.combined_signal.value_counts().to_dict(),len(out['seasons']))
