from pathlib import Path
import json,hashlib
import numpy as np,pandas as pd,geopandas as gpd
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
OUT=Path('outputs/work/chirps_v3_rnl_rebuild_20261215'); ADM=Path('data/external/hdx_cod_ab_syr/syr_admin1.geojson')
cell=pd.read_csv(OUT/'spatial_cellwise_temporal_ndvi_correlations.csv');boundary=gpd.read_file(ADM).to_crs('EPSG:4326')
# Spatial association atlas
specs=[('wetday_spearman','Wet-day frequency vs NDVI\nSpearman, 24-season cell series'),('wetday_partial_precip_rank','Wet-day frequency vs NDVI\nPartial rank, controlling seasonal total'),('dryspell_spearman','Longest dry spell vs NDVI\nSpearman, 24-season cell series'),('dryspell_partial_precip_rank','Longest dry spell vs NDVI\nPartial rank, controlling seasonal total')]
fig,axes=plt.subplots(2,2,figsize=(13,10),dpi=190)
for ax,(col,title) in zip(axes.flat,specs):
 boundary.boundary.plot(ax=ax,color='#303030',linewidth=.45,zorder=3)
 q=cell.dropna(subset=[col]);sc=ax.scatter(q.longitude,q.latitude,c=q[col],cmap='RdYlGn',vmin=-1,vmax=1,s=8,marker='s',linewidths=0,zorder=2)
 ax.set_title(title,fontsize=9,weight='bold');ax.set_xlim(35.4,42.7);ax.set_ylim(32.1,37.6);ax.set_aspect('equal',adjustable='box');ax.set_xlabel('Longitude');ax.set_ylabel('Latitude');ax.grid(alpha=.12)
 fig.colorbar(sc,ax=ax,fraction=.035,pad=.02,label='Correlation / partial rank coefficient')
fig.suptitle('CHIRPS v3 RNL rainfall-event / MODIS winter NDVI co-variation',fontsize=13,weight='bold');fig.text(.5,.015,'Each square is a 0.05° CHIRPS cell. MODIS NDVI is aggregated inside each footprint. Associations are descriptive, not causal.',ha='center',fontsize=8)
fig.tight_layout(rect=[0,.035,1,.96]);fig.savefig(OUT/'spatial_cellwise_ndvi_association_maps.png',bbox_inches='tight');plt.close(fig)
# Land-cover partial association heatmap
assoc=pd.read_csv(OUT/'spatial_rainfall_ndvi_associations.csv');z=assoc[(assoc.configuration=='t1_consecutive')].copy()
order=['All valid MODIS pixels','Tree cover','Shrubland','Grassland','Cropland','Built-up','Bare / sparse vegetation','Herbaceous wetland']
metrics=['wet_day_frequency_pct','event_count','longest_dry_spell_days','mean_event_duration_days','top_event_share_season_pct']
labels=['Wet-day frequency','Event count','Longest dry spell','Mean event duration','Top-event share']
mat=z.pivot(index='landcover_class',columns='metric',values='two_way_fixed_effect_partial_rank_rho_controlling_season_precip').reindex(index=order,columns=metrics)
fig,ax=plt.subplots(figsize=(11,5.5),dpi=190);im=ax.imshow(mat.to_numpy(),cmap='RdBu_r',vmin=-.15,vmax=.15,aspect='auto')
ax.set_xticks(range(len(labels)),labels,rotation=25,ha='right');ax.set_yticks(range(len(order)),order);ax.set_title('Partial rank associations by land-cover class\nCell and season fixed effects + seasonal precipitation control',fontsize=11,weight='bold')
for i in range(len(order)):
 for j in range(len(labels)):
  v=mat.iloc[i,j];ax.text(j,i,'n/a' if pd.isna(v) else f'{v:+.3f}',ha='center',va='center',fontsize=8,color='black')
fig.colorbar(im,ax=ax,label='Partial rank coefficient');fig.tight_layout();fig.savefig(OUT/'landcover_partial_association_heatmap.png',bbox_inches='tight');plt.close(fig)
# Make governorate table column names consistent with retained legacy output
summary=pd.read_csv(OUT/'spatial_cellwise_governorate_summary.csv')
summary=summary.rename(columns={'wetday_median':'wetday_spearman_median','wetday_positive_pct':'wetday_spearman_positive_pct','wetday_partial_precip_median':'wetday_partial_precip_rank_median','wetday_partial_precip_positive_pct':'wetday_partial_precip_rank_positive_pct','dryspell_median':'dryspell_spearman_median','dryspell_positive_pct':'dryspell_spearman_positive_pct','dryspell_partial_precip_median':'dryspell_partial_precip_rank_median','dryspell_partial_precip_positive_pct':'dryspell_partial_precip_rank_positive_pct'})
summary.to_csv(OUT/'spatial_cellwise_governorate_summary.csv',index=False,float_format='%.6f')
# Final summary report
cov=pd.read_csv(OUT/'spatial_modis_cell_coverage.csv');panel=pd.read_csv(OUT/'spatial_rainfall_ndvi_cell_panel.csv',usecols=['season','cell_id','configuration','class_code','mean_ndvi','valid_modis_pixels'])
metrics=pd.read_csv(OUT/'cell_season_event_metrics.csv',usecols=['season','cell_id','configuration'])
report={'status':'ANALYSIS_COMPLETE_ISOLATED_REVIEW_PENDING','period':'2001-10-01 to 2025-04-30','seasons':24,'rainfall_cell_season_config_rows':len(metrics),'ndvi_cell_season_landcover_rows':536381,'rainfall_ndvi_join_rows':len(panel),'join_unique_cells':int(panel.cell_id.nunique()),'join_unique_seasons':int(panel.season.nunique()),'configurations':panel.configuration.nunique(),'landcover_classes':[int(x) for x in sorted(panel.class_code.unique())],'ndvi_coverage_min_pct':float(cov.valid_share_pct.min()),'ndvi_coverage_max_pct':float(cov.valid_share_pct.max()),'cellwise_cells':len(cell),'cellwise_complete_24_seasons':int((cell.seasons==24).sum()),'associations':len(assoc),'governorates':len(summary),'small_governorate_samples':summary[summary.cells<50][['governorate','cells']].to_dict('records'),'figures':['spatial_cellwise_ndvi_association_maps.png','landcover_partial_association_heatmap.png'],'event_catalogue_rebuilt':False,'production_outputs_modified':False,'causal_inference':False,'limitations':['CHIRPS daily timing is ERA5-driven disaggregation of pentadal totals, not independent daily gauge observations.','MODIS NDVI is aggregated to CHIRPS 0.05-degree footprints; no fine-scale rainfall is inferred.','WorldCover 2021 classes are fixed across all historical seasons.','Rainfall exposure is cell-wide and repeated across land-cover strata.','No comprehensive local gauge/field validation; no causal claims.','Cellwise 24-season correlations are exploratory and spatially dependent.']}
(OUT/'analysis_completion_report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print('FIGURES',[ (p.name,round(p.stat().st_size/1024,1)) for p in [OUT/'spatial_cellwise_ndvi_association_maps.png',OUT/'landcover_partial_association_heatmap.png']])
print('FINAL_REPORT',json.dumps(report),flush=True)
