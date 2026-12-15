import pandas as pd, numpy as np
from pathlib import Path
import matplotlib.pyplot as plt
root=Path('.')
df=pd.read_csv(root/'outputs/reports/syria_2024_25_cell_rain_ndvi_worldcover.csv')
# Separate stable 2021 land-cover classes; retain valid seasonal NDVI observations only.
df['valid']=df['ndvi_anomaly_valid'].astype(bool) & df['ndvi_anomaly'].notna()
df['rain_ndvi_hotspot']=(df['rainfall_anomaly_pct']<=-20)&(df['ndvi_anomaly']<=-0.02)&df['valid']
df['ndvi_moderate']=(df['ndvi_anomaly']<=-0.02)&df['valid']
df['ndvi_severe']=(df['ndvi_anomaly']<=-0.05)&df['valid']
rows=[]
for lc in ['Cropland','Grassland']:
 d=df[df.landcover_group.eq(lc)]
 for gov,g in d.groupby('governorate'):
  v=g[g.valid]; n=len(v)
  rows.append(dict(governorate=gov,landcover=lc,total_cells=len(g),valid_cells=n,median_ndvi_anomaly=v.ndvi_anomaly.median(),mean_ndvi_anomaly=v.ndvi_anomaly.mean(),p25_ndvi_anomaly=v.ndvi_anomaly.quantile(.25),pct_ndvi_le_m002=100*v.ndvi_moderate.sum()/n if n else np.nan,pct_ndvi_le_m005=100*v.ndvi_severe.sum()/n if n else np.nan,median_rain_anomaly_pct=v.rainfall_anomaly_pct.median(),joint_hotspot_cells=int(v.rain_ndvi_hotspot.sum()),pct_joint_hotspot=100*v.rain_ndvi_hotspot.sum()/n if n else np.nan,sample_flag='LOW_N (<20)' if n<20 else 'OK'))
out=pd.DataFrame(rows)
out.to_csv(root/'outputs/reports/syria_2024_25_governorate_crop_grass_severity.csv',index=False,float_format='%.4f')
crop=out[out.landcover.eq('Cropland')].copy()
crop=crop.sort_values(['pct_joint_hotspot','median_ndvi_anomaly'],ascending=[False,True])
crop.insert(0,'priority_rank',range(1,len(crop)+1))
crop.to_csv(root/'outputs/reports/syria_2024_25_governorate_cropland_priority_ranking.csv',index=False,float_format='%.4f')
# Governorate choropleth: share of valid cropland cells meeting both thresholds.
try:
 import geopandas as gpd
 geo=gpd.read_file(root/'data/external/hdx_cod_ab_syr/syr_admin1.geojson')
 namecol=next(c for c in geo.columns if c.lower() in ['adm1_name','name_1','admin1name','admin1_name'])
 geo=geo.merge(crop,left_on=namecol,right_on='governorate',how='left')
 fig,ax=plt.subplots(figsize=(10,8))
 geo.plot(column='pct_joint_hotspot',ax=ax,legend=True,cmap='YlOrRd',edgecolor='#555555',linewidth=.45,missing_kwds={'color':'#eeeeee','label':'No valid crop cells'})
 ax.set_title('Syria | Cropland cells with rainfall deficit and observed NDVI decline\n2024–25: rainfall ≤ −20% and NDVI anomaly ≤ −0.02',fontsize=11)
 ax.axis('off'); fig.tight_layout(); fig.savefig(root/'outputs/figures/syria_2024_25_governorate_cropland_priority.png',dpi=220,bbox_inches='tight'); plt.close(fig)
 print('MAP_OK',namecol)
except Exception as e: print('MAP_ERROR',repr(e))
print('CROP_RANKING')
print(crop[['priority_rank','governorate','valid_cells','median_ndvi_anomaly','pct_ndvi_le_m002','pct_ndvi_le_m005','median_rain_anomaly_pct','joint_hotspot_cells','pct_joint_hotspot','sample_flag']].to_string(index=False))
print('GRASSLAND')
print(out[out.landcover.eq('Grassland')][['governorate','valid_cells','median_ndvi_anomaly','pct_joint_hotspot','sample_flag']].sort_values('pct_joint_hotspot',ascending=False).to_string(index=False))
