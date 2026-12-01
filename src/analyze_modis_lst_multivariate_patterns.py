import pandas as pd, numpy as np
from pathlib import Path
from scipy.cluster.vq import kmeans2, whiten
from scipy.spatial.distance import cdist
from scipy.stats import zscore
import matplotlib.pyplot as plt
root=Path('.'); out=root/'outputs/reports/chirps_v3_rnl_daily_events'; web=root/'web'; assets=web/'assets'; assets.mkdir(exist_ok=True)
d=pd.read_csv(out/'modis_lst_spatial_cellwise_associations.csv')
rels=['Day-night LST difference -> NDVI','Daytime LST -> NDVI','Nighttime LST -> NDVI','Wet-day frequency -> daytime LST','Longest dry spell -> daytime LST','Event count -> daytime LST']
# Pivot cellwise raw and partial associations, plus stability proportions for each relationship.
parts=[]
for rel in rels:
 s=d[d.relationship.eq(rel)].drop_duplicates('cell_id').set_index('cell_id')
 s=s[['raw_spearman','partial_rank_precip_year','raw_loso_same_sign_pct','partial_loso_same_sign_pct']].rename(columns={c:f'{rel}|{c}' for c in ['raw_spearman','partial_rank_precip_year','raw_loso_same_sign_pct','partial_loso_same_sign_pct']})
 parts.append(s)
wide=pd.concat(parts,axis=1).dropna()
# Keep all feature dimensions but use robust standard scaling; stability fields transformed to [0,1].
X=wide.to_numpy(float); med=np.median(X,axis=0); q1=np.quantile(X,.25,axis=0); q3=np.quantile(X,.75,axis=0); scale=q3-q1; scale[scale<1e-8]=1
Z=np.clip((X-med)/scale,-5,5)
rng=np.random.default_rng(20261201); sample_idx=rng.choice(len(Z),min(1600,len(Z)),replace=False); sil=[]; fits={}
for k in range(2,7):
 cent,lab=kmeans2(Z,k,minit='++',iter=100,seed=20261201,missing='raise'); fits[k]=(cent,lab)
 # silhouette on reproducible sample; distances in standardized feature space
 ix=sample_idx; ds=cdist(Z[ix],cent); sl=[]
 for ii,li in enumerate(lab[ix]):
  a=np.mean(np.linalg.norm(Z[ix][lab[ix]==li]-Z[ix][ii],axis=1)) if np.sum(lab[ix]==li)>1 else 0
  b=min(np.mean(np.linalg.norm(Z[ix][lab[ix]==j]-Z[ix][ii],axis=1)) for j in range(k) if j!=li)
  sl.append((b-a)/max(a,b) if max(a,b)>0 else 0)
 sil.append({'k':k,'sample_n':len(ix),'silhouette_mean':float(np.mean(sl)),'minimum_cluster_n':int(np.bincount(lab,minlength=k).min())})
score=pd.DataFrame(sil); best=int(score.sort_values(['silhouette_mean','k'],ascending=[False,True]).iloc[0].k); cent,lab=fits[best]
meta=d[d.relationship.eq(rels[0])].drop_duplicates('cell_id').set_index('cell_id')[['longitude','latitude','adm1_name','macroregion','dominant_class','dominant_class_code','seasons_available']]
result=meta.join(wide); result['pattern_cluster']=lab+1
result.to_csv(out/'modis_lst_multivariate_pattern_clusters.csv',index_label='cell_id'); result.to_csv(assets/'modis-lst-multivariate-pattern-clusters.csv',index_label='cell_id')
score.to_csv(out/'modis_lst_pattern_cluster_selection.csv',index=False)
profile=result.groupby('pattern_cluster').agg(cells=('longitude','size'),median_lon=('longitude','median'),median_lat=('latitude','median')).reset_index()
# relationship profile medians by cluster, raw and adjusted association and stability.
for c in wide.columns: profile[c]=result.groupby('pattern_cluster')[c].median().values
profile.to_csv(out/'modis_lst_pattern_cluster_profiles.csv',index=False); profile.to_csv(assets/'modis-lst-pattern-cluster-profiles.csv',index=False)
macro=result.groupby(['pattern_cluster','macroregion']).size().rename('cells').reset_index(); macro.to_csv(out/'modis_lst_pattern_cluster_macroregions.csv',index=False)
# Scatter map of native 0.05 degree cell centres (no interpolated surface).
fig,ax=plt.subplots(figsize=(10,9)); sc=ax.scatter(result.longitude,result.latitude,c=result.pattern_cluster,s=5,cmap='tab10',linewidths=0); ax.set(xlim=(35,43),ylim=(32,38),xlabel='Longitude',ylabel='Latitude',title=f'Syria: exploratory multivariate LST–NDVI–rainfall pattern clusters (k={best})'); ax.set_aspect('equal'); ax.grid(alpha=.2); fig.colorbar(sc,ax=ax,label='Exploratory cluster'); fig.tight_layout(); fig.savefig(web/'modis-lst-multivariate-pattern-clusters.png',dpi=220); plt.close(fig)
# Feature profile heatmap, medians standardized relative to global median/IQR.
P=profile[wide.columns].to_numpy(float); Pz=(P-med)/scale
fig,ax=plt.subplots(figsize=(16, max(4,best*.65))); im=ax.imshow(Pz,aspect='auto',cmap='coolwarm',vmin=-2.5,vmax=2.5); ax.set_yticks(range(best),[f'Cluster {i+1} (n={int(profile.iloc[i].cells)})' for i in range(best)]); ax.set_xticks(range(len(wide.columns)),[c.replace(' -> ','→').replace('Day-night LST difference','D-N LST').replace('Wet-day frequency','Wet-day').replace('Longest dry spell','Dry spell').replace('Event count','Event count').replace('raw_spearman','raw').replace('partial_rank_precip_year','partial').replace('raw_loso_same_sign_pct','raw LOSO').replace('partial_loso_same_sign_pct','partial LOSO') for c in wide.columns],rotation=90,fontsize=7); ax.set_title('Cluster median feature profiles (robust-standardized)'); fig.colorbar(im,ax=ax,label='Median deviation (IQR units)'); fig.tight_layout(); fig.savefig(web/'modis-lst-multivariate-pattern-cluster-profiles.png',dpi=220); plt.close(fig)
print('complete cells',len(result),'features',len(wide.columns),'best_k',best); print(score.to_string(index=False)); print(profile[['pattern_cluster','cells']].to_string(index=False)); print(macro.to_string(index=False))
