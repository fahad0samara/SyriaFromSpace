from pathlib import Path
import numpy as np, pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.cluster.vq import kmeans2

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'outputs/reports/chirps_v3_rnl_daily_events'
WEB=ROOT/'web'; ASSET=WEB/'assets/modis_lst_multivariate_patterns'; ASSET.mkdir(parents=True,exist_ok=True)
IN=BASE/'modis_lst_multivariate_pattern_clusters.csv'
rels=['Day-night LST difference -> NDVI','Daytime LST -> NDVI','Nighttime LST -> NDVI','Wet-day frequency -> daytime LST','Longest dry spell -> daytime LST','Event count -> daytime LST']
raw=[f'{r}|raw_spearman' for r in rels]
stab=[f'{r}|{m}' for r in rels for m in ['raw_loso_same_sign_pct','partial_loso_same_sign_pct']]
meta=['cell_id','longitude','latitude','adm1_name','macroregion','dominant_class','dominant_class_code','seasons_available','pattern_cluster']
df=pd.read_csv(IN).dropna(subset=raw+stab).copy().reset_index(drop=True)
def robust(x):
    x=np.asarray(x,float); med=np.median(x,axis=0); q=np.quantile(x,[.25,.75],axis=0); scale=q[1]-q[0]; scale[scale<1e-8]=1
    return np.clip((x-med)/scale,-5,5)
def fit(cols,seed):
    X=robust(df[cols].to_numpy(float)); centers,labels=kmeans2(X,2,minit='++',iter=150,seed=seed,missing='raise'); return labels.astype(int)+1
# Fit two deliberately separated feature families. Labels are arbitrary in each model.
df['raw_cluster']=fit(raw,20261201)
df['stability_cluster']=fit(stab,20261201)
# Align labels by the median raw day-night LST-difference/NDVI coefficient for comparison only.
primary=raw[0]
raw_order=df.groupby('raw_cluster')[primary].median().sort_values()
stab_order=df.groupby('stability_cluster')[primary].median().sort_values()
raw_map={int(old):i+1 for i,old in enumerate(raw_order.index)}
stab_map={int(old):i+1 for i,old in enumerate(stab_order.index)}
df['raw_cluster']=df.raw_cluster.map(raw_map).astype(int)
df['stability_cluster']=df.stability_cluster.map(stab_map).astype(int)
df['raw_vs_stability_same_cell']=np.where(df.raw_cluster==df.stability_cluster,1,0)
# Adjusted Rand is label invariant; calculate via sklearn.
tab=pd.crosstab(df.raw_cluster,df.stability_cluster).to_numpy(dtype=float)
comb=lambda x: x*(x-1)/2
nij=comb(tab).sum(); ai=comb(tab.sum(axis=1)).sum(); bj=comb(tab.sum(axis=0)).sum(); total=comb(len(df)); expected=ai*bj/total; maximum=(ai+bj)/2
ari=float((nij-expected)/(maximum-expected)) if maximum!=expected else 1.0
df[meta+['raw_cluster','stability_cluster','raw_vs_stability_same_cell']].to_csv(ASSET/'raw_vs_stability_cell_assignments.csv',index=False)
df[meta+['raw_cluster','stability_cluster','raw_vs_stability_same_cell']].to_csv(BASE/'modis_lst_raw_vs_stability_cell_assignments.csv',index=False)
# Geography and composition: counts and within-governorate / macroregion shares.
rows=[]
for model in ['raw_cluster','stability_cluster']:
    for geo in ['adm1_name','macroregion','dominant_class']:
        for (g,c),n in df.assign(_geo=df[geo].fillna('Unknown')).groupby(['_geo',model]).size().items():
            denom=int((df[geo].fillna('Unknown')==g).sum())
            rows.append({'model':model,'geography':geo,'group':g,'cluster':int(c),'cells':int(n),'group_cells':denom,'within_group_share':n/denom})
geo=pd.DataFrame(rows); geo.to_csv(ASSET/'raw_vs_stability_geography.csv',index=False)
# Cross-classification table between raw-only and stability-only assignments.
cross=pd.crosstab(df.raw_cluster,df.stability_cluster,rownames=['raw_cluster'],colnames=['stability_cluster']).reset_index(); cross.to_csv(ASSET/'raw_vs_stability_crosswalk.csv',index=False)
# Governorate-level share of raw cluster 1 and stability cluster 1; include median raw fields for interpretation.
gov=[]
for name,g in df.groupby('adm1_name'):
    row={'governorate':name,'macroregion':g.macroregion.iloc[0],'cells':len(g),'raw_cluster1_share':(g.raw_cluster==1).mean(),'stability_cluster1_share':(g.stability_cluster==1).mean(),'same_label_share':g.raw_vs_stability_same_cell.mean(),'dominant_bare_sparse_share':g.dominant_class.astype(str).str.contains('bare|sparse',case=False).mean()}
    for col in raw: row['median_'+col.split('|')[0]]=g[col].median()
    gov.append(row)
