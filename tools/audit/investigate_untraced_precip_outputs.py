from pathlib import Path
import subprocess
files=['chirps_imerg_monthly_group_ratios.png','chirps_imerg_spatial_15months.png','chirps_imerg_merra2_bilinear_at_0p5deg_sample_monthly_metrics.csv','chirps_imerg_merra2_nearest_at_0p5deg_sample_monthly_metrics.csv','chirps_imerg_merra2_nearest_at_CHIRPS_cell_centre_monthly_metrics.csv','chirps_imerg_merra2_three_product_pair_summary.csv','chirps_imerg_monthly_group_summary.csv','chirps_imerg_spatial_overlap_thresholds.csv','chirps_merra2_calendar_month_summary.csv','chirps_merra2_monthly_spatial_diagnostics.csv','chirps_merra2_point_calendar_month_correlations.csv','chirps_merra2_point_temporal_metrics.csv','chirps_merra2_seasonal_year_metrics.csv']
for n in files:
 p='outputs/reports/'+n if n.endswith('.csv') else 'outputs/figures/'+n
 q=subprocess.run(['git','log','--all','--format=%h %ad %s','--date=short','--',p],capture_output=True,text=True)
 print('\n',p,'HISTORY',q.stdout.strip()[:500] or 'NO_TRACKED_HISTORY')
# inspect generic writers likely to have dynamic names
for fn in ['src/plot_chirps_imerg_syriawide.py','src/compare_chirps_imerg_full_syria_15months.py','src/compare_chirps_imerg_spatial_15months.py','src/plot_chirps_nasa_power_merra2.py','src/analyze_chirps_imerg_event_concordance.py']:
 p=Path(fn)
 if p.exists():print('\n###',fn);print(p.read_text(encoding='utf-8-sig'))
