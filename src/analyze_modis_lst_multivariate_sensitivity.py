from pathlib import Path
import json
import numpy as np
import pandas as pd
from scipy.cluster.vq import kmeans2, whiten
from scipy.spatial.distance import cdist
from scipy.stats import median_abs_deviation

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'outputs/reports/chirps_v3_rnl_daily_events'
IN=BASE/'modis_lst_multivariate_pattern_clusters.csv'
OUT=BASE/'modis_lst_multivariate_sensitivity.csv'
REPORT=ROOT/'web/MODIS_LST_MULTIVARIATE_PATTERN_SENSITIVITY.md'
RNG=20261201
rels=['Day-night LST difference -> NDVI','Daytime LST -> NDVI','Nighttime LST -> NDVI','Wet-day frequency -> daytime LST','Longest dry spell -> daytime LST','Event count -> daytime LST']
metrics=['raw_spearman','partial_rank_precip_year','raw_loso_same_sign_pct','partial_loso_same_sign_pct']
meta=['cell_id','longitude','latitude','adm1_name','macroregion','dominant_class','dominant_class_code','seasons_available','pattern_cluster']
df=pd.read_csv(IN)
feature_cols=[f'{r}|{m}' for r in rels for m in metrics]
# Scenarios preserve the original cellwise complete-case population except where explicitly noted.
scenarios={
 'all_24_features':feature_cols,
 'raw_correlations_only': [f'{r}|raw_spearman' for r in rels],
 'precip_year_adjusted_only': [f'{r}|partial_rank_precip_year' for r in rels],
 'raw_and_adjusted_correlations': [f'{r}|{m}' for r in rels for m in ['raw_spearman','partial_rank_precip_year']],
 'LOSO_stability_only': [f'{r}|{m}' for r in rels for m in ['raw_loso_same_sign_pct','partial_loso_same_sign_pct']],
 'exclude_bare_sparse_cells': feature_cols,
}

def ari(a,b):
    tab=pd.crosstab(pd.Series(a),pd.Series(b)).to_numpy(dtype=float)
    comb=lambda x: x*(x-1)/2
    nij=comb(tab).sum(); ai=comb(tab.sum(axis=1)).sum(); bj=comb(tab.sum(axis=0)).sum(); n=len(a); total=comb(n)
    if total==0: return float('nan')
    expected=ai*bj/total; maximum=(ai+bj)/2
    return float((nij-expected)/(maximum-expected)) if maximum!=expected else 1.0

def robust(X):
    med=np.nanmedian(X,axis=0); q1=np.nanpercentile(X,25,axis=0); q3=np.nanpercentile(X,75,axis=0)
    scale=q3-q1; scale[scale<1e-8]=1.0
    return np.clip((X-med)/scale,-5,5)

def silhouette_sample(X, labels, seed=RNG, nmax=1200):
    rng=np.random.default_rng(seed); ix=np.arange(len(X))
    if len(ix)>nmax: ix=np.sort(rng.choice(ix,nmax,replace=False))
    x=X[ix]; lab=np.asarray(labels)[ix]; D=cdist(x,x,'euclidean'); vals=[]
    for i,c in enumerate(lab):
        same=np.where(lab==c)[0]; same=same[same!=i]
        if len(same)==0: continue
        a=D[i,same].mean(); b=min(D[i,lab==other].mean() for other in np.unique(lab) if other!=c)
        vals.append((b-a)/max(a,b) if max(a,b)>0 else 0)
    return float(np.mean(vals)),len(ix)

def components(frame, labels):
    coords=np.round(frame[['longitude','latitude']].to_numpy(),3)
    lookup={(x,y):i for i,(x,y) in enumerate(coords)}
    out=[]
    for c in sorted(np.unique(labels)):
        inds=set(np.where(labels==c)[0]); unseen=set(inds); sizes=[]
        while unseen:
            stack=[unseen.pop()]; n=0
            while stack:
                i=stack.pop(); n+=1; x,y=coords[i]
                for key in [(round(x+.05,3),y),(round(x-.05,3),y),(x,round(y+.05,3)),(x,round(y-.05,3))]:
                    j=lookup.get(key)
                    if j is not None and j in unseen and labels[j]==c:
                        unseen.remove(j); stack.append(j)
            sizes.append(n)
        out.append((int(c),len(inds),len(sizes),max(sizes),max(sizes)/len(inds)))
    return out

# The original model's 6,967-row population is the comparison baseline.
base=df.dropna(subset=feature_cols).copy().reset_index(drop=True)
baseX=robust(base[feature_cols].to_numpy(float))
base_labels=base['pattern_cluster'].to_numpy(int)
rows=[]; label_sets={}; silhouette_k={}
# Baseline reference diagnostics.
for k in [2,3,4,5,6]:
    if k==2: lab=base_labels
    else:
        cent,lab=kmeans2(baseX,k,minit='++',iter=100,seed=RNG,missing='raise')
        lab=lab.astype(int)
    sil,n=silhouette_sample(baseX,lab,seed=RNG)
    silhouette_k[k]=sil
    if k==2: continue
    rows.append({'scenario':f'full_features_k{k}','n_cells':len(base),'n_features':len(feature_cols),'k':k,'silhouette':sil,'ARI_vs_original':np.nan,'matched_label_agreement':np.nan,'largest_component_share_cluster1':np.nan,'largest_component_share_cluster2':np.nan,'notes':'Alternative k; labels not compared to k=2'})

