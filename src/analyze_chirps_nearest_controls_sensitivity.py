import pandas as pd,numpy as np
from scipy.spatial import cKDTree
from scipy.stats import wilcoxon
from pyproj import Transformer
D=pd.read_csv('outputs/reports/chirps_terrain_all_grid_cells.csv'); T=Transformer.from_crs(4326,32636,always_xy=True); x,y=T.transform(D.lon,D.lat); D['x']=x;D['y']=y
H=D[D.ever_ge500].copy().reset_index(drop=True); L=D[~D.ever_ge500].copy().reset_index(drop=True); tree=cKDTree(L[['x','y']]); dist,ix=tree.query(H[['x','y']],k=1)
R=[]
for i,k in enumerate(ix):
 a=H.iloc[i]; b=L.iloc[k]
 R.append({'distance_m':dist[i],'elevation_difference_m':abs(a.elevation_m-b.elevation_m),'event_slope_deg':a.slope_deg,'control_slope_deg':b.slope_deg,'event_max_monthly_mm':a.max_monthly_mm,'control_max_monthly_mm':b.max_monthly_mm,'event_elevation_m':a.elevation_m,'control_elevation_m':b.elevation_m})
r=pd.DataFrame(R); r.to_csv('outputs/reports/chirps_extreme_nearest_controls_with_replacement.csv',index=False)
print('N',len(r),'distance med/max km',r.distance_m.median()/1000,r.distance_m.max()/1000,'elev diff med',r.elevation_difference_m.median());
for c in ['slope_deg','max_monthly_mm','elevation_m']:
 a=r['event_'+c];b=r['control_'+c]; print(c,'medians',a.median(),b.median(),'paired median diff',(a-b).median(),'wilcoxon',wilcoxon(a,b))
