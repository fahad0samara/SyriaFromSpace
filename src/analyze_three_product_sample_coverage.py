from pathlib import Path
import geopandas as gpd
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.spatial.distance import cdist

ROOT=Path('.')
admin=gpd.read_file(ROOT/'data/external/hdx_cod_ab_syr/syr_admin1.geojson').to_crs('EPSG:4326')
raw=pd.read_csv(ROOT/'outputs/reports/chirps_imerg_merra2_three_product_point_month.csv')
pts=raw[['lon','lat']].drop_duplicates().reset_index(drop=True)
assert len(pts)==76, f'Expected 76 unique locations, got {len(pts)}'
pg=gpd.GeoDataFrame(pts,geometry=gpd.points_from_xy(pts.lon,pts.lat),crs='EPSG:4326')
joined=gpd.sjoin(pg,admin[['adm1_name','adm1_pcode','geometry']],how='left',predicate='within')
assert joined.index.is_unique and len(joined)==76
counts=joined.groupby('adm1_pcode').size().to_dict()
rows=[]
for _,r in admin[['adm1_name','adm1_pcode']].iterrows():
 n=int(counts.get(r.adm1_pcode,0))
 rows.append({'governorate':r.adm1_name,'admin1_code':r.adm1_pcode,'sample_locations':n,'share_of_76_pct':round(n/76*100,2),'monthly_records_at_15_months':n*15,'coverage_status':'no_sample' if n==0 else ('very_sparse_1_2' if n<=2 else ('sparse_3_4' if n<=4 else 'represented_5_plus'))})
out=pd.DataFrame(rows).sort_values(['sample_locations','governorate'],ascending=[False,True])
out.to_csv(ROOT/'outputs/reports/three_product_sample_governorate_coverage.csv',index=False)
# Nearest-neighbour spacing in an approximate local metric projection
pgm=pg.to_crs('EPSG:6933')
xy=np.column_stack([pgm.geometry.x,pgm.geometry.y])
dist=cdist(xy,xy); np.fill_diagonal(dist,np.inf)
nn=dist.min(axis=1)/1000
spacing=pd.DataFrame({'lon':pts.lon,'lat':pts.lat,'nearest_sample_km':nn})
spacing.to_csv(ROOT/'outputs/reports/three_product_sample_location_spacing.csv',index=False)
# Map: administrative coverage and actual sample lattice
fig,ax=plt.subplots(figsize=(10,9))
admin.plot(ax=ax,column=admin.adm1_pcode.map(counts).fillna(0),cmap='Blues',vmin=0,vmax=max(counts.values()),edgecolor='#444444',linewidth=.65,legend=True,legend_kwds={'label':'Number of 0.5° sample locations','shrink':.68})
pg.plot(ax=ax,markersize=24,facecolor='#d95f02',edgecolor='white',linewidth=.65,zorder=5)
# label administrative names and counts at representative points
for _,r in admin.iterrows():
 n=int(counts.get(r.adm1_pcode,0))
 rp=r.geometry.representative_point()
 ax.annotate(f"{r.adm1_name}\n(n={n})",(rp.x,rp.y),xytext=(0,0),textcoords='offset points',ha='center',va='center',fontsize=6.5,color='#17202a',bbox=dict(boxstyle='round,pad=0.18',fc='white',ec='none',alpha=.72),zorder=6)
ax.set_xlim(35.3,42.5); ax.set_ylim(32.0,37.5)
ax.set_xlabel('Longitude (°E)'); ax.set_ylabel('Latitude (°N)')
ax.set_title('Spatial coverage of the 76-location precipitation comparison',loc='left',weight='bold',fontsize=13,pad=12)
ax.text(.01,.015,'Orange points: 0.5° sample locations | Governorate shading: sample count\nAdministrative boundaries: HDX COD-AB Syria ADM1; descriptive coverage diagnostic',transform=ax.transAxes,fontsize=8,va='bottom',bbox=dict(fc='white',ec='none',alpha=.85))
ax.grid(alpha=.2,linewidth=.4)
fig.tight_layout()
fig.savefig(ROOT/'outputs/figures/three_product_sample_governorate_coverage.png',dpi=300,bbox_inches='tight')
plt.close(fig)
# concise machine-readable diagnostics
print('GOVERNORATE COVERAGE')
print(out.to_string(index=False))
print('SUMMARY',{'n_locations':len(pts),'n_governorates_with_sample':int((out.sample_locations>0).sum()),'n_without_sample':int((out.sample_locations==0).sum()),'median_nn_km':round(float(np.median(nn)),2),'p90_nn_km':round(float(np.percentile(nn,90)),2),'max_nn_km':round(float(np.max(nn)),2)})