gov=pd.DataFrame(gov).sort_values('governorate'); gov.to_csv(ASSET/'raw_vs_stability_governorate.csv',index=False)
macro=[]
for name,g in df.groupby('macroregion'):
    macro.append({'macroregion':name,'cells':len(g),'raw_cluster1_share':(g.raw_cluster==1).mean(),'stability_cluster1_share':(g.stability_cluster==1).mean(),'same_label_share':g.raw_vs_stability_same_cell.mean(),'median_raw_daynight_ndvi':g[raw[0]].median(),'median_raw_night_ndvi':g[raw[2]].median()})
macro=pd.DataFrame(macro); macro.to_csv(ASSET/'raw_vs_stability_macroregion.csv',index=False)
# Visual comparison: two native cell-centre maps, same extent and discrete palette.
fig,axs=plt.subplots(1,2,figsize=(14,7),sharex=True,sharey=True)
for ax,col,title in zip(axs,['raw_cluster','stability_cluster'],['Raw correlation magnitudes only','LOSO sign-stability features only']):
    sc=ax.scatter(df.longitude,df.latitude,c=df[col],s=5,cmap='Set1',vmin=1,vmax=2,linewidths=0)
    ax.set_title(title); ax.set_xlabel('Longitude'); ax.grid(alpha=.18); ax.set_aspect('equal')
axs[0].set_ylabel('Latitude'); fig.suptitle(f'Alternative two-cluster partitions (ARI = {ari:.3f})'); fig.tight_layout(); fig.savefig(WEB/'modis-lst-raw-vs-stability-clusters.png',dpi=220); plt.close(fig)
# Governorate shares chart.
fig,ax=plt.subplots(figsize=(11,7)); y=np.arange(len(gov)); h=.36
ax.barh(y-h/2,gov.raw_cluster1_share,height=h,label='Raw-only cluster 1 share'); ax.barh(y+h/2,gov.stability_cluster1_share,height=h,label='Stability-only cluster 1 share'); ax.set_yticks(y,gov.governorate); ax.set_xlim(0,1); ax.set_xlabel('Share of matched cells'); ax.set_title('Governorate composition of alternative partitions'); ax.legend(); ax.grid(axis='x',alpha=.2); fig.tight_layout(); fig.savefig(WEB/'modis-lst-raw-vs-stability-governorates.png',dpi=220); plt.close(fig)
# Feature profiles use the original 24-feature source; these describe clusters after fitting, not training inputs for the alternative model.
source=pd.read_csv(IN)
prof=[]
for model in ['raw_cluster','stability_cluster']:
    for c,g in df.groupby(model):
        part=source[source.cell_id.isin(g.cell_id)]
        rec={'model':model,'cluster':int(c),'cells':len(g),'median_daynight_raw':part[raw[0]].median(),'median_daytime_raw':part[raw[1]].median(),'median_nighttime_raw':part[raw[2]].median(),'median_raw_loso_mean':part[[f'{r}|raw_loso_same_sign_pct' for r in rels]].median().mean(),'median_partial_loso_mean':part[[f'{r}|partial_loso_same_sign_pct' for r in rels]].median().mean(),'bare_sparse_share':g.dominant_class.astype(str).str.contains('bare|sparse',case=False).mean()}
        prof.append(rec)
profiles=pd.DataFrame(prof); profiles.to_csv(ASSET/'raw_vs_stability_cluster_profiles.csv',index=False)
# Conditional agreement within macroregions, dominant land-cover classes and governorates. Small strata (<30 cells) are omitted from this diagnostic.
def adjusted_rand(a,b):
    t=pd.crosstab(pd.Series(a),pd.Series(b)).to_numpy(dtype=float)
    comb=lambda x:x*(x-1)/2
    nij=comb(t).sum(); ai=comb(t.sum(axis=1)).sum(); bj=comb(t.sum(axis=0)).sum(); total=comb(len(a))
    expected=ai*bj/total; maximum=(ai+bj)/2
    return float((nij-expected)/(maximum-expected)) if maximum!=expected else 1.0
