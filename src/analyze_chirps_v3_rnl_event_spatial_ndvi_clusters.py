"""Spatial clustering audit for cellwise rainfall-event / winter NDVI associations.
Uses rook adjacency on the native 0.05-degree CHIRPS cell lattice.
Permutation tests assess spatial arrangement under exchangeable-cell nulls only.
"""
from pathlib import Path
import numpy as np, pandas as pd
from scipy import sparse
from scipy.ndimage import label
import geopandas as gpd, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'outputs/reports/chirps_v3_rnl_daily_events'
DATA=OUT/'spatial_ndvi_cellwise_leave_one_season_out.csv'; GRID=ROOT/'data/external/chirps_v3_daily_rnl_syria/grid_cells.csv'
ADM=ROOT/'data/external/hdx_cod_ab_syr/syr_admin1.geojson'; SEED=20261201; NPERM=999

def p_upper(obs, sims): return (1+np.sum(sims>=obs))/(len(sims)+1)
def moran(x, edges, nperm=NPERM, seed=SEED):
 x=np.asarray(x,float); x=x-x.mean(); den=np.dot(x,x); a,b=edges
 obs=(len(x)/len(a))*np.sum(x[a]*x[b])/den
 rng=np.random.default_rng(seed); sims=np.empty(nperm)
 for i in range(nperm):
  z=rng.permutation(x); sims[i]=(len(x)/len(a))*np.sum(z[a]*z[b])/np.dot(z,z)
 return obs,float((1+np.sum(np.abs(sims)>=abs(obs)))/(nperm+1)),float(np.quantile(sims,[.025,.975])[0]),float(np.quantile(sims,[.025,.975])[1])
def components(mask, shape):
 a=np.zeros(shape,dtype=np.uint8); a[mask[:,0],mask[:,1]]=1
 lab,n=label(a,structure=np.array([[0,1,0],[1,1,1],[0,1,0]]))
 sizes=np.bincount(lab.ravel())[1:]; return lab,sorted(sizes,reverse=True)
