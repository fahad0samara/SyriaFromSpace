import pandas as pd, numpy as np
import scipy.stats as st
from pathlib import Path
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
root=Path('.'); out=root/'outputs/reports'; docs=root/'docs'; web=root/'web'
d=pd.read_csv(out/'chirps_imerg_full_period_governorate_seasonal_area_weighted.csv')
# three consecutive 8-season windows, defined chronologically
seasons=sorted(d.season.unique()); windows={ 'Early (2001–09)':seasons[:8], 'Middle (2009–17)':seasons[8:16], 'Recent (2017–25)':seasons[16:] }
d['period']=d.season.map({s:p for p,ss in windows.items() for s in ss})
period=d.groupby(['governorate','period']).agg(median_ratio=('ratio','median'),median_difference_mm=('difference_mm','median'),season_ratio_above1=('ratio',lambda x:int((x>1).sum())),n_seasons=('season','nunique'),median_chirps=('chirps_season_mm','median'),median_imerg=('imerg_season_mm','median')).reset_index()
period.to_csv(out/'chirps_imerg_governorate_period_stability.csv',index=False)
# Rankings, top quartile stability, Spearman ranking concordance between windows
rank=period.pivot(index='governorate',columns='period',values='median_ratio')
labels=list(windows)
cor=[]
for i in range(len(labels)):
 for j in range(i+1,len(labels)):
  rho=st.spearmanr(rank[labels[i]],rank[labels[j]])
  cor.append({'period1':labels[i],'period2':labels[j],'spearman_rank_rho':rho.statistic,'p_descriptive':rho.pvalue})
rankcorr=pd.DataFrame(cor); rankcorr.to_csv(out/'chirps_imerg_governorate_period_rank_correlations.csv',index=False)
# Macroregion grouping
mapping={'West/coastal/upland':['Lattakia','Tartous','Idlib','Hama','Homs'],'North/northeast':['Aleppo','Al-Hasakeh','Ar-Raqqa','Deir-ez-Zor'],'South/Damascus':['As-Sweida','Dar\'a','Quneitra','Damascus','Rural Damascus']}
macro=[]
for region,gs in mapping.items():
 for per,ss in windows.items():
  x=d[(d.governorate.isin(gs))&(d.period==per)]
  for season,g in x.groupby('season'):
   # aggregate using seasonal totals area-weighted governorate totals (not mean of ratios)
   macro.append({'macroregion':region,'period':per,'season':season,'ratio':g.chirps_season_mm.sum()/g.imerg_season_mm.sum(),'difference_mm':g.difference_mm.sum(),'chirps_mm':g.chirps_season_mm.sum(),'imerg_mm':g.imerg_season_mm.sum()})
macro=pd.DataFrame(macro); ms=macro.groupby(['macroregion','period']).agg(median_season_ratio=('ratio','median'),median_difference_mm=('difference_mm','median'),seasons_ratio_above1=('ratio',lambda x:int((x>1).sum())),n_seasons=('season','nunique')).reset_index(); ms.to_csv(out/'chirps_imerg_macroregion_period_stability.csv',index=False)
# national aggregate seasonal ratio each season, then window
nat=d.groupby('season').agg(ch=('chirps_season_mm','sum'),im=('imerg_season_mm','sum')).reset_index(); nat['ratio']=nat.ch/nat.im; nat['period']=nat.season.map({s:p for p,ss in windows.items() for s in ss}); ns=nat.groupby('period').agg(median_ratio=('ratio','median'),median_difference_mm=('ch',lambda x:np.nan),season_ratio_above1=('ratio',lambda x:int((x>1).sum())),n_seasons=('season','nunique')).reset_index(); ns.to_csv(out/'chirps_imerg_national_period_stability.csv',index=False)
# Bootstrap temporal seasons (not spatial) 10k draws, national + macro ratios based paired seasons
rng=np.random.default_rng(20261130); draws=[]
for per,ss in windows.items():
 x=nat[nat.period==per]
 for _ in range(10000):
  sample=x.iloc[rng.integers(0,len(x),len(x))]; draws.append({'period':per,'ratio_median':sample.ratio.median(),'ratio_mean':sample.ratio.mean()})