conditional=[]
for field in ['macroregion','dominant_class','adm1_name']:
    for group,g in df.groupby(field,dropna=False):
        if len(g)<30: continue
        conditional.append({'stratum_type':field,'stratum':str(group),'cells':len(g),'adjusted_rand_index':adjusted_rand(g.raw_cluster,g.stability_cluster),'aligned_cell_agreement':(g.raw_cluster==g.stability_cluster).mean(),'raw_cluster1_share':(g.raw_cluster==1).mean(),'stability_cluster1_share':(g.stability_cluster==1).mean()})
conditional=pd.DataFrame(conditional).sort_values(['stratum_type','stratum'])
conditional.to_csv(ASSET/'raw_vs_stability_conditional_agreement.csv',index=False)

# Report
lines=['# Geographic comparison: raw-correlation and LOSO-stability partitions','',
'## Question and method','',
'This analysis separates the two feature families implicated by the prior sensitivity audit. The raw-only model uses six cellwise raw Spearman coefficients (three LST–NDVI and three rainfall-event–daytime-LST relationships). The stability-only model uses the raw and precipitation/year-adjusted leave-one-season-out same-sign percentages for those six relationships (12 features). Both models use the same 6,967 complete CHIRPS 0.05° cells, robust median/IQR scaling with clipping at ±5 IQR, k-means++ with k=2, 150 iterations and seed 20261201. Both partitions use the same post-fit label convention: cluster 1 is the group with the more negative median raw day-night LST-difference/NDVI coefficient. This convention is for geographic comparison only; the raw coefficient is not used to fit the stability-only model. Geography is summarized by COD-AB governorate and analytical macroregion; shares are calculated within each named unit. Dominant footprint land cover is a descriptor, not a clustering feature.','',
'## Overall comparison','',
f'- Cells: {len(df):,}.',f'- Adjusted Rand index between raw-only and stability-only assignments: **{ari:.3f}** (label-invariant agreement; low values indicate different partitions).',
'- The two models are not expected to identify identical cells because they use different information: association magnitude versus persistence of sign under omission of each winter.',
'', '### Cross-tabulation (cell counts)','',cross.to_markdown(index=False),'',
'### Cluster signatures (label 1 = more negative median raw day-night LST-difference/NDVI association)','',profiles.to_markdown(index=False,floatfmt='.3f'),'', '### Macroregion composition','',macro[['macroregion','cells','raw_cluster1_share','stability_cluster1_share','same_label_share']].to_markdown(index=False,floatfmt='.3f'),'',
'### Conditional agreement within regions, land-cover classes and governorates','',
'ARI is recalculated within each stratum after fitting both models globally. Only strata with at least 30 cells are shown; Damascus (3 cells) and Quneitra (29 cells) are excluded from the governorate comparison. These are descriptive conditional comparisons, not independent validation.',
conditional.to_markdown(index=False,floatfmt='.3f'),'',
'### Governorate composition','',gov[['governorate','cells','raw_cluster1_share','stability_cluster1_share','same_label_share','dominant_bare_sparse_share']].to_markdown(index=False,floatfmt='.3f'),'',
'## Interpretation','',
'The comparison should be read as two alternative statistical partitions, not a test of which partition is true. A low ARI means the location of cells assigned to a cluster depends strongly on whether features encode raw association magnitudes or leave-one-season-out sign persistence. Differences in governorate shares can reveal geographic concentration, but administrative composition alone does not establish a physical boundary. Within-governorate variation is visible where both cluster shares are appreciable; a mixed share within a governorate indicates that the partition is not simply a governorate label. Land-cover composition is descriptive and cannot separate land-cover confounding from climate, terrain, irrigation or phenology.','',
'## Limitations','',
'Cellwise estimates are based on only 23 complete winters and are spatially autocorrelated. The k-means partition is not spatially constrained; adjacent cells are not independent validation units. LOSO sign persistence is not a confidence interval, hypothesis test or measure of effect size. The raw correlations are descriptive temporal associations. MODIS LST is surface skin temperature, not 2-m air temperature. CHIRPS v3 RNL daily-event timing inherits ERA5-based temporal disaggregation and is not independent daily gauge validation. Neither partition is a validated climatic/ecological zonation, causal map or forecast.','',
'## Reproducibility','',
'Script: `src/analyze_modis_lst_raw_vs_stability_geography.py`. Cell assignments and geographic summaries are published as CSV files under `assets/modis_lst_multivariate_patterns/`. Seed: 20261201.']
(WEB/'MODIS_LST_RAW_VS_STABILITY_GEOGRAPHY.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
print('N',len(df),'ARI',ari); print('\nCROSS\n',cross.to_string(index=False)); print('\nMACRO\n',macro.to_string(index=False)); print('\nGOV\n',gov[['governorate','cells','raw_cluster1_share','stability_cluster1_share','same_label_share','dominant_bare_sparse_share']].to_string(index=False))
