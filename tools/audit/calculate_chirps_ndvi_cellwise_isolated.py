from pathlib import Path
import sys,json,time
import numpy as np,pandas as pd,geopandas as gpd
from scipy.stats import rankdata,spearmanr
ROOT=Path.cwd();OUT=ROOT/'outputs/work/chirps_v3_rnl_rebuild_20261215';sys.path.insert(0,str(ROOT/'src'))
from analyze_chirps_v3_rnl_event_spatial_ndvi import partial_rank_association
PANEL=OUT/'spatial_cell_season_landcover_ndvi.csv'; EVENTS=OUT/'cell_season_event_metrics.csv'; GRID=ROOT/'data/external/chirps_v3_daily_rnl_syria/grid_cells.csv'; ADM=ROOT/'data/external/hdx_cod_ab_syr/syr_admin1.geojson'
grid=pd.read_csv(GRID);ndvi=pd.read_csv(PANEL);ndvi=ndvi[ndvi.class_code.eq(0)][['season','cell_id','valid_modis_pixels','mean_ndvi']]
rain=pd.read_csv(EVENTS);rain=rain[rain.configuration.eq('t1_consecutive')]
d=rain.merge(ndvi,on=['season','cell_id'],how='inner',validate='one_to_one').merge(grid[['cell_id','longitude','latitude']],on='cell_id',how='left',validate='many_to_one')
def cell_association(g,xcol,ycol,pcol='season_precip_mm',minimum=18):
 z=g[[xcol,ycol,pcol]].dropna()
 if len(z)<minimum:return np.nan,np.nan,len(z)
 x=z[xcol].to_numpy(float);y=z[ycol].to_numpy(float);p=z[pcol].to_numpy(float)
 raw=float(spearmanr(x,y).statistic);rx,ry,rp=rankdata(x),rankdata(y),rankdata(p);A=np.column_stack([np.ones(len(rp)),rp])
 ex=rx-A@np.linalg.lstsq(A,rx,rcond=None)[0];ey=ry-A@np.linalg.lstsq(A,ry,rcond=None)[0]
 partial=float(np.corrcoef(ex,ey)[0,1]) if np.std(ex)>0 and np.std(ey)>0 else np.nan
 return raw,partial,len(z)
rows=[];t0=time.time()
for cell,g in d.groupby('cell_id',sort=False):
 row={'cell_id':int(cell),'longitude':float(g.longitude.iloc[0]),'latitude':float(g.latitude.iloc[0]),'seasons':int(g.season.nunique()),'median_valid_modis_pixels':float(g.valid_modis_pixels.median())}
 for col,key in [('wet_day_frequency_pct','wetday'),('longest_dry_spell_days','dryspell')]:
  raw,partial,n=cell_association(g,col,'mean_ndvi');row[key+'_spearman']=raw;row[key+'_partial_precip_rank']=partial;row[key+'_n']=n
 rows.append(row)
cell=pd.DataFrame(rows);cell.to_csv(OUT/'spatial_cellwise_temporal_ndvi_correlations.csv',index=False,float_format='%.8f')
print('CELLWISE',len(cell),'complete24',int((cell.seasons==24).sum()),'elapsed',round(time.time()-t0,1),flush=True)
for col in ['wetday_spearman','wetday_partial_precip_rank','dryspell_spearman','dryspell_partial_precip_rank']:
 q=cell[col].dropna();print('CELL_STAT',col,'n',len(q),'median',round(float(q.median()),4),'positive_pct',round(float((q>0).mean()*100),2),'negative_pct',round(float((q<0).mean()*100),2),flush=True)
# Governorate summaries using spatial assignment of CHIRPS cell centres
pts=gpd.GeoDataFrame(grid,geometry=gpd.points_from_xy(grid.longitude,grid.latitude),crs='EPSG:4326')
admin=gpd.read_file(ADM).to_crs('EPSG:4326'); joined=gpd.sjoin(pts,admin[['adm1_name','adm1_pcode','geometry']],how='left',predicate='within')
if joined.adm1_pcode.isna().any() or joined.cell_id.duplicated().any():raise RuntimeError('Governorate join incomplete or ambiguous')
g=cell.merge(joined[['cell_id','adm1_name','adm1_pcode']],on='cell_id',validate='one_to_one')
summary=[]
for name,z in g.groupby('adm1_name'):
 row={'governorate':name,'adm1_pcode':z.adm1_pcode.iloc[0],'cells':int(z.cell_id.nunique())}
 for prefix,col in [('wetday','wetday_spearman'),('wetday_partial_precip','wetday_partial_precip_rank'),('dryspell','dryspell_spearman'),('dryspell_partial_precip','dryspell_partial_precip_rank')]:
  vals=z[col].dropna();row[prefix+'_median']=float(vals.median()) if len(vals) else np.nan;row[prefix+'_positive_pct']=float((vals>0).mean()*100) if len(vals) else np.nan
 summary.append(row)
s=pd.DataFrame(summary).sort_values('governorate');s.to_csv(OUT/'spatial_cellwise_governorate_summary.csv',index=False,float_format='%.6f')
print('GOVERNORATES',len(s),'CELLS',int(s.cells.sum()),'LOW_SAMPLE',s[s.cells<50][['governorate','cells']].to_dict('records'),flush=True)
# compare all-pixel fixed-effect coefficients and sensitivity range
assoc=pd.read_csv(OUT/'spatial_rainfall_ndvi_associations.csv');base=assoc[(assoc.class_code==0)&(assoc.configuration=='t1_consecutive')]
print('PRIMARY_ASSOCIATIONS\n',base[['metric','cell_season_pairs','unique_cells','two_way_fixed_effect_partial_rank_rho','two_way_fixed_effect_partial_rank_rho_controlling_season_precip']].to_string(index=False),flush=True)
