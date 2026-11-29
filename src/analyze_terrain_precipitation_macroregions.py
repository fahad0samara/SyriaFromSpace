from pathlib import Path
import numpy as np, pandas as pd, geopandas as gpd
from scipy.stats import spearmanr

ROOT=Path(__file__).resolve().parents[1]
REPORTS=ROOT/'outputs'/'reports'; FIGS=ROOT/'outputs'/'figures'
ADMIN=ROOT/'data'/'external'/'hdx_cod_ab_syr'/'syr_admin1.geojson'
PANEL=REPORTS/'chirps_merra2_point_season_terrain_panel.csv'
OUT=REPORTS
SEED=20261129; N_BOOT=10000
REGION_MAP={
 'Western coastal and upland belt': ['Lattakia','Tartous','Idleb','Hama','Homs'],
 'Northern and northeastern interior': ['Aleppo','Al-Hasakeh','Ar-Raqqa','Deir-ez-Zor'],
 'Southern highlands and Damascus basin': ['As-Sweida',"Dar'a",'Quneitra','Damascus','Rural Damascus'],
}

def main():
 admin=gpd.read_file(ADMIN)[['adm1_name','geometry']].to_crs('EPSG:4326')
 reverse={name:region for region,names in REGION_MAP.items() for name in names}
 assert set(admin.adm1_name)==set(reverse),(set(admin.adm1_name)-set(reverse),set(reverse)-set(admin.adm1_name))
 panel=pd.read_csv(PANEL)
 site_cols=['lon','lat','median_ratio','median_difference_mm','slope_horn_3x3_deg_copdem','tri_riley_3x3_m_copdem','local_roughness_sd_3x3_m_copdem','copdem_glo30_dsm_elevation_m']
 sites=panel.groupby(['lon','lat'],as_index=False)[site_cols[2:]].first()
 pts=gpd.GeoDataFrame(sites,geometry=gpd.points_from_xy(sites.lon,sites.lat),crs='EPSG:4326')
 joined=gpd.sjoin(pts,admin,how='left',predicate='within')
 dup=joined.groupby(['lon','lat']).size()
 if (dup>1).any(): raise RuntimeError(f'Points assigned to multiple admin polygons: {int((dup>1).sum())}')
 if joined.adm1_name.isna().any(): raise RuntimeError(f'Unassigned sites: {joined[joined.adm1_name.isna()][["lon","lat"]].to_dict("records")}')
 joined['macro_region']=joined.adm1_name.map(reverse)
 if joined.macro_region.isna().any(): raise RuntimeError('Missing region mapping')
 joined.drop(columns=['geometry','index_right'],errors='ignore').to_csv(OUT/'terrain_precipitation_region_site_assignments.csv',index=False)
 panel=panel.merge(joined[['lon','lat','adm1_name','macro_region']],on=['lon','lat'],validate='many_to_one')
 if panel.groupby(['lon','lat']).season_year.nunique().min()!=24: raise RuntimeError('Incomplete site season panel')
 site_summary=panel.groupby(['lon','lat','adm1_name','macro_region'],as_index=False).agg(
  n_seasons=('season_year','nunique'),median_ratio=('ratio','median'),median_difference_mm=('difference_mm','median'),median_chirps_mm=('chirps_season_mm','median'),median_merra2_mm=('merra2_season_mm','median'),
  median_slope_deg=('slope_horn_3x3_deg_copdem','first'),median_tri_m=('tri_riley_3x3_m_copdem','first'),median_roughness_sd_m=('local_roughness_sd_3x3_m_copdem','first'),elevation_m=('copdem_glo30_dsm_elevation_m','first'))
 site_summary['ratio_of_medians']=site_summary.median_chirps_mm/site_summary.median_merra2_mm
 site_summary.to_csv(OUT/'terrain_precipitation_region_site_summary.csv',index=False)
 rng=np.random.default_rng(SEED); rows=[]
 for region,g in site_summary.groupby('macro_region',sort=False):
  n=len(g)
  for metric in ['median_ratio','ratio_of_medians','median_difference_mm','median_chirps_mm','median_merra2_mm','median_slope_deg','median_tri_m','median_roughness_sd_m','elevation_m']:
   vals=g[metric].dropna().to_numpy(float)
   if len(vals)==0: continue
   boots=np.median(rng.choice(vals,size=(N_BOOT,len(vals)),replace=True),axis=1)
   rows.append({'macro_region':region,'metric':metric,'n_locations':n,'median_across_locations':float(np.median(vals)),'q25_across_locations':float(np.quantile(vals,.25)),'q75_across_locations':float(np.quantile(vals,.75)),'bootstrap_2_5pct':float(np.quantile(boots,.025)),'bootstrap_97_5pct':float(np.quantile(boots,.975)),'bootstrap_replicates':N_BOOT,'seed':SEED})
 pd.DataFrame(rows).to_csv(OUT/'terrain_precipitation_region_summary.csv',index=False)
 # Regional seasonal medians: each location-season first, then equal-weight median across locations.
 season=panel.groupby(['macro_region','season_year'],as_index=False).agg(n_locations=('lon',lambda x: x.groupby([panel.loc[x.index,'lon'],panel.loc[x.index,'lat']]).ngroups),median_ratio=('ratio','median'),median_chirps_mm=('chirps_season_mm','median'),median_merra2_mm=('merra2_season_mm','median'),median_difference_mm=('difference_mm','median'))
 season['ratio_of_regional_medians']=season.median_chirps_mm/season.median_merra2_mm
 season.to_csv(OUT/'terrain_precipitation_region_seasonal.csv',index=False)
 # Within-region associations use the 76 independent-in-definition site summaries, not 1,824 rows.
 corr=[]
 for region,g in site_summary.groupby('macro_region',sort=False):
  for terrain in ['median_slope_deg','median_tri_m','median_roughness_sd_m','elevation_m']:
   for response in ['median_ratio','ratio_of_medians','median_difference_mm']:
    x=g[terrain].to_numpy(float); y=g[response].to_numpy(float)
    valid=np.isfinite(x)&np.isfinite(y); n=int(valid.sum())
    rho=float(spearmanr(x[valid],y[valid]).statistic) if n>=5 and np.unique(x[valid]).size>1 and np.unique(y[valid]).size>1 else np.nan
    corr.append({'macro_region':region,'terrain_metric':terrain,'response':response,'n_locations':n,'spearman_rho':rho,'interpretation':'descriptive; small regional site sample; spatial dependence not removed'})
 pd.DataFrame(corr).to_csv(OUT/'terrain_precipitation_region_associations.csv',index=False)
 # Admin1 distribution and sample counts.
 counts=joined.groupby(['macro_region','adm1_name']).size().rename('n_sample_locations').reset_index()
 counts.to_csv(OUT/'terrain_precipitation_region_admin1_counts.csv',index=False)
 # Map sampling points and administrative polygons, emphasizing region assignment.
 import matplotlib
 matplotlib.use('Agg')
 import matplotlib.pyplot as plt
 colors=['#176b87','#c16b3b','#5b8c5a']
 fig,ax=plt.subplots(figsize=(9,9))
 admin2=admin.copy(); admin2['macro_region']=admin2.adm1_name.map(reverse)
 for color,(region,g) in zip(colors,admin2.groupby('macro_region',sort=False)):
  g.plot(ax=ax,facecolor=color,edgecolor='#f4f1e9',linewidth=.8,alpha=.45,label=region)
 for color,(region,g) in zip(colors,joined.groupby('macro_region',sort=False)):
  ax.scatter(g.lon,g.lat,s=28,c=color,edgecolor='white',linewidth=.55,label=f'{region} sites',zorder=4)
 ax.set_xlim(35.5,42.5); ax.set_ylim(32,37.5); ax.set_xlabel('Longitude (°E)'); ax.set_ylabel('Latitude (°N)'); ax.set_title('Syria: analytical macroregions and 0.5° comparison sites',weight='bold'); ax.grid(alpha=.18); ax.legend(loc='lower left',fontsize=7,frameon=True); fig.tight_layout(); fig.savefig(FIGS/'terrain_precipitation_macroregions.png',dpi=220,bbox_inches='tight'); plt.close(fig)
 print('REGION SITE COUNTS'); print(joined.groupby('macro_region').size().to_string())
 print('\nADMIN1 COUNTS'); print(counts.to_string(index=False))
 print('\nREGIONAL METRICS'); print(pd.read_csv(OUT/'terrain_precipitation_region_summary.csv').query("metric in ['median_ratio','ratio_of_medians','median_difference_mm','median_slope_deg']").to_string(index=False))
 print('\nWITHIN REGION SLOPE ASSOCIATIONS'); print(pd.read_csv(OUT/'terrain_precipitation_region_associations.csv').query("terrain_metric=='median_slope_deg' and response in ['median_ratio','ratio_of_medians']").to_string(index=False))
 print('\nSEASON ROWS',len(season),'site rows',len(site_summary))
if __name__=='__main__': main()
