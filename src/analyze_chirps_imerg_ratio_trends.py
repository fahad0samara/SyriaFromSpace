import pandas as pd,numpy as np
from scipy.stats import theilslopes,kendalltau
from pathlib import Path
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
out=Path('outputs/reports'); docs=Path('docs'); web=Path('web')
d=pd.read_csv(out/'chirps_imerg_full_period_governorate_seasonal_area_weighted.csv'); d['year']=d.season.str[:4].astype(int)
rows=[]
for gov,g in d.groupby('governorate'):
 g=g.sort_values('year'); x=g.year.values; y=g.ratio.values; sl,inter,lo,hi=theilslopes(y,x)
 tau=kendalltau(x,y)
 rows.append({'governorate':gov,'n_seasons':len(g),'sen_slope_ratio_per_year':sl,'sen_slope_ratio_per_decade':sl*10,'kendall_tau':tau.statistic,'kendall_p_descriptive':tau.pvalue,'ratio_first_season':y[0],'ratio_last_season':y[-1],'median_first8':np.median(y[:8]),'median_last8':np.median(y[-8:]),'median_last8_minus_first8':np.median(y[-8:])-np.median(y[:8])})
trend=pd.DataFrame(rows).sort_values('sen_slope_ratio_per_decade'); trend.to_csv(out/'chirps_imerg_governorate_ratio_trends.csv',index=False)
# For each macroregion aggregate total precipitation per season before ratios
mapping={'West/coastal/upland':['Lattakia','Tartous','Idlib','Hama','Homs'],'North/northeast':['Aleppo','Al-Hasakeh','Ar-Raqqa','Deir-ez-Zor'],'South/Damascus':['As-Sweida',"Dar'a",'Quneitra','Damascus','Rural Damascus']}
mr=[]
for reg,gs in mapping.items():
 x=d[d.governorate.isin(gs)].groupby('season').agg(ch=('chirps_season_mm','sum'),im=('imerg_season_mm','sum')).reset_index(); x['ratio']=x.ch/x.im; x['year']=x.season.str[:4].astype(int); x=x.sort_values('year'); sl,inter,lo,hi=theilslopes(x.ratio,x.year); tau=kendalltau(x.year,x.ratio); mr.append({'macroregion':reg,'sen_slope_per_decade':sl*10,'first_ratio':x.ratio.iloc[0],'last_ratio':x.ratio.iloc[-1],'median_ratio':x.ratio.median(),'median_early8':x.ratio.iloc[:8].median(),'median_recent8':x.ratio.iloc[-8:].median()})
mr=pd.DataFrame(mr); mr.to_csv(out/'chirps_imerg_macroregion_ratio_trends.csv',index=False)
# plot governorate Sen slopes
fig,ax=plt.subplots(figsize=(10,7)); tr=trend.sort_values('sen_slope_ratio_per_decade'); ax.barh(tr.governorate,tr.sen_slope_ratio_per_decade); ax.axvline(0,color='black',lw=1); ax.set_xlabel('Theil-Sen change in ratio per decade'); ax.set_title('Descriptive temporal trends in governorate CHIRPS/IMERG ratio'); fig.tight_layout(); fig.savefig(web/'chirps-imerg-governorate-ratio-trends.png',dpi=180); plt.close(fig)
fig,ax=plt.subplots(figsize=(9,5));
for reg,gs in mapping.items():
 x=d[d.governorate.isin(gs)].groupby('season').agg(ch=('chirps_season_mm','sum'),im=('imerg_season_mm','sum')).reset_index(); x['ratio']=x.ch/x.im; ax.plot(range(24),x.ratio,label=reg)
ax.axhline(1,color='black',linestyle='--',lw=1); ax.set_xlabel('Winter season (2001-02 to 2024-25)'); ax.set_ylabel('Regional-total ratio'); ax.set_title('Macroregion ratios through the 24-season record'); ax.legend(); fig.tight_layout(); fig.savefig(web/'chirps-imerg-macroregion-ratio-timeseries.png',dpi=180); plt.close(fig)
lines=['# Trends in the seasonal CHIRPS/IMERG ratio','', '## Method','', 'Theil-Sen slopes and Kendall tau are calculated across 24 seasonal governorate ratios. Macroregion ratios are formed by aggregating seasonal CHIRPS and IMERG totals within the macroregion before taking the ratio. This is exploratory trend description; season-to-season serial dependence and spatial dependence mean the p-values are not treated as formal independent-observation inference, and no multiplicity correction or validation claim is made.','', '## Governorate trend estimates','','| Governorate | Sen slope per decade | Kendall tau | Median first 8 | Median last 8 | Change |','|---|---:|---:|---:|---:|---:|']
for _,r in trend.iterrows(): lines.append(f"| {r.governorate} | {r.sen_slope_ratio_per_decade:+.3f} | {r.kendall_tau:+.3f} | {r.median_first8:.3f} | {r.median_last8:.3f} | {r.median_last8_minus_first8:+.3f} |")
lines+=['','## Macroregion trend estimates','','| Macroregion | Sen slope per decade | Median ratio | Early 8 | Recent 8 |','|---|---:|---:|---:|---:|']
for _,r in mr.iterrows(): lines.append(f"| {r.macroregion} | {r.sen_slope_per_decade:+.3f} | {r.median_ratio:.3f} | {r.median_early8:.3f} | {r.median_recent8:.3f} |")
lines+=['','## Figures','','![Governorate ratio trend slopes](../web/chirps-imerg-governorate-ratio-trends.png)','','![Macroregion time series](../web/chirps-imerg-macroregion-ratio-timeseries.png)','','## Cautions','','- Trend in product ratio does not imply a trend in physical rainfall or instrument accuracy.','- No gauge validation is available; CHIRPS and IMERG are both estimates.','- Serial and spatial dependence, seasonality and changing algorithm characteristics complicate inference. Treat slopes as descriptive.','- Ratio trends can reflect changes in numerator, denominator, or both.']
(docs/'CHIRPS_IMERG_RATIO_TRENDS.md').write_text('\n'.join(lines),encoding='utf-8')
print(trend.to_string(index=False)); print(mr.to_string(index=False))
