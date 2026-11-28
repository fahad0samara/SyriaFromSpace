from pathlib import Path
import pandas as pd

root=Path.cwd()
r=root/'outputs/reports'
d=root/'docs'
a=pd.read_csv(r/'modis_lst_qa_clearsky_2002_all14_summary.csv')
b=pd.read_csv(r/'modis_lst_qa_clearsky_2017_all14_summary.csv')
da=pd.read_csv(r/'modis_lst_qa_clearsky_2002_all14_daily.csv')
db=pd.read_csv(r/'modis_lst_qa_clearsky_2017_all14_daily.csv')
expected={"Al-Hasakeh","Aleppo","Ar-Raqqa","As-Sweida","Damascus","Dar'a","Deir-ez-Zor","Hama","Homs","Idleb","Lattakia","Quneitra","Rural Damascus","Tartous"}
for label,s,x,season in [('2002-03',a,da,'2002-03'),('2017-18',b,db,'2017-18')]:
    assert len(s)==14 and set(s.adm1_name)==expected and s.adm1_name.is_unique, label
    assert len(x)==378 and set(x.adm1_name)==expected, label
    assert (x.groupby('adm1_name').date.nunique()==27).all(), label
    assert set(x.winter_season)=={season}, label
    for period in ('day','night'):
        for field in ('mandatory','data_quality','emissivity','lst_error'):
            total=sum(s[f'{period}_{field}_{c}'] for c in ('00','01','10','11'))
            assert (total==s[f'{period}_lst_valid']).all(), (label,period,field)
        assert (s[f'{period}_qa_accepted']<=s[f'{period}_lst_valid']).all()
        assert (s[f'{period}_qa_reviewed']<=s[f'{period}_lst_valid']).all()
        assert (s[f'{period}_qa_reviewed']>=s[f'{period}_qa_accepted']).all()
cols=['day_inside','day_lst_valid','day_qa_accepted','day_qa_reviewed','day_qa_reviewed_from_01','day_mandatory_00','day_mandatory_01','day_lst_error_10','day_emissivity_10','day_lst_availability_pct','day_qa_acceptance_pct','day_qa_reviewed_pct','day_qa_reviewed_from_01_pct','day_mean_clear_days_paired_lst','night_inside','night_lst_valid','night_qa_accepted','night_qa_reviewed','night_qa_reviewed_from_01','night_mandatory_00','night_mandatory_01','night_lst_error_10','night_emissivity_10','night_lst_availability_pct','night_qa_acceptance_pct','night_qa_reviewed_pct','night_qa_reviewed_from_01_pct','night_mean_clear_days_paired_lst']
m=a[['adm1_name']+cols].merge(b[['adm1_name']+cols],on='adm1_name',suffixes=('_2002_03','_2017_18'),validate='one_to_one')
assert len(m)==14
m.to_csv(r/'modis_lst_qa_clearsky_two_winter_all14_comparison.csv',index=False,float_format='%.4f')
def f(v): return f'{v:.2f}'
lines=[
'# MODIS LST QA and Clear-Sky Diagnostic — Two Winters, All 14 Governorates','',
'**Status:** Exploratory local diagnostic; not published, not committed, and not added to the public atlas.',
'**Product:** MODIS/Terra MOD11A2.061, 8-day, 1 km. **Seasons:** 2002–03 and 2017–18.',
'**Geography:** All 14 HDX/OCHA COD-AB v02 ADM1 governorates.','',
'## Coverage and integrity',
'- Each winter contains 27 composite dates × 14 governorates = 378 daily governorate records; 756 records total.',
'- Each summary contains exactly the 14 COD-AB governorates.',
'- For every governorate and day/night period, each of the four decoded QA fields sums to the valid-LST observation count.',
'- Strict and review counts do not exceed valid LST counts.',
'- Polygon geometry defines the spatial denominator independently of raster nodata.',
'- LST is valid at raw value >=7500 (scale factor 0.02 K); QC bytes are read unmasked.',
'- Clear-sky byte zero is treated as fill; set bits in nonzero bytes count clear-sky daily inputs with valid LST retrievals.','',
'## Screening definitions',
'1. Strict QA: mandatory QA=00; data quality=00; emissivity error flag <=01 (<=0.02); LST error flag <=01 (<=2 K).',
'2. Detailed-QA review (sensitivity only): mandatory QA in 00 or 01, while retaining data quality=00, emissivity error<=01, and LST error<=01. The QA=01 subset is counted separately.',
'NASA defines mandatory QA 00 as good-quality LST produced and 01 as LST produced with other quality, directing users to examine detailed QA. The review path is not an assertion that 01 is equivalent to 00 and does not replace strict screening.','',
'## Daytime results',
'| Governorate | Strict 2002–03 % | Review 2002–03 % | Strict 2017–18 % | Review 2017–18 % | LST available 2002–03 % | LST available 2017–18 % |',
'|---|---:|---:|---:|---:|---:|---:|']
for _,x in m.sort_values('adm1_name').iterrows():
    lines.append(f"| {x.adm1_name} | {f(x.day_qa_acceptance_pct_2002_03)} | {f(x.day_qa_reviewed_pct_2002_03)} | {f(x.day_qa_acceptance_pct_2017_18)} | {f(x.day_qa_reviewed_pct_2017_18)} | {f(x.day_lst_availability_pct_2002_03)} | {f(x.day_lst_availability_pct_2017_18)} |")
