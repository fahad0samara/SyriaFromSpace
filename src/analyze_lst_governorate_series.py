import argparse
from itertools import combinations
from pathlib import Path
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
METRICS=ROOT/'outputs/reports/modis_lst_8day_governorate_metrics_cache.csv'
NDVI=ROOT/'outputs/reports/monthly_governorate_winter_seasons.csv'
OUT=ROOT/'outputs/reports'


def safe_ratio(num,den):
    return float(num/den*100) if den else np.nan

def aggregate_seasons(d):
    out=[]
    for (season,gov),g in d.groupby(['winter_season','adm1_name'],sort=True):
        row={'winter_season':season,'season_start_year':int(season[:4]),'adm1_name':gov,'adm1_pcode':g['adm1_pcode'].iloc[0],
             'date_count':int(g['composite_start'].nunique()),'complete_dates':int(g.loc[g.source_status=='COMPLETE','composite_start'].nunique()),
             'partial_dates':int(g.loc[g.source_status=='PARTIAL_TILE_COVERAGE','composite_start'].nunique()),'missing_dates':int(g.loc[g.source_status=='MISSING_BOTH_TILES','composite_start'].nunique()),
             'inside_pixel_observations':int(g.inside_pixel_count.sum())}
        for p in ('day','night'):
            valid=int(g[f'{p}_lst_valid_count'].sum()); strict=int(g[f'{p}_strict_qa_count'].sum()); review=int(g[f'{p}_detailed_review_count'].sum()); qa01=int(g[f'{p}_qa01_review_recovered_count'].sum())
            row.update({f'{p}_valid_pixel_observations':valid,f'{p}_lst_availability_pct':safe_ratio(valid,g.inside_pixel_count.sum()),
                        f'{p}_strict_qa_observations':strict,f'{p}_strict_qa_pct_of_valid':safe_ratio(strict,valid),
                        f'{p}_detailed_review_observations':review,f'{p}_detailed_review_pct_of_valid':safe_ratio(review,valid),
                        f'{p}_qa01_recovered_observations':qa01,f'{p}_qa01_recovered_pct_of_valid':safe_ratio(qa01,valid),
                        f'{p}_strict_valid_dates':int(g[f'{p}_lst_strict_mean_c'].notna().sum()),
                        f'{p}_review_valid_dates':int(g[f'{p}_lst_review_mean_c'].notna().sum()),
                        f'{p}_lst_strict_mean_c':g[f'{p}_lst_strict_mean_c'].mean(),
                        f'{p}_lst_review_mean_c':g[f'{p}_lst_review_mean_c'].mean(),
                        f'{p}_lst_strict_median_of_dates_c':g[f'{p}_lst_strict_median_c'].median(),
                        f'{p}_lst_review_median_of_dates_c':g[f'{p}_lst_review_median_c'].median()})
            flag=int(g[f'{p}_clear_sky_flagged_count'].sum())
            bits=(g[f'{p}_clear_sky_flagged_count']*g[f'{p}_clear_sky_mean_'+('days' if p=='day' else 'nights')].fillna(0)).sum()
            row[f'{p}_clear_sky_flagged_pixel_observations']=flag
            row[f'{p}_clear_sky_mean_days' if p=='day' else f'{p}_clear_sky_mean_nights']=float(bits/flag) if flag else np.nan
        row['day_night_strict_difference_c']=row['day_lst_strict_mean_c']-row['night_lst_strict_mean_c'] if pd.notna(row['day_lst_strict_mean_c']) and pd.notna(row['night_lst_strict_mean_c']) else np.nan
        row['day_night_review_difference_c']=row['day_lst_review_mean_c']-row['night_lst_review_mean_c'] if pd.notna(row['day_lst_review_mean_c']) and pd.notna(row['night_lst_review_mean_c']) else np.nan
        row['season_data_status']='COMPLETE' if row['complete_dates']==27 and row['missing_dates']==0 and row['partial_dates']==0 else 'INCOMPLETE'
        out.append(row)
    return pd.DataFrame(out)

def trend_table(seasonal):
    variables=['day_lst_strict_mean_c','night_lst_strict_mean_c','day_lst_review_mean_c','night_lst_review_mean_c','day_night_strict_difference_c','day_night_review_difference_c']
    out=[]
    for gov,g in seasonal.groupby('adm1_name'):
        for var in variables:
            q=g[['season_start_year',var]].dropna().sort_values('season_start_year')
            if len(q)<12: continue
            x=q.season_start_year.to_numpy(float); y=q[var].to_numpy(float)
            ols=float(np.polyfit(x,y,1)[0]*10)
            slopes=[(y[j]-y[i])/(x[j]-x[i]) for i,j in combinations(range(len(x)),2) if x[j]!=x[i]]
            theil=float(np.median(slopes)*10) if slopes else np.nan
            out.append({'adm1_name':gov,'metric':var,'n_seasons':len(q),'first_season':int(x.min()),'last_season':int(x.max()),'ols_slope_per_decade':ols,'theil_sen_slope_per_decade':theil})
    return pd.DataFrame(out)

