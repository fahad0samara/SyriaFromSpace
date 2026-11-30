"""Map cellwise temporal rainfall-event / MODIS NDVI associations."""
from pathlib import Path
import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.stats import rankdata, spearmanr
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'outputs/reports/chirps_v3_rnl_daily_events'
GRID=ROOT/'data/external/chirps_v3_daily_rnl_syria/grid_cells.csv'
EVENTS=OUT/'cell_season_event_metrics.csv'
PANEL=OUT/'spatial_cell_season_landcover_ndvi.csv'
ADM=ROOT/'data/external/hdx_cod_ab_syr/syr_admin1.geojson'
FIG=ROOT/'web/chirps-v3-rnl-spatial-ndvi-cell-correlations.png'

def cell_association(g,xcol,ycol,pcol='season_precip_mm',minimum=18):
    z=g[[xcol,ycol,pcol]].dropna()
    if len(z)<minimum:return (np.nan,np.nan,len(z))
    x=z[xcol].to_numpy(float);y=z[ycol].to_numpy(float);p=z[pcol].to_numpy(float)
    raw=float(spearmanr(x,y).statistic)
    rx,ry,rp=rankdata(x),rankdata(y),rankdata(p)
    A=np.column_stack([np.ones(len(rp)),rp])
    ex=rx-A@np.linalg.lstsq(A,rx,rcond=None)[0]
    ey=ry-A@np.linalg.lstsq(A,ry,rcond=None)[0]
    partial=float(np.corrcoef(ex,ey)[0,1]) if np.std(ex)>0 and np.std(ey)>0 else np.nan
    return raw,partial,len(z)

def run():
    grid=pd.read_csv(GRID)
    ndvi=pd.read_csv(PANEL);ndvi=ndvi[ndvi.class_code.eq(0)][['season','cell_id','valid_modis_pixels','mean_ndvi']]
    rain=pd.read_csv(EVENTS);rain=rain[rain.configuration.eq('t1_consecutive')]
    d=rain.merge(ndvi,on=['season','cell_id'],how='inner',validate='one_to_one').merge(grid[['cell_id','longitude','latitude']],on='cell_id',how='left',validate='many_to_one')
    metrics=[('wet_day_frequency_pct','Wet-day frequency'),('longest_dry_spell_days','Longest dry spell')]
    rows=[]
    for cell,g in d.groupby('cell_id',sort=False):
        row={'cell_id':int(cell),'longitude':float(g.longitude.iloc[0]),'latitude':float(g.latitude.iloc[0]),'seasons':int(g.season.nunique()),'median_valid_modis_pixels':float(g.valid_modis_pixels.median())}
        for col,label in metrics:
            raw,partial,n=cell_association(g,col,'mean_ndvi')
            key='wetday' if col.startswith('wet_') else 'dryspell'
            row[key+'_spearman']=raw;row[key+'_partial_precip_rank']=partial;row[key+'_n']=n
        rows.append(row)
    result=pd.DataFrame(rows);result.to_csv(OUT/'spatial_cellwise_temporal_ndvi_correlations.csv',index=False,float_format='%.8f')
    boundary=gpd.read_file(ADM).to_crs('EPSG:4326')
    fig,axes=plt.subplots(2,2,figsize=(13,11),dpi=190)
    specs=[('wetday_spearman','Wet-day frequency vs NDVI\nSpearman, 24-season cell series'),('wetday_partial_precip_rank','Wet-day frequency vs NDVI\nPartial rank association controlling seasonal total'),('dryspell_spearman','Longest dry spell vs NDVI\nSpearman, 24-season cell series'),('dryspell_partial_precip_rank','Longest dry spell vs NDVI\nPartial rank association controlling seasonal total')]
    for ax,(col,title) in zip(axes.flat,specs):
        boundary.boundary.plot(ax=ax,color='#303030',linewidth=.45,zorder=3)
        q=result.dropna(subset=[col])
        sc=ax.scatter(q.longitude,q.latitude,c=q[col],cmap='RdYlGn',vmin=-1,vmax=1,s=9,marker='s',linewidths=0,zorder=2)
        ax.set_title(title,fontsize=10,weight='bold');ax.set_xlim(35.4,42.7);ax.set_ylim(32.1,37.6)
        ax.set_xlabel('Longitude');ax.set_ylabel('Latitude');ax.set_aspect('equal',adjustable='box');ax.grid(alpha=.12)
        cb=fig.colorbar(sc,ax=ax,fraction=.035,pad=.02);cb.set_label('Correlation / partial rank coefficient')
    fig.suptitle('Cellwise temporal co-variation of CHIRPS rainfall events and MODIS winter NDVI',fontsize=14,weight='bold',y=.99)
    fig.text(.5,.015,'Each square is a 0.05-degree CHIRPS cell; NDVI is aggregated from MODIS pixels inside that footprint. Partial panels control seasonal cell-total rainfall.',ha='center',fontsize=9)
    fig.tight_layout(rect=[0,.035,1,.965]);FIG.parent.mkdir(parents=True,exist_ok=True);fig.savefig(FIG,bbox_inches='tight');plt.close(fig)
    print('CELLWISE',len(result),'cells','complete24',int((result.seasons==24).sum()),flush=True)
    for col,_ in specs:
        q=result[col].dropna();print(col,'n',len(q),'median',round(float(q.median()),3),'positive_pct',round(float((q>0).mean()*100),1),'negative_pct',round(float((q<0).mean()*100),1),flush=True)
if __name__=='__main__':run()
