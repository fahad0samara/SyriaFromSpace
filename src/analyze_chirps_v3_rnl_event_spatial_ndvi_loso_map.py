"""Map cellwise leave-one-season-out sign stability for rainfall-event/NDVI correlations."""
from pathlib import Path
import pandas as pd
import geopandas as gpd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'outputs/reports/chirps_v3_rnl_daily_events'
GRID=ROOT/'data/external/chirps_v3_daily_rnl_syria/grid_cells.csv'
ADM=ROOT/'data/external/hdx_cod_ab_syr/syr_admin1.geojson'
FIG=ROOT/'web/chirps-v3-rnl-spatial-ndvi-loso-stability.png'
def main():
 d=pd.read_csv(OUT/'spatial_ndvi_cellwise_leave_one_season_out.csv')
 grid=pd.read_csv(GRID);d=d.merge(grid[['cell_id','longitude','latitude']],on='cell_id',validate='many_to_one')
 adm=gpd.read_file(ADM).to_crs('EPSG:4326')
 fig,axes=plt.subplots(2,2,figsize=(13,11),dpi=200)
 specs=[('wetday','loo_sign_stable','Wet-day frequency: raw sign stable in all 24 omissions','Binary sign stability'),('dryspell','loo_sign_stable','Longest dry spell: raw sign stable in all 24 omissions','Binary sign stability'),('wetday','loo_partial_crosszero','Wet-day frequency: partial-rank range crosses zero','Crosses zero'),('dryspell','loo_partial_crosszero','Longest dry spell: partial-rank range crosses zero','Crosses zero')]
 for ax,(metric,col,title,label) in zip(axes.flat,specs):
  q=d[d.metric.eq(metric)];adm.boundary.plot(ax=ax,color='#303030',linewidth=.45,zorder=3)
  sc=ax.scatter(q.longitude,q.latitude,c=q[col].astype(float),cmap='RdYlGn' if col=='loo_sign_stable' else 'OrRd',vmin=0,vmax=1,s=8,marker='s',linewidths=0,zorder=2)
  ax.set_title(title,fontsize=10,weight='bold');ax.set_xlim(35.4,42.7);ax.set_ylim(32.1,37.6);ax.set_aspect('equal',adjustable='box');ax.set_xlabel('Longitude');ax.set_ylabel('Latitude');ax.grid(alpha=.12)
  cb=fig.colorbar(sc,ax=ax,fraction=.035,pad=.02,ticks=[0,1]);cb.ax.set_yticklabels(['No','Yes']);cb.set_label(label)
 fig.suptitle('Spatial stability of cellwise rainfall-event / winter NDVI associations',fontsize=14,weight='bold',y=.99)
 fig.text(.5,.015,'Each square is a 0.05-degree CHIRPS cell. Stability means sign retained in every one-season omission; partial cross-zero is a sensitivity flag, not a significance test.',ha='center',fontsize=8)
 fig.tight_layout(rect=[0,.035,1,.965]);fig.savefig(FIG,bbox_inches='tight');plt.close(fig)
 print('Saved',FIG)
 for metric,g in d.groupby('metric'):
  print(metric,'cells',len(g),'raw_stable_pct',round(100*g.loo_sign_stable.mean(),1),'partial_stable_pct',round(100*g.loo_partial_sign_stable.mean(),1),'partial_crosszero_pct',round(100*g.loo_partial_crosszero.mean(),1))
if __name__=='__main__':main()