def anomaly_table(seasonal):
    d=seasonal.copy()
    vars=['day_lst_strict_mean_c','night_lst_strict_mean_c','day_lst_review_mean_c','night_lst_review_mean_c','day_night_strict_difference_c','day_night_review_difference_c']
    for var in vars:
        grp=d.groupby('adm1_name')[var]
        mu=grp.transform('mean'); sd=grp.transform('std')
        d[var.replace('_c','_anomaly_c')]=d[var]-mu
        d[var.replace('_c','_z')]=(d[var]-mu)/sd.replace(0,np.nan)
    return d

def correlation_table(merged):
    out=[]
    lst_vars=['day_lst_strict_mean_c','night_lst_strict_mean_c','day_lst_review_mean_c','night_lst_review_mean_c']
    climate_vars=['ndvi_winter_mean','precipitation_monthly_mean_mm']
    for gov,g in merged.groupby('adm1_name'):
        for x in lst_vars:
            for y in climate_vars:
                q=g[[x,y]].dropna(); n=len(q)
                pearson=float(q[x].corr(q[y],method='pearson')) if n>=3 else np.nan
                spearman=float(q[x].corr(q[y],method='spearman')) if n>=3 else np.nan
                out.append({'adm1_name':gov,'lst_metric':x,'climate_metric':y,'n_seasons':n,'pearson_r':pearson,'spearman_rho':spearman,'interpretation':'descriptive_association_only_no_p_values_or_causal_inference'})
    return pd.DataFrame(out)

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--allow-partial',action='store_true'); args=ap.parse_args()
    if not METRICS.exists(): raise SystemExit(f'Missing metrics cache: {METRICS}')
    d=pd.read_csv(METRICS)
    expected_seasons=24; expected_rows=24*27*14
    if not args.allow_partial and (d.winter_season.nunique()!=expected_seasons or len(d)<expected_rows):
        raise SystemExit(f'Full period not ready: seasons={d.winter_season.nunique()} rows={len(d)}; expected 24 seasons and at least {expected_rows} rows. Use --allow-partial only for QA.')
    seasonal=aggregate_seasons(d)
    seasonal_path=OUT/'modis_lst_governorate_winter_summary.csv'; seasonal.to_csv(seasonal_path,index=False)
    trends=trend_table(seasonal); trend_path=OUT/'modis_lst_governorate_trends.csv'; trends.to_csv(trend_path,index=False)
    anomalies=anomaly_table(seasonal); anomaly_path=OUT/'modis_lst_governorate_winter_anomalies.csv'; anomalies.to_csv(anomaly_path,index=False)
    if NDVI.exists():
        ndvi=pd.read_csv(NDVI)
        seasonal['winter_season']=seasonal['winter_season'].astype(str)
        ndvi['winter_season']=ndvi['winter_season'].apply(lambda y: f'{int(y)}-{str(int(y)+1)[-2:]}' if str(y).isdigit() else str(y))
        merged=seasonal.merge(ndvi[['winter_season','adm1_name','valid_months','ndvi_winter_mean','precipitation_monthly_mean_mm']],on=['winter_season','adm1_name'],how='left')
        merged_path=OUT/'modis_lst_climate_vegetation_merged.csv'; merged.to_csv(merged_path,index=False)
        corrs=correlation_table(merged); corr_path=OUT/'modis_lst_ndvi_precip_correlations.csv'; corrs.to_csv(corr_path,index=False)
    else:
        merged_path=None; corr_path=None
    audit={'input_rows':int(len(d)),'seasons':int(d.winter_season.nunique()),'governorates':int(d.adm1_name.nunique()),'seasonal_rows':int(len(seasonal)),'expected_seasonal_rows':336,'missing_source_dates':int(d.loc[d.source_status=='MISSING_BOTH_TILES','composite_start'].nunique()),'incomplete_season_governorate_rows':int((seasonal.season_data_status!='COMPLETE').sum()),'outputs':[str(seasonal_path),str(trend_path),str(anomaly_path),str(merged_path) if merged_path else None,str(corr_path) if corr_path else None]}
    (OUT/'modis_lst_analysis_manifest.json').write_text(__import__('json').dumps(audit,indent=2),encoding='utf-8')
    print('ANALYSIS_SUMMARY',audit)

if __name__=='__main__': main()
