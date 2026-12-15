from pathlib import Path
import csv,json,hashlib,collections,datetime
ROOT=Path(__file__).resolve().parents[2]
def read_csv(p):
    with open(p,encoding='utf-8-sig',newline='') as f: return list(csv.DictReader(f))
def file_record(p,role):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
    return {'path':p.relative_to(ROOT).as_posix(),'role':role,'size_bytes':p.stat().st_size,'sha256':h.hexdigest()}
raw_dirs=[ROOT/'data/raw/modis_lst_laads',ROOT/'data/raw/modis_lst_laads_test']
raw_counts={p.relative_to(ROOT).as_posix():sum(1 for f in p.rglob('*') if f.is_file() and f.name!='README.md') for p in raw_dirs}
inv=read_csv(ROOT/'outputs/reports/mod11a2_laads_inventory_2001_2025.csv')
metrics=read_csv(ROOT/'outputs/reports/modis_lst_8day_governorate_metrics.csv')
seasonal=read_csv(ROOT/'outputs/reports/modis_lst_governorate_winter_summary.csv')
trends=read_csv(ROOT/'outputs/reports/modis_lst_governorate_trends.csv')
inv_status=collections.Counter(x['status'] for x in inv)
metric_status=collections.Counter(x['source_status'] for x in metrics)
metric_dates=len({x['composite_start'] for x in metrics})
metric_seasons=len({x['winter_season'] for x in metrics})
metric_govs=len({x['adm1_pcode'] for x in metrics})
report_files=[]
for f in (ROOT/'outputs/reports').rglob('*'):
    if f.is_file() and ('modis_lst' in f.name.lower() or 'mod11a2' in f.name.lower()): report_files.append(file_record(f,'analytical_report_or_inventory'))
fig_files=[f for f in (ROOT/'outputs/figures/modis_lst').rglob('*') if f.is_file() and f.name!='README.md']
web_lst=[f for f in (ROOT/'web/assets/lst').rglob('*') if f.is_file()]
web_patterns=[f for f in (ROOT/'web/assets/modis_lst_multivariate_patterns').rglob('*') if f.is_file()]
records=report_files+[file_record(f,'figure_source_candidate') for f in fig_files]+[file_record(f,'web_delivery_figure_no_source_mapping') for f in web_lst]+[file_record(f,'web_delivery_analytical_asset') for f in web_patterns]
# Three documented figures are present only as web delivery assets, with no mapped source candidate.
expected_figs=['lst_trend_sensitivity.png','lst_governorate_spatial_atlas.png','lst_strict_qa_acceptance_maps.png','lst_theil_sen_trends_governorates.png','lst_climate_vegetation_correlation_maps.png']
fig_state={n:{'in_outputs_figures':(ROOT/'outputs/figures/modis_lst'/n).exists(),'in_web_assets':(ROOT/'web/assets/lst'/n).exists()} for n in expected_figs}
ndvi_tiles=[f for f in (ROOT/'data/processed/modis_codab_winter').glob('*.tif')]
checks={
 'raw_laads_folder_has_no_granules':raw_counts.get('data/raw/modis_lst_laads',0)==0,
 'raw_test_folder_has_no_granules':raw_counts.get('data/raw/modis_lst_laads_test',0)==0,
 'inventory_rows_match_expected_tile_granules':len(inv)==1296,
 'inventory_found_count_is_1294':inv_status.get('FOUND',0)==1294,
 'inventory_missing_count_is_two':inv_status.get('MISSING',0)+inv_status.get('NOT_FOUND',0)+inv_status.get('MISSING_BOTH_TILES',0)==2 or sum(1 for x in inv if x['status']!='FOUND')==2,
 'metrics_rows_match_648_dates_x_14_governorates':len(metrics)==9072 and metric_dates==648 and metric_govs==14,
 'metrics_status_counts_reconcile':metric_status.get('COMPLETE',0)==9058 and metric_status.get('MISSING_BOTH_TILES',0)==14,
 'seasonal_rows_match_24_x_14':len(seasonal)==336 and metric_seasons==24,
 'trend_rows_match_14_governorates_x_6_metrics':len(trends)==84,
 'ndvi_tiles_remain_a_separate_derived_product':len(ndvi_tiles)==48,
 'all_five_climate_atlas_and_web_figures_exist_in_web_delivery':all(v['in_web_assets'] for v in fig_state.values()),
}
# Inventory status may use FOUND/MISSING values; report the exact counter without altering it.
manifest=ROOT/'catalog/modis_lst_product_manifest.csv'
with manifest.open('w',newline='',encoding='utf-8-sig') as f:
    fields=['path','role','size_bytes','sha256']; w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(records)
