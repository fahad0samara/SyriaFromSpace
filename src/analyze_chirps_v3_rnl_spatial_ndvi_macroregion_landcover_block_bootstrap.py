"""Spatial block-bootstrap sensitivity for cellwise temporal rainfall-event/NDVI correlations."""
from pathlib import Path
import numpy as np,pandas as pd
from scipy.stats import rankdata
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'outputs/reports/chirps_v3_rnl_daily_events'
PANEL=OUT/'spatial_rainfall_ndvi_cell_panel.csv';GRID=ROOT/'data/external/chirps_v3_daily_rnl_syria/grid_cells.csv'
REGIONS={'North/northeast':['Aleppo','Al-Hasakeh','Ar-Raqqa','Deir-ez-Zor'],'West/coastal/upland':['Lattakia','Tartous','Idleb','Hama','Homs'],'South/Damascus':['As-Sweida',"Dar'a",'Quneitra','Damascus','Rural Damascus']}
RMAP={g:r for r,gs in REGIONS.items() for g in gs};CLASSES={0:'All pixels',10:'Tree cover',20:'Shrubland',30:'Grassland',40:'Cropland',50:'Built-up',60:'Bare/sparse'}
METRICS={'wet_day_frequency_pct':'Wet-day frequency','longest_dry_spell_days':'Longest dry spell'}
WIDTHS=(0.25,0.5,1.0);REPS=1000;SEED=20261201;MIN_SEASONS=18

def rho(a,b):
 a=rankdata(np.asarray(a,float));b=rankdata(np.asarray(b,float))
 if np.std(a)==0 or np.std(b)==0:return np.nan
 return float(np.corrcoef(a,b)[0,1])
def partial_rho(x,y,p):
 x=rankdata(np.asarray(x,float));y=rankdata(np.asarray(y,float));p=rankdata(np.asarray(p,float))
 if np.std(p)==0:return np.nan
 A=np.column_stack([np.ones(len(p)),p]);rx=x-A@np.linalg.lstsq(A,x,rcond=None)[0];ry=y-A@np.linalg.lstsq(A,y,rcond=None)[0]
 if np.std(rx)==0 or np.std(ry)==0:return np.nan
 return float(np.corrcoef(rx,ry)[0,1])
def main():
 cols=['season','cell_id','configuration','season_precip_mm','adm1_name','class_code','mean_ndvi',*METRICS]
 chunks=[]
 for c in pd.read_csv(PANEL,usecols=cols,chunksize=250000):
  c=c[c.configuration.eq('t1_consecutive') & c.class_code.isin(CLASSES)].copy()
  c['macroregion']=c.adm1_name.map(RMAP)
  if c.macroregion.isna().any():raise ValueError('Unmapped governorate')
  chunks.append(c)
 d=pd.concat(chunks,ignore_index=True)
 if d.duplicated(['season','cell_id','class_code']).any():raise ValueError('Duplicate cell-season-class')
 # A cell is retained only with at least 18 matched winters for its own land-cover stratum.
 rows=[]
 for (region,code,cell),g in d.groupby(['macroregion','class_code','cell_id'],sort=False):
  if len(g)<MIN_SEASONS:continue
  g=g.sort_values('season')
  for metric,label in METRICS.items():
   z=g[['mean_ndvi','season_precip_mm',metric]].dropna()
   if len(z)<MIN_SEASONS:continue
   rows.append({'macroregion':region,'class_code':code,'landcover_class':CLASSES[code],'cell_id':cell,'longitude':float(g.longitude.iloc[0]) if 'longitude' in g else np.nan,'latitude':float(g.latitude.iloc[0]) if 'latitude' in g else np.nan,'metric':metric,'metric_label':label,'seasons':len(z),'raw_cellwise_spearman':rho(z[metric],z.mean_ndvi),'precip_partial_cellwise_rank':partial_rho(z[metric],z.mean_ndvi,z.season_precip_mm)})
 cells=pd.DataFrame(rows)
 grid=pd.read_csv(GRID,usecols=['cell_id','longitude','latitude'])
 cells=cells.drop(columns=['longitude','latitude']).merge(grid,on='cell_id',how='left',validate='many_to_one')
 if cells[['longitude','latitude']].isna().any().any():raise ValueError('Missing grid coordinates')
 rng=np.random.default_rng(SEED);summ=[];repout=[]
 for width in WIDTHS:
  cells['block_id']=np.floor(cells.longitude/width).astype(int).astype(str)+'_'+np.floor(cells.latitude/width).astype(int).astype(str)
  for (region,code,metric),g in cells.groupby(['macroregion','class_code','metric'],sort=False):
   for field,fieldlabel in [('raw_cellwise_spearman','Raw'),('precip_partial_cellwise_rank','Precipitation-adjusted')]:
    z=g[['cell_id','block_id',field]].dropna();block=z.groupby('block_id')[field].median();nblocks=len(block)
    observed=float(z[field].median());balanced=float(block.median())
    if nblocks<5: low=high=np.nan;valid=0
    else:
     arr=block.to_numpy();draw=rng.integers(0,nblocks,size=(REPS,nblocks));boot=np.median(arr[draw],axis=1);low,high=np.quantile(boot,[.025,.975]);valid=REPS
    summ.append({'block_width_degrees':width,'macroregion':region,'class_code':code,'landcover_class':CLASSES[code],'metric':metric,'metric_label':METRICS[metric],'association':fieldlabel,'cells':len(z),'spatial_blocks':nblocks,'median_cellwise_rho':observed,'median_block_rho':balanced,'bootstrap_ci_2_5':low,'bootstrap_ci_97_5':high,'bootstrap_replicates':valid,'seed':SEED,'minimum_seasons_per_cell':MIN_SEASONS,'resampling_unit':'spatial block; median cellwise temporal correlation'})
 res=pd.DataFrame(summ);res.to_csv(OUT/'spatial_ndvi_macroregion_landcover_block_bootstrap.csv',index=False,float_format='%.8f')
 cells.to_csv(OUT/'spatial_ndvi_macroregion_landcover_cellwise_correlations.csv',index=False,float_format='%.8f')
 print('cellwise rows',len(cells),'summary rows',len(res),'bootstrap reps',REPS,flush=True)
 print(res[(res.class_code.eq(0))&(res.block_width_degrees.eq(.5))].to_string(index=False,float_format=lambda x:f'{x:.3f}'),flush=True)
if __name__=='__main__':main()