b=pd.DataFrame(draws); ci=b.groupby('period').agg(median_ratio_boot_lo=('ratio_median',lambda x:x.quantile(.025)),median_ratio_boot_hi=('ratio_median',lambda x:x.quantile(.975)),mean_ratio_boot_lo=('ratio_mean',lambda x:x.quantile(.025)),mean_ratio_boot_hi=('ratio_mean',lambda x:x.quantile(.975))).reset_index(); ci.to_csv(out/'chirps_imerg_national_period_temporal_bootstrap.csv',index=False)
# period table order
period['period']=pd.Categorical(period.period,categories=labels,ordered=True)
# Plot heatmap by governorate x period ratios
pivot=period.pivot(index='governorate',columns='period',values='median_ratio').reindex(columns=labels)
fig,ax=plt.subplots(figsize=(10,8)); im=ax.imshow(pivot.values,aspect='auto',cmap='RdBu_r',vmin=.65,vmax=1.5)
ax.set_xticks(range(len(labels)),labels); ax.set_yticks(range(len(pivot.index)),pivot.index); ax.set_title('CHIRPS / IMERG median seasonal ratio by governorate and period (8 seasons each)')
for i in range(pivot.shape[0]):
 for j in range(pivot.shape[1]): ax.text(j,i,f'{pivot.iloc[i,j]:.2f}',ha='center',va='center',fontsize=8)
fig.colorbar(im,ax=ax,label='CHIRPS / IMERG ratio'); fig.tight_layout(); fig.savefig(web/'chirps-imerg-period-stability.png',dpi=180); plt.close(fig)
# Period macroregion plot
fig,ax=plt.subplots(figsize=(10,6));
for region,g in ms.groupby('macroregion'):
 g=g.set_index('period').reindex(labels); ax.plot(range(3),g.median_season_ratio,marker='o',label=region)
ax.axhline(1,color='black',linestyle='--',linewidth=1); ax.set_xticks(range(3),labels); ax.set_ylabel('Median seasonal ratio (regional totals)'); ax.set_title('Macroregion CHIRPS / IMERG ratio across three periods'); ax.legend(); fig.tight_layout(); fig.savefig(web/'chirps-imerg-macroregion-period-stability.png',dpi=180); plt.close(fig)
# concise markdown
lines=['# Temporal stability of CHIRPS–IMERG differences by governorate and macroregion','', '## Design','', 'The 24 winters (2001–02 to 2024–25) are divided chronologically into three non-overlapping 8-winter windows: 2001–09, 2009–17 and 2017–25. The median of each governorate’s eight seasonal ratios and differences is compared across windows. The national and macroregion summaries aggregate seasonal CHIRPS and IMERG totals before forming ratios. This is a descriptive temporal stability test; bootstrap intervals resample seasons within the windows and are not spatial or product-error uncertainty intervals.','', '## Governorate median seasonal ratio', '', '| Governorate | Early | Middle | Recent |','|---|---:|---:|---:|']
for gov,row in pivot.iterrows(): lines.append(f"| {gov} | {row[labels[0]]:.3f} | {row[labels[1]]:.3f} | {row[labels[2]]:.3f} |")
lines += ['', '## Ranking consistency','',rankcorr.to_markdown(index=False),'','## Macroregion stability','','| Macroregion | Period | Median ratio | Median difference (mm) | Seasons ratio >1 |','|---|---|---:|---:|---:|']
for _,r in ms.iterrows(): lines.append(f"| {r.macroregion} | {r.period} | {r.median_season_ratio:.3f} | {r.median_difference_mm:.1f} | {int(r.seasons_ratio_above1)}/8 |")
lines += ['', '## National stability','','| Period | Median seasonal ratio | Seasons ratio >1 | n |','|---|---:|---:|---:|']
for per,ss in windows.items():
 x=nat[nat.period==per]; lines.append(f"| {per} | {x.ratio.median():.3f} | {int((x.ratio>1).sum())}/8 | 8 |")
lines += ['', '### Temporal bootstrap ranges for median national seasonal ratio','',ci.to_markdown(index=False),'','## Interpretation and limitations','','- Differences are temporally tested, not externally validated.','- Eight seasons per window is a modest sample; chronology is confounded with evolving product coverage/algorithms and hydrologic conditions.','- No spatial independence is assumed, and these intervals do not quantify measurement error.','- No national correction factor is inferred.','- Governorate ordering is examined via rank correlations, but ranking similarity is not a causal or validation test.','', '## Figures','', '![Governorate ratio heatmap](../web/chirps-imerg-period-stability.png)','', '![Macroregion temporal stability](../web/chirps-imerg-macroregion-period-stability.png)','']
(docs/'CHIRPS_IMERG_PERIOD_STABILITY.md').write_text('\n'.join(lines),encoding='utf-8')
print('period rank correlations:',rankcorr.to_string(index=False)); print('national:',nat.groupby('period').ratio.agg(['median','mean']).to_string()); print('macroregion summary:',ms.to_string(index=False)); print('governorate recent vs early:'); print(pivot.to_string())
