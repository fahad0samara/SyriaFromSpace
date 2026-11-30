"""Relate governorate-wide rainfall event metrics to class-stratified MODIS NDVI.
Land-cover classes are fixed 2021 WorldCover strata; rainfall metrics are not class-specific.
"""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import pearsonr, spearmanr, rankdata
ROOT=Path(__file__).resolve().parents[1]
REPORT=ROOT/'outputs/reports'; OUT=REPORT/'chirps_v3_rnl_daily_events'
CLASSES={10:'Tree cover',20:'Shrubland',30:'Grassland',40:'Cropland',50:'Built-up',60:'Bare / sparse vegetation'}
METRICS={
 'wet_day_frequency_pct_area_weighted_mean':'Wet-day frequency',
 'event_count_area_weighted_mean':'Event count',
 'longest_dry_spell_days_area_weighted_mean':'Longest dry spell',
 'top_event_share_season_pct_area_weighted_mean':'Top-event share',
 'mean_event_duration_days_area_weighted_mean':'Mean event duration'}

def corr(x,y,method='spearman'):
    x=np.asarray(x,float);y=np.asarray(y,float);m=np.isfinite(x)&np.isfinite(y)
    if m.sum()<3 or np.nanstd(x[m])==0 or np.nanstd(y[m])==0:return np.nan
    return float(spearmanr(x[m],y[m]).statistic if method=='spearman' else pearsonr(x[m],y[m]).statistic)

def main():
    ndvi=pd.read_csv(REPORT/'landcover_seasonal_ndvi_by_governorate.csv')
    events=pd.read_csv(OUT/'governorate_rainfall_event_ndvi_panel.csv')
    events=events[events.configuration.eq('t1_consecutive')].copy()
    cols=['season','adm1_name','adm1_pcode','season_precip_mm_area_weighted_mean',*METRICS]
    d=ndvi[ndvi.class_code.isin(CLASSES)].merge(events[cols+['season_data_status']],on=['season','adm1_name','adm1_pcode'],how='inner',validate='many_to_one')
    d=d[(d.valid_pixel_count>=100)&d.mean_ndvi.notna()].copy()
    d['landcover_class']=d.class_code.map(CLASSES)
    d.to_csv(OUT/'landcover_stratified_event_ndvi_panel.csv',index=False,float_format='%.8f')
    rows=[];boots=[];rng=np.random.default_rng(20261130)
    for code,label in CLASSES.items():
        z=d[d.class_code.eq(code)].copy()
        for metric,mlabel in METRICS.items():
            # Within-governorate demeaned association; controls fixed spatial differences.
            x=z[metric]-z.groupby('adm1_name')[metric].transform('mean')
            y=z.mean_ndvi-z.groupby('adm1_name').mean_ndvi.transform('mean')
            rows.append({'class_code':code,'landcover_class':label,'metric':metric,'metric_label':mlabel,'analysis':'within_governorate','n':len(z),'governorates':z.adm1_name.nunique(),'seasons':z.season.nunique(),'spearman_rho':corr(x,y),'pearson_r':corr(x,y,'pearson')})
            # Remove common seasonal effects as a second sensitivity.
            xs=z[metric]-z.groupby('season')[metric].transform('mean');ys=z.mean_ndvi-z.groupby('season').mean_ndvi.transform('mean')
            rows.append({'class_code':code,'landcover_class':label,'metric':metric,'metric_label':mlabel,'analysis':'within_season','n':len(z),'governorates':z.adm1_name.nunique(),'seasons':z.season.nunique(),'spearman_rho':corr(xs,ys),'pearson_r':corr(xs,ys,'pearson')})
            # Complete MODIS QA only.
            c=z[z.season_data_status.eq('COMPLETE')]
            xc=c[metric]-c.groupby('adm1_name')[metric].transform('mean');yc=c.mean_ndvi-c.groupby('adm1_name').mean_ndvi.transform('mean')
            rows.append({'class_code':code,'landcover_class':label,'metric':metric,'metric_label':mlabel,'analysis':'within_governorate_complete_MODIS','n':len(c),'governorates':c.adm1_name.nunique(),'seasons':c.season.nunique(),'spearman_rho':corr(xc,yc),'pearson_r':corr(xc,yc,'pearson')})
            # Seasonal first differences, then partial rank residualization against same-season total rainfall changes.
            q=z.sort_values(['adm1_name','season']).copy()
            for v in [metric,'mean_ndvi','season_precip_mm_area_weighted_mean']:q[v+'_diff']=q.groupby('adm1_name')[v].diff()
            q=q.dropna(subset=[metric+'_diff','mean_ndvi_diff','season_precip_mm_area_weighted_mean_diff'])
            rx=rankdata(q[metric+'_diff']);ry=rankdata(q['mean_ndvi_diff']);rp=rankdata(q['season_precip_mm_area_weighted_mean_diff'])
            A=np.column_stack([np.ones(len(rp)),rp]);ex=rx-A@np.linalg.lstsq(A,rx,rcond=None)[0];ey=ry-A@np.linalg.lstsq(A,ry,rcond=None)[0]
            rows.append({'class_code':code,'landcover_class':label,'metric':metric,'metric_label':mlabel,'analysis':'first_difference_partial_rank_control_precip_change','n':len(q),'governorates':q.adm1_name.nunique(),'seasons':q.season.nunique(),'spearman_rho':corr(ex,ey,'pearson'),'pearson_r':corr(ex,ey,'pearson')})
            # Cluster bootstrap over governorates, retaining each governorate's time series.
            groups=[]
            for gov,g in z.groupby('adm1_name'):
                gx=(g[metric]-g[metric].mean()).to_numpy();gy=(g.mean_ndvi-g.mean_ndvi.mean()).to_numpy();groups.append((gx,gy))
            if len(groups)>=5:
                vals=[]
                for _ in range(500):
                    take=rng.integers(0,len(groups),size=len(groups));bx=np.concatenate([groups[i][0] for i in take]);by=np.concatenate([groups[i][1] for i in take]);vals.append(corr(bx,by))
                boots.append({'class_code':code,'landcover_class':label,'metric':metric,'metric_label':mlabel,'governorates':len(groups),'bootstrap_reps':500,'seed':20261130,'rho_median':float(np.nanmedian(vals)),'rho_ci_lower':float(np.nanquantile(vals,.025)),'rho_ci_upper':float(np.nanquantile(vals,.975))})
    pd.DataFrame(rows).to_csv(OUT/'landcover_stratified_event_ndvi_associations.csv',index=False,float_format='%.8f')
    pd.DataFrame(boots).to_csv(OUT/'landcover_stratified_event_ndvi_bootstrap.csv',index=False,float_format='%.8f')
    print('PANEL',len(d),'classes',d.landcover_class.nunique(),'governorates',d.adm1_name.nunique(),'seasons',d.season.nunique(),'complete',int(d.season_data_status.eq('COMPLETE').sum()),flush=True)
    print(pd.DataFrame(rows).query("analysis=='within_governorate'").to_string(index=False),flush=True)
if __name__=='__main__':main()
