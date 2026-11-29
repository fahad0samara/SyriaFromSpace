from pathlib import Path
import pandas as pd,json,math
from shapely.geometry import shape,mapping
from shapely.geometry.polygon import orient
df=pd.read_csv('outputs/reports/governorate_winter_anomalies.csv')
geo=json.loads(Path('data/external/hdx_cod_ab_syr/syr_admin1.geojson').read_text(encoding='utf-8'))
# Plotly's D3 spherical renderer expects clockwise exterior rings. The source
# COD-AB GeoJSON uses the RFC 7946 counter-clockwise exterior convention;
# normalize ring winding for display without changing coordinates or boundaries.
for feature in geo['features']:
    geometry=shape(feature['geometry'])
    if geometry.geom_type=='Polygon':
        geometry=orient(geometry,sign=-1)
    elif geometry.geom_type=='MultiPolygon':
        from shapely.geometry import MultiPolygon
        geometry=MultiPolygon([orient(part,sign=-1) for part in geometry.geoms])
    feature['geometry']=mapping(geometry)
df['combined_signal']=['Insufficient data' if (pd.isna(n) or pd.isna(p)) else 'Vegetation & rainfall deficit' if (n<=-1 and p<=-1) else 'Vegetation deficit only' if n<=-1 else 'Rainfall deficit only' if p<=-1 else 'Neither standardized anomaly <= -1' for n,p in zip(df.ndvi_seasonal_zscore,df.precipitation_seasonal_zscore)]
out={'records':df.where(pd.notna(df),None).to_dict(orient='records'),'geojson':geo,'seasons':sorted(df.season_label.dropna().unique().tolist()),'method':'Governorate seasonal anomaly z-scores; -1 exploratory flag, not formal drought classification'}
def clean(x):
 if isinstance(x,dict): return {k:clean(v) for k,v in x.items()}
 if isinstance(x,list): return [clean(v) for v in x]
 if isinstance(x,float) and not math.isfinite(x): return None
 return x
out=clean(out)
Path('web/assets/drought_watch.json').write_text(json.dumps(out,allow_nan=False),encoding='utf-8')
print(df.shape,df.combined_signal.value_counts().to_dict(),len(out['seasons']))