def main():
 d=pd.read_csv(DATA); g=pd.read_csv(GRID); d=d.merge(g[['cell_id','raster_row','raster_col','longitude','latitude']],on='cell_id',validate='many_to_one')
 d=d.sort_values(['metric','cell_id']).reset_index(drop=True)
 # Common rook-neighbour graph across the 7,375 matched cells
 pos={(int(r),int(c)):i for i,(r,c) in enumerate(zip(d[d.metric.eq('wetday')].raster_row,d[d.metric.eq('wetday')].raster_col))}
 xy=list(pos.keys()); edges=[]
 for i,(r,c) in enumerate(xy):
  for key in ((r+1,c),(r,c+1)):
   if key in pos: edges.append((i,pos[key]))
 edges=np.asarray(edges,dtype=int).T; print('rook_edges',edges.shape[1])
 moran_rows=[]; component_rows=[]; map_rows=[]
 shape=(int(g.raster_row.max()-g.raster_row.min()+1),int(g.raster_col.max()-g.raster_col.min()+1))
 # Index arrays local to raster window
 for j,metric in enumerate(['wetday','dryspell']):
  q=d[d.metric.eq(metric)].copy().reset_index(drop=True)
  for k,col in enumerate(['full_spearman','full_partial']):
   I,p,lo,hi=moran(q[col].to_numpy(),edges,seed=SEED+10*j+k)
   moran_rows.append({'metric':metric,'field':col,'n_cells':len(q),'rook_edges':edges.shape[1],'moran_i':I,'permutation_p_two_sided':p,'null_2p5':lo,'null_97p5':hi,'permutations':NPERM})
  row=q.raster_row.to_numpy()-g.raster_row.min(); cc=q.raster_col.to_numpy()-g.raster_col.min()
  cats={
   'raw_positive_stable':(q.full_spearman.gt(0)&q.loo_sign_stable.eq(1)).to_numpy(),
   'raw_negative_stable':(q.full_spearman.lt(0)&q.loo_sign_stable.eq(1)).to_numpy(),
   'partial_negative_stable':(q.full_partial.lt(0)&q.loo_partial_sign_stable.eq(1)).to_numpy(),
   'partial_positive_stable':(q.full_partial.gt(0)&q.loo_partial_sign_stable.eq(1)).to_numpy()}
  for ci,(name,sel) in enumerate(cats.items()):
   coords=np.column_stack([row[sel],cc[sel]]); lab,sizes=components(coords,shape); largest=sizes[0] if sizes else 0
   # Preserve category prevalence and the Syria grid mask; randomize labels over observed cells.
   rng=np.random.default_rng(SEED+100*j+ci); vals=np.zeros(len(q),dtype=bool); vals[np.flatnonzero(sel)]=True; sims=[]
   for _ in range(NPERM):
    z=rng.permutation(vals); _,ss=components(np.column_stack([row[z],cc[z]]),shape); sims.append(ss[0] if ss else 0)
   pv=(1+np.sum(np.asarray(sims)>=largest))/(NPERM+1)
   component_rows.append({'metric':metric,'class':name,'cells':int(sel.sum()),'share_pct':100*float(sel.mean()),'components':len(sizes),'largest_rook_component_cells':int(largest),'largest_component_null_95pct':int(np.quantile(sims,.95)),'largest_component_permutation_p':float(pv),'permutations':NPERM})
   for cid,size in enumerate(sizes,1):
    if size<10: continue
    yy,xx=np.where(lab==cid); component_rows[-1].setdefault('components_ge10',0); component_rows[-1]['components_ge10']+=1
   map_rows.append((metric,name,sel,row,cc))
 pd.DataFrame(moran_rows).to_csv(OUT/'spatial_ndvi_rook_moran.csv',index=False)
 pd.DataFrame(component_rows).to_csv(OUT/'spatial_ndvi_rook_components.csv',index=False)
 # Four-panel maps: raw stable positive/negative, and partial stable negative/positive
 fig,axes=plt.subplots(2,2,figsize=(13,11),dpi=200); adm=gpd.read_file(ADM).to_crs('EPSG:4326')
 specs=[('wetday','raw_positive_stable','Raw wet-day: positive & leave-one-out stable'),('dryspell','raw_negative_stable','Raw dry-spell: negative & leave-one-out stable'),('wetday','partial_negative_stable','Rain-adjusted wet-day: negative & stable'),('dryspell','partial_negative_stable','Rain-adjusted dry-spell: negative & stable')]
 for ax,(metric,name,title) in zip(axes.flat,specs):
  vals=[(sel,row,cc) for m,cn,sel,row,cc in map_rows if m==metric and cn==name]
  sel,row,cc=vals[0]
  q=d[d.metric.eq(metric)].reset_index(drop=True); adm.boundary.plot(ax=ax,color='#303030',linewidth=.4,zorder=3)
  ax.scatter(q.longitude,q.latitude,c=np.where(sel,1,0),cmap='Greens',vmin=0,vmax=1,s=7,marker='s',linewidths=0,zorder=2)
  ax.set_title(title,fontsize=9,weight='bold');ax.set_xlim(35.4,42.7);ax.set_ylim(32.1,37.6);ax.set_aspect('equal',adjustable='box');ax.set_xlabel('Longitude');ax.set_ylabel('Latitude');ax.grid(alpha=.1)
 fig.suptitle('Contiguous spatial patterns of seasonally stable rainfall–NDVI associations',fontsize=13,weight='bold')
 fig.text(.5,.015,'Rook adjacency on the 0.05° CHIRPS lattice. Cells classified by coefficient sign and leave-one-season-out sign stability; not causal or locally significant hotspots.',ha='center',fontsize=8)
 fig.tight_layout(rect=[0,.035,1,.96]); fig.savefig(ROOT/'web/chirps-v3-rnl-spatial-ndvi-clusters.png',bbox_inches='tight');plt.close(fig)
 print(pd.DataFrame(moran_rows).to_string(index=False));print(pd.DataFrame(component_rows).to_string(index=False))
if __name__=='__main__':main()