for name,cols in scenarios.items():
    sub=base.copy()
    if name=='exclude_bare_sparse_cells': sub=sub[~sub['dominant_class'].astype(str).str.lower().str.contains('bare|sparse')].copy()
    X=robust(sub[cols].to_numpy(float))
    cent,lab=kmeans2(X,2,minit='++',iter=100,seed=RNG,missing='raise'); lab=lab.astype(int)
    sil,n=silhouette_sample(X,lab,seed=RNG)
    if name=='all_24_features':
        # Refit on the same features/population to check algorithmic repeatability.
        pass
    if name!='exclude_bare_sparse_cells':
        ari_v=ari(sub['pattern_cluster'].to_numpy(int),lab)
        # label-invariant cell agreement after optimal 2-label alignment
        ref=sub['pattern_cluster'].to_numpy(int)
        tab=pd.crosstab(pd.Series(ref),pd.Series(lab)).to_numpy()
        agree=max((tab[0,0]+tab[1,1]),(tab[0,1]+tab[1,0]))/len(ref)
    else:
        ref=sub['pattern_cluster'].to_numpy(int); ari_v=ari(ref,lab)
        tab=pd.crosstab(pd.Series(ref),pd.Series(lab)).to_numpy()
        agree=max((tab[0,0]+tab[1,1]),(tab[0,1]+tab[1,0]))/len(ref)
    comps=components(sub,lab)
    comp_share={c:(share) for c,nc,ncomp,mx,share in comps}
    cluster_ids=sorted(np.unique(lab))
    rows.append({'scenario':name,'n_cells':len(sub),'n_features':len(cols),'k':2,'silhouette':sil,'ARI_vs_original':ari_v,'matched_label_agreement':agree,'largest_component_share_cluster1':comp_share.get(cluster_ids[0],np.nan),'largest_component_share_cluster2':comp_share.get(cluster_ids[1],np.nan),'notes':'Excluded bare/sparse dominant-footprint cells' if name=='exclude_bare_sparse_cells' else 'Same cells; alternative feature subset'})
    label_sets[name]=(sub,lab,comps)

# Add explicit cluster size and dominant land-cover composition per scenario.
composition=[]
for name,(sub,lab,comps) in label_sets.items():
    for c in sorted(np.unique(lab)):
        part=sub.loc[lab==c]
        for lc,nc in part['dominant_class'].fillna('Unknown').value_counts().items():
            composition.append({'scenario':name,'cluster':int(c),'dominant_class':lc,'cells':int(nc),'cluster_share':float(nc/len(part))})
summary=pd.DataFrame(rows)
compdf=pd.DataFrame(composition)
summary.to_csv(OUT,index=False)
compdf.to_csv(BASE/'modis_lst_multivariate_sensitivity_landcover.csv',index=False)
# Build a concise reproducible report.
full=summary[summary.scenario=='all_24_features'].iloc[0]
lines=['# Sensitivity analysis of exploratory MODIS LST multivariate patterns','',
'## Purpose and design','',
'This audit tests whether the exploratory two-cluster solution depends on the selected feature family or on bare/sparse-dominated cells. The reference solution uses 24 robust-standardised features (six relationships ? raw/precipitation-and-year-adjusted Spearman estimates ? raw/adjusted leave-one-season-out sign persistence), 6,967 complete cells and k=2. Alternative models retain k=2 and the same robust median/IQR scaling and deterministic seed. Feature subsets are: raw correlations only, adjusted correlations only, raw plus adjusted correlations, and LOSO stability only. A separate model removes cells whose dominant footprint class is bare/sparse. The land-cover class is not a clustering feature in any model; it is only a post-clustering descriptor. Alternative k=3?6 fits are also evaluated on the full feature matrix.','',
'## Results','',
'| Model | Cells | Features | Silhouette | Adjusted Rand index vs reference | Label-aligned agreement | Largest component share, cluster 1 / 2 |',
'|---|---:|---:|---:|---:|---:|---:|']
for _,r in summary.iterrows():
    if str(r.scenario).startswith('full_features_k'): continue
    lines.append(f"| {r.scenario} | {int(r.n_cells)} | {int(r.n_features)} | {r.silhouette:.3f} | {r.ARI_vs_original:.3f} | {r.matched_label_agreement:.1%} | {r.largest_component_share_cluster1:.1%} / {r.largest_component_share_cluster2:.1%} |")
lines += ['', '### Alternative cluster counts','', '| k | Silhouette |','|---:|---:|']
for k,v in silhouette_k.items(): lines.append(f'| {k} | {v:.3f} |')
lines += ['', '## Interpretation and limitations','',
'ARI and aligned agreement compare each alternative partition with the reference labels; they are not validation against an external truth. Silhouette values indicate geometric separation in the corresponding feature space and are not directly equivalent across feature subsets. Rook-neighbour components are calculated on the native 0.05? cell-centre grid; largest-component share describes spatial connectedness, not a significance test. The bare/sparse exclusion is a population sensitivity test, not a statistical control for land cover. Cluster labels are arbitrary and can swap between fits. The original k=2 solution remains exploratory: moderate/low separation, strong spatial autocorrelation, non-independent cells, only 23 winter seasons underlying cellwise time correlations, and possible land-cover, phenology, irrigation, terrain and climate confounding. Neither the clusters nor their component maps should be presented as validated climatic/ecological zones or causal mechanisms.','',
'## Reproducibility','',
'Script: `src/analyze_modis_lst_multivariate_sensitivity.py`. Outputs: `modis_lst_multivariate_sensitivity.csv` and `modis_lst_multivariate_sensitivity_landcover.csv`. Random seed: 20261201. K-means initialisation: k-means++, 100 iterations. Silhouette: deterministic sample up to 1,200 cells. Spatial connectivity: rook adjacency on rounded 0.05? grid.']
REPORT.write_text('\n'.join(lines)+'\n',encoding='utf-8')
print(summary.to_string(index=False))
print('\nK silhouette',silhouette_k)
print('\nLandcover composition rows',len(compdf))
