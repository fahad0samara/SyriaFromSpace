import pandas as pd, numpy as np
from scipy.spatial import cKDTree
from scipy.stats import wilcoxon, spearmanr
from pyproj import Transformer
from pathlib import Path
p=Path('outputs/reports/chirps_terrain_all_grid_cells.csv'); d=pd.read_csv(p)
t=Transformer.from_crs('EPSG:4326','EPSG:32636',always_xy=True); x,y=t.transform(d.lon.to_numpy(),d.lat.to_numpy()); d['x']=x; d['y']=y
hi=d[d.ever_ge500].copy().reset_index(drop=True); lo=d[~d.ever_ge500].copy().reset_index(drop=True)
tree=cKDTree(lo[['x','y']].to_numpy()); dist,idx=tree.query(hi[['x','y']].to_numpy(),k=len(lo),workers=-1)
used=set(); pairs=[]
# greedy in order of closest possible distance; one unique local control per event cell
candidates=[]
for i in range(len(hi)):
 for j in range(min(20,len(lo))):
  k=int(idx[i,j]); elevdiff=abs(float(hi.loc[i,'elevation_m'])-float(lo.loc[k,'elevation_m']))
  if dist[i,j]<=15000 and elevdiff<=250: candidates.append((float(dist[i,j]),elevdiff,i,k))
for dd,ed,i,k in sorted(candidates):
 if i not in {a[0] for a in pairs} and k not in used:
  pairs.append((i,k,dd,ed)); used.add(k)
rows=[]
for i,k,dd,ed in pairs:
 a,b=hi.loc[i],lo.loc[k]; rows.append({'event_lon':a.lon,'event_lat':a.lat,'control_lon':b.lon,'control_lat':b.lat,'distance_m':dd,'elevation_difference_m':ed,'event_elevation_m':a.elevation_m,'control_elevation_m':b.elevation_m,'event_slope_deg':a.slope_deg,'control_slope_deg':b.slope_deg,'event_max_monthly_mm':a.max_monthly_mm,'control_max_monthly_mm':b.max_monthly_mm,'event_months_ge500':a.months_ge500})
out=pd.DataFrame(rows); out.to_csv('outputs/reports/chirps_extreme_spatial_matched_controls.csv',index=False)
print('matched',len(out),'of',len(hi),'distance median km',out.distance_m.median()/1000 if len(out) else None,'max km',out.distance_m.max()/1000 if len(out) else None,'median elev diff',out.elevation_difference_m.median() if len(out) else None)
for col in ['slope_deg','max_monthly_mm']:
 a=out['event_'+col]; b=out['control_'+col]; print(col,'event median',a.median(),'control median',b.median(),'paired median diff',(a-b).median(),'wilcoxon',wilcoxon(a,b) if len(out) else None)
print('rho distance vs slope diff',spearmanr(out.distance_m,out.event_slope_deg-out.control_slope_deg) if len(out)>2 else None)