snapshot={'generated_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source_product':'Terra MODIS MOD11A2.061','source_doi':'10.5067/MODIS/MOD11A2.061','source_archive':'NASA LAADS DAAC Collection 6.1','raw_granule_counts':raw_counts,'archive_inventory':{'rows':len(inv),'status_counts':dict(inv_status),'found_granules':sum(1 for x in inv if x['status']=='FOUND'),'missing_records':sum(1 for x in inv if x['status']!='FOUND'),'unique_dates':len({x['composite_start'] for x in inv}),'unique_winter_seasons':len({x['winter_season'] for x in inv}),'missing_dates':sorted({x['composite_start'] for x in inv if x['status']!='FOUND'})},'processed_metrics':{'rows':len(metrics),'status_counts':dict(metric_status),'dates':metric_dates,'seasons':metric_seasons,'governorates':metric_govs,'seasonal_rows':len(seasonal),'trend_rows':len(trends)},'deliverables':{'report_files':len(report_files),'report_bytes':sum(x['size_bytes'] for x in report_files),'figures_in_outputs_figures':len(fig_files),'figures_in_web_assets_lst':len(web_lst),'multivariate_web_assets':len(web_patterns),'manifested_files':len(records),'figure_state':fig_state},'separate_modis_ndvi':{'path':'data/processed/modis_codab_winter','tif_files':len(ndvi_tiles),'bytes':sum(x.stat().st_size for x in ndvi_tiles),'product':'MOD13Q1 NDVI; not MOD11A2 LST'},'checks':checks,'all_checks_pass':all(checks.values()),'climate_atlas_pdf_exists':(ROOT/'outputs/atlas/Syria_Climate_Atlas_2001-2025.pdf').exists(),'limitations':['Raw MOD11A2 HDF granules are not archived locally; processor streams and deletes temporary downloads.','Archive inventory documents two missing tile records on 2022-10-16; no replacement date was inserted.','Five LST figures exist under web/assets/lst but not under outputs/figures/modis_lst; catalog marks them as present without source mapping.','The climate atlas builder expects four of these figures under outputs/figures/modis_lst, so its current figure inputs are not present at the expected source path.','The 48 MOD13Q1 NDVI GeoTIFFs in data/processed/modis_codab_winter are a separate product and must not be mixed with MOD11A2 LST.']}
(ROOT/'catalog/modis_lst_migration_snapshot.json').write_text(json.dumps(snapshot,indent=2),encoding='utf-8')
md=['# MODIS LST (MOD11A2.061) - migration readiness audit','',f"Audit date (UTC): {snapshot['generated_utc']}",'','## Decision','', 'Do not move or merge MODIS LST files at this stage. The two designated raw folders contain no HDF granules. The reproducible local state is the LAADS archive inventory, processing code, derived tables, manifests and web-delivery assets. Re-acquisition of the raw granules is a separate storage decision; the original processing workflow streamed and deleted temporary HDF files.','', '## Source and archive inventory','', '- Source: NASA LAADS DAAC, Terra MOD11A2 Collection 6.1; nominal 8-day, approximately 1 km land-surface temperature.','- DOI: `10.5067/MODIS/MOD11A2.061`',f"- Local raw HDF granules: `{raw_counts}`",f"- Archive inventory: {len(inv):,} tile records; {snapshot['archive_inventory']['found_granules']:,} found; {snapshot['archive_inventory']['missing_records']} missing records.", '- The sole missing composite is 2022-10-16 (both h20v05 and h21v05); no substitute date was used.','', '## Derived outputs','',f"- Date-level governorate table: {len(metrics):,} rows = 648 composite dates x 14 governorates.",f"- Source statuses: {dict(metric_status)}.",f"- Seasonal summary: {len(seasonal)} rows = 24 seasons x 14 governorates.",f"- Trend table: {len(trends)} rows.",f"- Matching analytical report/inventory files under `outputs/reports/`: {len(report_files)} ({snapshot['deliverables']['report_bytes']:,} bytes).",f"- Multivariate web delivery assets: {len(web_patterns)} files.",'', '## Figure lineage issue','']
for n,v in fig_state.items(): md.append(f"- `{n}`: outputs/figures copy = {v['in_outputs_figures']}; web/assets copy = {v['in_web_assets']}.")
md += ['', 'All five figures are present in `web/assets/lst/` and are referenced by the LST page, but the canonical product catalog has no source mapping for them. The expected `outputs/figures/modis_lst/` folder currently contains only its README. `src/build_syria_climate_atlas.py` expects four of these images at the missing outputs path. Git history shows the five images were added as binary web assets, without a corresponding figure-builder script in those changes. The existing climate-atlas PDF is retained, but its source figure inputs are not currently reproducible from the expected paths. Keep the delivery images in place; identify or restore their builder scripts before treating them as fully reproducible source products.','', '## Keep MODIS NDVI separate','',f"`data/processed/modis_codab_winter/` contains {len(ndvi_tiles)} GeoTIFF tiles ({sum(x.stat().st_size for x in ndvi_tiles):,} bytes) of MOD13Q1 NDVI. These are vegetation products, not MOD11A2 LST granules. Do not merge or rename them as part of the LST family migration.",'', '## Integrity checks','']
for k,v in checks.items(): md.append(f"- [{'x' if v else ' '}] `{k}`")
md += ['', '## Reproducibility references','', '- Archive inventory: `outputs/reports/mod11a2_laads_inventory_2001_2025.csv` and `.json`.','- Acquisition inventory script: `src/inventory_laads_mod11a2.py`.','- Streaming processor: `src/process_lst_8day_governorate_series.py`.','- Seasonal analysis: `src/analyze_lst_governorate_series.py`.','- Processing/QA method: `docs/MODIS_LST_8DAY_PROCESSING_METHOD.md`.','- Full-period QA/results: `docs/MODIS_LST_FULL_PERIOD_AUDIT.md`.','- File hashes and roles: `catalog/modis_lst_product_manifest.csv`; summary: `catalog/modis_lst_migration_snapshot.json`.','', '## Scope','', 'This audit is read-only with respect to source data and analytical outputs. It writes only the catalog manifest, snapshot and this report. It does not move, delete, rename, re-download or transform any dataset.']
(ROOT/'docs/MODIS_LST_MIGRATION_READINESS.md').write_text('\n'.join(md)+'\n',encoding='utf-8')
print(json.dumps(snapshot,ensure_ascii=True))