lines += ['','## Nighttime results','',
'| Governorate | Strict 2002–03 % | Review 2002–03 % | Strict 2017–18 % | Review 2017–18 % | LST available 2002–03 % | LST available 2017–18 % |',
'|---|---:|---:|---:|---:|---:|---:|']
for _,x in m.sort_values('adm1_name').iterrows():
    lines.append(f"| {x.adm1_name} | {f(x.night_qa_acceptance_pct_2002_03)} | {f(x.night_qa_reviewed_pct_2002_03)} | {f(x.night_qa_acceptance_pct_2017_18)} | {f(x.night_qa_reviewed_pct_2017_18)} | {f(x.night_lst_availability_pct_2002_03)} | {f(x.night_lst_availability_pct_2017_18)} |")
z=m.loc[m.adm1_name.eq('Damascus')].iloc[0]
lines += ['','## Damascus diagnostic',
f"- Day strict QA: {f(z.day_qa_acceptance_pct_2002_03)}% and {f(z.day_qa_acceptance_pct_2017_18)}%; detailed review: {f(z.day_qa_reviewed_pct_2002_03)}% and {f(z.day_qa_reviewed_pct_2017_18)}%.",
f"- Night strict QA: {f(z.night_qa_acceptance_pct_2002_03)}% and {f(z.night_qa_acceptance_pct_2017_18)}%; detailed review: {f(z.night_qa_reviewed_pct_2002_03)}% and {f(z.night_qa_reviewed_pct_2017_18)}%.",
f"- Mean clear-sky inputs per 8-day composite, day: {f(z.day_mean_clear_days_paired_lst_2002_03)} and {f(z.day_mean_clear_days_paired_lst_2017_18)}; night: {f(z.night_mean_clear_days_paired_lst_2002_03)} and {f(z.night_mean_clear_days_paired_lst_2017_18)}.",
f"- LST error flag 10 counts, day: {int(z.day_lst_error_10_2002_03)} and {int(z.day_lst_error_10_2017_18)}; night: {int(z.night_lst_error_10_2002_03)} and {int(z.night_lst_error_10_2017_18)}.",
'The low strict-QA fraction in Damascus is not explained by low LST availability or a clearly lower clear-sky-input count. It is strongly associated with mandatory QA=01. Detailed-QA review recovers many observations, but does not identify why the product assigns this class. Urban surface properties, emissivity behaviour, view geometry, and algorithmic factors remain untested hypotheses; no cause is assigned.','',
'## Interpretation limits',
'- Two selected winters are not a climatology, trend, anomaly analysis, or validation against station air temperature.',
'- MOD11A2 is an 8-day composite; composite QA is based on the majority of daily QA inputs. Composite-level acceptance does not guarantee every daily input independently passed these thresholds.',
'- LST is land-surface skin temperature, not near-surface air temperature. No heat-stress, drought-causation, or vegetation-response inference is made.',
'- Detailed-QA review is a sensitivity path only. Any future analysis must report strict and review-screened results separately.',
'- No website assets, manuscript text, public report, or Git commit were changed.','',
'## Files',
'- outputs/reports/modis_lst_qa_clearsky_2002_all14_daily.csv',
'- outputs/reports/modis_lst_qa_clearsky_2002_all14_summary.csv',
'- outputs/reports/modis_lst_qa_clearsky_2017_all14_daily.csv',
'- outputs/reports/modis_lst_qa_clearsky_2017_all14_summary.csv',
'- outputs/reports/modis_lst_qa_clearsky_two_winter_all14_comparison.csv','',
'## Official references',
'- NASA MOD11 Collection 6.1 User Guide: https://modis-land.gsfc.nasa.gov/pdf/MOD11_User_Guide_V61.pdf',
'- NASA LAADS MOD11A2 product page: https://ladsweb.modaps.eosdis.nasa.gov/missions-and-measurements/products/MOD11A2/',
'- MOD11A2.061 DOI: https://doi.org/10.5067/MODIS/MOD11A2.061','']
(d/'MODIS_LST_QA_CLEARSKY_TWO_WINTERS.md').write_text('\n'.join(lines),encoding='utf-8')
print('AUDIT_PASS 2 seasons x 14 ADM1 x 27 dates = 756 daily rows')
print('COMPARISON_CSV',r/'modis_lst_qa_clearsky_two_winter_all14_comparison.csv')
print('REPORT_MD',d/'MODIS_LST_QA_CLEARSKY_TWO_WINTERS.md')
print('DAMASCUS_DAY',f(z.day_qa_acceptance_pct_2002_03),f(z.day_qa_reviewed_pct_2002_03),f(z.day_qa_acceptance_pct_2017_18),f(z.day_qa_reviewed_pct_2017_18))
print('DAMASCUS_NIGHT',f(z.night_qa_acceptance_pct_2002_03),f(z.night_qa_reviewed_pct_2002_03),f(z.night_qa_acceptance_pct_2017_18),f(z.night_qa_reviewed_pct_2017_18))
