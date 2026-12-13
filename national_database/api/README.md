# Syria National Environmental Data API and Map UI v1.3

Local read-only national environmental data service and first interactive map interface.

## Local services
- API: http://127.0.0.1:8008
- Map UI: http://127.0.0.1:8009
- Database: syria_national_dev (PostgreSQL 17.9 / PostGIS 3.7.0)
- Both services bind to loopback only.

## API endpoints
- GET /api/health — database health and observation count.
- GET /api/catalog — registered datasets and versions.
- GET /api/indicators — indicator catalogue; optional ?theme=climate.
- GET /api/periods — registered monthly and annual intervals.
- GET /api/summary — record counts, valid/missing values, and temporal span.
- GET /api/grid.geojson?indicator=CHIRPS_PRECIP_TOTAL&month=2020-01 — monthly grid GeoJSON.`n- GET /api/grid.geojson?indicator=WORLDCOVER_CROPLAND_FRACTION&year=2021 — annual snapshot grid GeoJSON.
- GET /api/series?indicator=CHIRPS_PRECIP_TOTAL&start=2001-01&end=2024-12 — monthly national area-weighted series.

- GET /api/grid.geojson?indicator=WORLDCOVER_CROPLAND_FRACTION&year=2021 — annual snapshot grid GeoJSON.`r`n`r`n## Time-series methodology
The series endpoint aggregates monthly observations over the candidate 0.25-degree grid using spatial-unit area (km²) as weights. It returns the weighted mean, valid cell count, missing cell count, record count, and unit. Only non-null numeric observations with positive area contribute to the weighted mean and denominator. Missing values are not treated as zero. The result is a descriptive grid-weighted national summary, not an independent field-validated estimate.

## Map interface
Arabic-first RTL layout; database-driven indicator selector; monthly and annual grid maps; cell popups; national monthly line chart; area-weighted means; optional two-indicator comparison restricted to the same unit; missing/valid counts. Annual indicators are mapped as snapshots and are not given fabricated monthly series. The same unit does not imply identical product methodology or coverage. Raster COG/NetCDF tiles are not served yet.

## Start both services
Run `start_local.ps1` in PowerShell. It starts either service only if its port is not already listening and verifies the API health response.

## Verified checks (2026-12-11)
- API health: PostgreSQL 17.9, PostGIS 3.7.0, 480,702 observations.
- Catalog, indicators (25), summary, periods, and grid GeoJSON endpoints passed.
- Grid GeoJSON: 108 cells for CHIRPS January 2020.
- Monthly series: 288 months for CHIRPS, January 2001 through December 2024.
- Series endpoint input validation tested; invalid date string rejected.
- UI static server: HTTP 200.
- Inline UI JavaScript: Node.js syntax check passed.`r`n- API role `syria_api_readonly` is SELECT-only; attempted INSERT was denied.`r`n- Annual WorldCover 2021 grid query and same-unit comparison query tested.

## Limits and safety
- Read-only API; no write routes. Uses `syria_api_readonly` (SELECT-only on platform schema), not the database superuser.
- Both services bind to 127.0.0.1 only; do not expose publicly.
- Grid is a versioned candidate analytical grid, not official administrative boundaries.
- Candidate administrative layers are not shown.
- Successful queries are not scientific validation; product QA, missingness, provenance, and coverage limits remain relevant.
- External internet is required for MapLibre, Chart.js, basemap tiles, and styling.


## Administrative boundary reference data
OCHA Syria COD-AB V02 was downloaded from the current HDX resource (2026-12-08 modification), SHA-256 recorded, and imported into PostGIS schemas dmin_staging (unaltered raw layers) and dmin_ref (derived valid geometries plus provenance). Counts: ADM0=1, ADM1=14, ADM2=62, ADM3=272. Source self-intersection in Dar'a was retained in raw tables and repaired only in geom_valid using ST_MakeValid. See dmin_boundaries_staging\ocha_codab_v02\OCHA_CODAB_V02_IMPORT_QA_v1.md. These boundaries are not yet exposed through the API or map and are not yet used for administrative aggregation.

- Administrative reconciliation: the new OCHA shapefile geometries match existing candidate spatial units (14 ADM1, 62 ADM2, 272 ADM3) after documented validity repair; existing candidate status remains 
eview_required.
- Topology checks found no positive-area same-level overlaps and zero reported parent/child symmetric-difference area.
- Grid/admin area-weight bridge: dmin_ref.grid_admin_area_weights (2,406 intersections). Six ADM3 units have no intersection with the current 294-cell candidate grid; administrative statistics must expose this coverage gap.

## Administrative selection and statistics (v1.4)
The API and map now support administrative selection using the OCHA COD-AB candidate spatial unit sets, whose codes and geometries were reconciled against the downloaded COD-AB V02 source. Existing unit-set validation status remains `review_required`.

- `GET /api/admin/units?level=ADM1|ADM2|ADM3` — administrative units by level.
- `GET /api/admin.geojson?level=ADM1|ADM2|ADM3&code=SYR...` — selected administrative boundary GeoJSON.
- `GET /api/admin/summary?level=ADM1|ADM2|ADM3&code=SYR...&indicator=...&month=YYYY-MM` — area-weighted indicator summary; annual indicators accept `year=YYYY` instead.

The summary uses geodesic intersection area between the selected administrative polygon and the candidate 0.25-degree grid. It reports the weighted mean, valid/missing intersecting cells, valid intersection area, and percentage of the administrative polygon covered by valid observations. No centroid assignment, missing-to-zero conversion, or renormalization is used. A zero coverage result means no valid intersecting grid observations, not a measured zero. The six ADM3 units with no current grid intersection remain explicitly uncovered. These statistics are provisional because the candidate grid is incomplete at local administrative scale.

The map interface includes level and unit selectors, a selected-boundary outline, and period-aware administrative summary. The administrative boundary endpoint is served from `admin_ref` derived valid geometry; raw source shapes remain preserved separately in `admin_staging`.

## v1.5 — Administrative time series
`GET /api/admin/series?level=ADM1|ADM2|ADM3&code=SYR...&indicator=...&start=YYYY-MM&end=YYYY-MM` returns a monthly area-weighted series for the selected administrative polygon. Each month includes valid/missing grid-cell counts, valid intersection area, coverage percentage, and unit. The UI chart now follows the selected administrative unit; optional second series is restricted to the same unit code (measurement unit) and month labels. Missing months remain gaps, not zeros. The chart tooltip exposes coverage and valid-cell support.

The UI visible labels and map annotations were repaired to readable Arabic/English. The page remains a local development MVP; map tiles and JS libraries require internet access.

## UI remediation v1.5 (2026-12-11)
- Replaced corrupted/garbled interface text with a clean UTF-8 Arabic RTL interface.
- Moved the administrative controls to the right on desktop; responsive map-first layout on narrow screens.
- Removed CARTO dark tiles that displayed an API-key-required watermark; switched to public OpenStreetMap raster tiles.
- Bundled MapLibre GL JS/CSS and Chart.js locally under `assets/` so the application libraries no longer depend on third-party CDN availability. Basemap tiles still require internet access.
- Fixed map data initialization so the map layers are populated after style load; added visible map-load errors and explicit empty-coverage messaging.
- Fixed chart initialization syntax and verified chart rendering, map grid layer, and administrative outline in Chrome.
- Verified API routes for health, indicators, administrative units/boundary/summary, grid GeoJSON, and administrative time series.
- Browser smoke checks: 25 indicators, 14 ADM1 units, 108 January 2020 CHIRPS grid cells, Daraa summary 89.951 mm/month at 91.29% spatial coverage; Daraa monthly series 288/288 valid months for CHIRPS and TerraClimate ET0.
- Remaining data limitation: selected administrative polygons are outlined while the 0.25-degree grid cells remain full-cell geometries; they are not clipped to the administrative boundary. OSM labels may not all be Arabic.
## National dashboard redesign v1.6 (2026-12-11)
- Replaced the prototype-style panel with an institutional Arabic-first national geospatial dashboard and structured analysis workflow.
- Established a full-Syria national extent on initial load; selecting an administrative unit no longer changes map extent. Dedicated controls zoom to the selected unit or restore the national extent.
- Added all 14 ADM1 boundaries as a national administrative reference layer, with the selected administrative unit highlighted separately.
- Grid GeoJSON geometry is now intersected with the national ADM1 union for display, so the 0.25-degree analysis cells are clipped to Syria's administrative land footprint; observation values and weights remain unchanged.
- Made the map the dominant workspace, clarified the thematic legend, spatial coverage, unit and source caveats, and added a national status header with live observation count.
- Desktop and mobile layout smoke-tested; map canvas fills its panel; API health, grid retrieval, Daraa summary, chart, and administrative overlays verified.
- The 108-cell analytical grid is sparse by design and must not be interpreted as wall-to-wall high-resolution coverage. Administrative source geometry remains a candidate/reference layer pending authoritative validation.
## Data catalogue interface v1.7 (2026-12-11)
- Extended `/api/catalog` to return dataset descriptions, citations, landing pages, license codes, version labels, release/access dates, documentation links, processing notes and preferred-version flags directly from the database.
- Added a searchable Arabic-first source catalogue to the national dashboard. It presents seven registered datasets with their actual provenance notes and exposes missing citation/license/release metadata as not registered rather than inventing it.
- Search and disclosure cards tested in Chrome; `WaPOR` filters to the FAO WaPOR v3 L2 dataset. Existing national map and grid remain loaded; no scientific observations or database records were changed.
## Indicator catalogue and coverage metadata v1.8 (2026-12-11)
- `/api/indicators` now returns definition version, value type, temporal/spatial statistic, formula, valid bounds, baseline, QA method, uncertainty notes, linked dataset and source version/processing notes.
- `/api/summary?indicator=CODE` now includes valid/missing values, record count, distinct spatial units, actual first/last dates and valid percentage.
- Added a live indicator definition card to the dashboard. It reports source definition, unit, temporal aggregation, spatial aggregation, formula/QA and actual database support for the selected indicator.
- No observations or scientific source values were modified. Annual WorldCover remains clearly identified as a 2021 snapshot; CCI product-native values and standardized anomalies remain distinct indicator types.
## Selected-layer exports v1.9 (2026-12-11)
- Added CSV and GeoJSON export controls for the currently selected indicator and month/year.
- CSV carries cell identifier, indicator code, period, value, unit, QA status and valid-area fraction; UTF-8 BOM included for spreadsheet Arabic compatibility.
- GeoJSON carries the selected grid features plus metadata describing the indicator, units, period and clipped display geometry. The export explicitly notes that display geometries are clipped to the candidate national administrative union; observation values are unchanged and boundaries remain subject to authoritative validation.
- Exports are generated client-side from the currently loaded API features; buttons remain disabled when the selected period has no records.
### Temporal administrative series validation v1.10 (2026-12-11)
- Confirmed /api/admin/series returns 288 monthly periods for Daraa ADM1 CHIRPS (2001-01 through 2024-12).
- Each period reports area-weighted mean, valid/missing cell counts, valid intersected area, and spatial coverage; missing observations remain null.
- Existing UI already connects the endpoint to the selected administrative unit and plots monthly values; comparison indicator is blocked when measurement units differ.
- Annual-only indicators are explicitly excluded from the monthly time-series chart.



### Administrative annual time series v1.10 (2026-12-11)
- Added `GET /api/admin/annual-series` for annual administrative observations using versioned annual time intervals and area-weighted grid/admin intersection areas.
- Added annual series rendering to the existing administrative time-series chart; monthly and annual indicators are not mixed in a comparison.
- Missing annual values remain null; valid/missing cell counts and valid-area coverage accompany each year.
- Verified Daraa WorldCover cropland fraction for 2021: 0.6854, 11 valid cells, 3 missing, 91.29% spatial coverage. Damascus correctly returned null with zero valid cells.
- Monthly regression check: Daraa CHIRPS January 2020 remains 89.951 mm/month. Python and JavaScript syntax checks passed; API health returned 480,702 observations.


### Administrative time-series export v1.11 (2026-12-11)
- Added CSV export for the currently selected administrative unit and indicator, for both monthly and annual series.
- Export includes period, admin code/level/name, indicator, area-weighted value, unit, valid/missing cell counts, spatial coverage, valid intersection area and admin area.
- Missing values are blank (never zero); CSV includes an explicit note about area weighting and candidate reference boundaries/grid.


### Administrative time-series export v1.11 (2026-12-11)
- Added CSV export for the currently selected administrative unit and indicator, for both monthly and annual series.
- Export includes period, admin code/level/name, indicator, area-weighted value, unit, valid/missing cell counts, spatial coverage, valid intersection area and admin area.
- Missing values are blank (never zero); CSV includes an explicit note about area weighting and candidate reference boundaries/grid.


### Administrative indicator report v1.12 (2026-12-11)
- Added a one-click printable HTML report for the selected administrative unit and indicator.
- Includes map and chart snapshots where browser canvas capture is available, indicator metadata/source and uncertainty notes, selected-unit summary, time-series rows and administrative comparison.
- States area-weighted intersection aggregation, missing values not treated as zero, candidate 0.25-degree grid/reference boundaries, and non-official status. The HTML report provides a print / Save as PDF control.

### Browser export verification v1.13 (2026-12-11)
- Tested the actual dashboard report button in Chrome through the normal UI flow: selected Daraa (ADM1), selected annual WorldCover cropland fraction, applied the selection, and generated the report.
- Browser download completed successfully: `Syria_SYR.012_WORLDCOVER_CROPLAND_FRACTION_2021_report.html` (16,626 bytes).
- Verified report content: Arabic RTL markup, indicator code, annual value 0.6854, spatial coverage 91.29%, annual label 2021, embedded chart image, print/Save PDF action, methodology limitations, and no Unicode replacement characters.
- The report contained the current one-row annual series and administrative comparison table; no stale monthly rows were carried into the annual report.
- Sample export retained under `national_database_v0_1/reports/sample_daraa_worldcover_cropland_2021_report.html`.
- The browser HTML download is verified. Visual inspection of the printed PDF remains a separate QA item; map snapshot availability depends on browser canvas capture and is reported as unavailable when capture fails.


### PDF print QA and Arabic text remediation v1.14 (2026-12-11)
- Generated a real PDF from the exported annual Daraa WorldCover report using Chrome's print engine.
- Corrected report separators to HTML entities and removed the corrupted UI-only `seriesMeta` text from report output; the report now constructs its period-count label directly from the selected series with Arabic numeric entities.
- Repeated the actual browser export and PDF generation after the patch. HTML and PDF regenerated; PDF text extraction confirms Arabic text, indicator code, 0.6854 value, 91.29% coverage, annual period, and no question-mark separator or triple-question corruption.
- Final sample HTML/PDF are retained in `national_database_v0_1/reports/`.
- PDF was generated and text-extracted successfully; visual review of every rendered page remains advisable before formal publication or official circulation.


### Dataset governance endpoint v1.15 (2026-12-11)
- Added read-only `GET /api/governance`, exposing dataset/version provenance completeness, citation/license/landing-page/documentation status, release/access-date status, source-asset count and SHA-256 availability, linked processing-run outcomes, and recorded spatial-temporal coverage summary.
- Metadata absence is explicitly returned as `missing` or a typed status; no license, date, citation, or provenance field is inferred or fabricated.
- Endpoint tested against the live local API and PostgreSQL/PostGIS database.


### Source asset inventory v1.16 (2026-12-11)
- Inventoried 35 locally present files against exact dataset versions: 27 `original`, 5 `intermediate`, and 3 `metadata` assets.
- Original files recorded: 24 TerraClimate annual PET NetCDF files (2001-2024), two locally retained MOD16A2GF C6.1 HDF tiles, and one archived OCHA COD-AB Syria package.
- Intermediate/metadata records include the CHIRPS 108-cell monthly extraction, ESA CCI monthly panel and extraction manifest, MOD16 monthly cell extraction, WaPOR monthly component aggregation, and WorldCover derived area-fraction table/metadata.
- Every inventoried file received a local SHA-256 integrity hash, file size, media type, format, exact local file URI, dataset-version link, and role-specific caveat. The JSON inventory and reproducible SQL are stored in `national_database_v0_1/reports/`.
- The governance API now reports per-version asset counts and hash coverage. Live API check: seven dataset versions, 35 assets, 35 local SHA-256 hashes; health remains OK with 480,702 observations.
- No asset was linked to the two migration runs because those runs migrated database records rather than producing the source/intermediate files. Upstream provider checksums, license terms, and missing original rasters remain explicitly unresolved.


## Governance UI v1.17 — 2026-12-11
- Added an Arabic-first dataset governance panel backed by `GET /api/governance`.
- Displays registered source assets, SHA-256 counts, license/landing-page/documentation/release/access metadata status, and coverage completeness by dataset version.
- Explicitly labels processing-run counts as runs linked to those assets; a zero linked count is not presented as zero platform-wide runs.
- Missing provenance fields remain visibly unverified; no license, dates, or source URLs are fabricated.
- Backed up the prior UI as `index.html.pre_governance_v1_17`.


## Processing lineage v1.18 — 2026-12-11
- Added `platform.processing_run_io` to represent explicit processing-run inputs and outputs, without misusing `source_asset.run_id` (which describes an asset produced by a run).
- Registered the SQLite staging/prototype database as an input to both verified migration runs, with SHA-256 `2e7f837db737f53b6ce007a8c2382a64e0703e44354f398241ea7e7988b7402b`, size 52,617,216 bytes, and source row counts.
- Registered PostgreSQL observation outputs for 479,838 fact-migration observations and 864 WorldCover observations.
- Added read-only `GET /api/lineage` and an Arabic UI panel displaying run inputs and outputs. The SQLite file is explicitly described as an intermediate staging source, not original upstream rasters.
- No original source files, science observations, or existing processing-run records were changed.
\n\n## Processing lineage v1.18 — 2026-12-11\n- Added platform.processing_run_io for verified run inputs and outputs.\n- Registered the SQLite staging/prototype database as input to both migration runs with SHA-256, size and row counts; clearly not the upstream raster archive.\n- Registered PostgreSQL observation outputs (479,838 fact observations and 864 WorldCover observations).\n- Added read-only GET /api/lineage and Arabic UI lineage panel.\n- No science observations or original source files were changed.\n
## Source provenance readiness v1.19 — 2026-12-11
- Added read-only `GET /api/provenance`, grouping inventoried assets by dataset/version and distinguishing original, intermediate, and metadata files.
- Added an Arabic UI panel with per-dataset file names, local SHA-256 status, and inventory caveats.
- Local SHA-256 is an integrity checksum of the inventoried file, not a provider-issued checksum.
- Does not infer extraction-run lineage where a reproducible run manifest is absent.

## v1.20 — مستقبل تسجيل عمليات المعالجة (2026-12-11)

- تم التحقق من وجود `platform.processing_run_io` ومفاتيحه: دور المدخل/المخرج، ربط العملية، SHA-256 اختياري، حجم الملف، عدد السجلات، وبيانات وصفية JSONB.
- تم اختبار `GET /api/lineage`: يعيد أربع روابط فعلية للعمليتين التاريخيتين المسجلتين (مدخل ومخرج لكل عملية). لا تُعامل قاعدة SQLite المرحلية على أنها الأصول الفضائية الخام.
- أضيف `reports/register_processing_run.py` كأداة مستقبلية لتسجيل وتشغيل خطوط المعالجة. تقرأ مواصفة JSON، تنشئ سجل تشغيل بحالة running، تحسب SHA-256 والحجم للمدخلات والمخرجات، تسجل سجلات input/output، تحفظ stdout/stderr في ملف سجل، ثم تحدّث الحالة إلى succeeded أو failed.
- الأداة لا تنشئ سجلات تاريخية مصطنعة، ولا تستنتج عدد السجلات تلقائياً؛ عدد السجلات يُمرر اختيارياً في المواصفة بعد التحقق منه. لا تدعم حالياً مجلدات كمدخلات/مخرجات؛ الملفات فقط.
- الأداة غير منفذة على خط إنتاج فعلي حتى الآن. اختبارات هذه المرحلة تقتصر على فحص المخطط والـ API وكتابة/فحص صياغة الأداة.
- التشغيل مخصص لبيئة التطوير المحلية فقط: PostgreSQL على 127.0.0.1:55440، وبصلاحية كتابة محلية. لا تعرض المنفذ أو API على الشبكة، ولا تستخدم كلمة مرور مضمنة في الملفات.
- صيغة المواصفة: مفاتيح إلزامية `run_code`, `pipeline_name`, `command` (مصفوفة وسائط وليست shell string)، ومفاتيح اختيارية `pipeline_version`, `working_directory`, `inputs`, `outputs`, `parameters`, `operator_label`, `code_repository`, `code_commit`.

## v1.21 — تقرير فجوات المصدرية الوطنية (2026-12-11)

- أُنشئ التقرير `reports/NATIONAL_SOURCE_PROVENANCE_GAP_REPORT_v1.md` بناءً على مخزون الأصول الفعلي `source_asset_inventory_v1.json` (35 ملفاً: 27 أصلياً حسب تصنيف المخزون، 5 وسيطة، 3 بيانات وصفية).
- فُصلت الأصول المحلية عن ملفات الاستخراج الوسيطة؛ لا تُعامل CSVs الخاصة بـ CHIRPS وESA CCI وWaPOR وWorldCover على أنها المنتجات الشبكية الأصلية.
- وُثقت فجوات WaPOR الأصلية وراستر WorldCover، ومحدودية ملفي MOD16 HDF (بلاطان لمركب A2018001)، ونقص أصول CHIRPS وESA CCI الأصلية في المخزون.
- أُبرزت ضرورة التحقق من دلالة TerraClimate PET مقابل تسمية مجموعة ET0، ومراجعة حزمة OCHA قبل وصف الحدود بالمعتمدة.
- أضيف تصنيف جاهزية مصدرية R0–R4 وأولويات استكمال، مع منع اعتبار SHA-256 المحلي بصمة ناشر أو دليلاً على اكتمال المنتج.
- التقرير مبني على الملفات المسجلة حالياً؛ لا يثبت عدم وجود ملفات أخرى خارج نطاق المخزون المفحوص.

- أضيف الملحق 9 إلى التقرير بعد مراجعة صفحات المزود الرسمية لـ CHIRPS v3 وESA CCI v09.2 وFAO WaPOR v3 وESA WorldCover 2021 وMOD16A2GF C061 وTerraClimate وOCHA COD-AB.
- ثبتت مراجع الوصول والوثائق وDOI/الترخيص حيث نشرها المزود؛ لم تُسجل أي قيمة ترخيص أو DOI داخل قاعدة البيانات تلقائياً، ولم تُنزّل أصول جديدة في هذه المرحلة.
- توثقت قيود إعادة توزيع أصول ESA CCI صراحةً، وضرورة الفصل بين الأصل المحمي والمخرجات المشتقة.
- حُسمت ملاحظة TerraClimate مبدئياً: مرجع المختبر يعرّف متغيره المشتق كـ reference evapotranspiration بطريقة ASCE Penman–Monteith مع تصحيح CO2؛ يلزم فحص متغيرات NetCDF الفعلية لتثبيت اسم المتغير ووحداته.

## v1.22 — إثراء بيانات المصدر في الكتالوج (2026-12-11)

- فُحص المخطط الفعلي لجدولي `dataset` و`dataset_version` وعلاقة الأصول عبر `source_asset.version_id`.
- أُضيفت روابط صفحات المنتجات الرسمية وروابط الوثائق إلى سجلات الإصدارات السبعة.
- سُجل ترخيص CC BY 4.0 للمنتجين اللذين تؤكدهما صفحات المزود: CHIRPS v3 وESA WorldCover 2021.
- سُجلت علامة داخلية `ESA_CCI_TERMS_APPLY` للتنبيه إلى شروط ESA CCI، وليست معرف ترخيص قياسياً.
- صُحح استشهاد CHIRPS v3 في الكتالوج ليشمل مستودع 2025 ومقال الإصدار العلمي لعام 2026، DOI: 10.1038/s41597-026-07096-4.
- لم تُملأ تواريخ الإصدار/الوصول أو تراخيص بقية المنتجات من دون إثبات.
- تحقق API: governance=7 rows، provenance=7 rows؛ لم تتغير الأصول أو أعداد الرصد.

## v1.23 — أول استعادة أصل WaPOR v3 (2026-12-11)

- استُخدمت واجهة FAO WaPOR v3 API لفهرسة 4 مجموعات Level 2 dekadal: AETI وE وI وT. لكل مجموعة 252 مشهداً للفترة 2018–2024 (1,008 مشاهد في الفهرس).
- نُفذت تجربة فعلية لقص مشهد AETI واحد (2018-01-D1) من COG عالمي عبر HTTP range requests، دون تنزيل الراستر العالمي كاملاً.
- القص الناتج 7,168 × 5,632 خلية، حجمه 4,371,695 bytes، وSHA-256: d4f319247eb72dd61fce21647d2697e4a2db576cab263654a03e99a9ff4db1f2.
- حُفظ ملف GeoTIFF وmanifest JSON في `reports/wapor_v3_source_pilot/`.
- سُجلت عملية `run_id=5` وثلاثة عناصر processing I/O، وأصل وسيط واحد مرتبط بإصدار WaPOR v3 L2.
- تحقق API: provenance 7 مجموعات؛ lineage 7 عناصر I/O.
- لم تُنزّل المشاهد الـ1,007 الأخرى، ولم تُنشأ أي ادعاءات اكتمال للأرشيف. يلزم اختيار قصّ حدود الدولة أو شبكة الخلايا قبل توسيع التنفيذ.

## v1.24 — قصّ WaPOR وفق الحدود الوطنية وتقدير الأرشيف (2026-12-11)

- تم تحديث سكربت WaPOR ليقرأ Admin0 GeoJSON السوري ويطبق قناع MultiPolygon دقيقاً بدلاً من حفظ المستطيل المحيط.
- نُفذ قص AETI 2018-01-D1: 6,925 × 5,130 خلية؛ 19,413,328 خلية صالحة؛ الحجم 2,889,769 bytes؛ SHA-256: d1bf80567ec6d3640fe270fdcd39d9e4791f4e5b6317f952356567ca7b51ec3d.
- مصدر الحدود المسجل OCHA COD-AB Syria Admin0، SHA-256: 6ca86a38e2cd2574cdb3c3ebcae4b73f0bac18670e93d6cab2fd6cc57a6ef924.
- سُجل run_id=6 وأربعة عناصر lineage وأصل وسيط واحد.
- فهرس FAO يعرض 252 مشهداً AETI للفترة 2018–2024، بمجموع أحجام عالمية 521.28 GB. تقدير قصّ سوريا استناداً إلى عينة واحدة يقارب 769 MB، وهو تخطيطي لا يُعامل كحجم نهائي.
- لم يبدأ تنزيل الأرشيف الجماعي؛ المطلوب أولاً اختبار عينات متعددة التواريخ والتحقق من حدود Admin0.


## WaPOR national raster pilot v1.25 (2026-12-11)
- Four AETI dekadal scenes across 2018, 2019, 2021 and 2023 were clipped to the exact OCHA Syria Admin0 polygon.
- All four share EPSG:4326, Int16, NoData -9999, scale 0.1, offset 0, unit mm/day, identical 6,925 × 5,130 output grid and 19,413,328 valid pixels.
- Mean clipped output size 4.65 MB; median 4.73 MB; mean clip/global ratio 0.2301%.
- Updated planning estimate for all 252 AETI scenes: 1.17 GB decimal central estimate, with a sample-ratio scenario of 0.75–1.55 GB. This remains an extrapolation from four samples, not a measured complete archive.
- Detailed QA: `reports/WAPOR_AETI_SYRIA_MULTIDATE_CLIP_QA_v1.md`; metrics: `reports/wapor_aeti_multidate_clip_metrics_v1.csv`.
- Three additional sample rasters/manifests are stored under `reports/wapor_v3_source_pilot/`. They are not yet registered as source assets or processing runs in PostgreSQL; do not count them as catalog assets until lineage registration is completed.
- Next: controlled AETI-only batch acquisition with per-scene checksums and resumable processing; E/I/T remain out of scope until AETI batch QA is established.


## v1.26 — تسجيل عينات WaPOR متعددة التواريخ (2026-12-11)
- سُجلت مشاهد AETI الوطنية 2019-07-D1 و2021-01-D1 و2023-10-D1 في `platform.processing_run` بالأرقام 7 و8 و9، وجميعها `succeeded`.
- لكل تشغيل أربعة سجلات `processing_run_io` (COG المصدر كرابط، حدود OCHA، سكربت القص، GeoTIFF الناتج) وأصل `intermediate` واحد في `source_asset`.
- أصبح مجموع أصول WaPOR في النسخة v3-L2 ستة أصول، جميعها ذات SHA-256 محلي؛ وأكد `/api/provenance` العدد `asset_count=6` و`hashed_assets=6`.
- لا يوجد COG عالمي أصلي محفوظ محلياً ضمن سجل الأصول؛ الملفات الوطنية مشتقات مقصوصة باستخدام HTTP range requests، ولا تمثل الأرشيف العالمي الكامل.
- ملفات الأدلة: `reports/wapor_aeti_multidate_clip_metrics_v1.csv`، `reports/WAPOR_AETI_SYRIA_MULTIDATE_CLIP_QA_v1.md`، و`reports/register_wapor_multidate_samples.py`.
- التصحيح: بند v1.25 الذي قال إن العينات لم تسجل أصبح متجاوزاً بعد إكمال التسجيل في v1.26.


## v1.27 — اكتمال الأرشيف الوطني WaPOR AETI-D (2026-12-11)

- اكتمل اقتناء وقص 252/252 مشهداً dekadal للفترة 2018–2024 على حدود سوريا Admin0؛ 252 GeoTIFF + 252 manifest JSON، دون تواريخ مكررة.
- الحجم الكلي 1,343,090,118 bytes؛ 252 SHA-256 فريدة ومتحقق منها مقابل الملفات والـmanifests.
- خصائص موحدة: EPSG:4326، Int16، 6,925×5,130، NoData=-9999، scale=0.1، offset=0، mm/day؛ القيم الخام محفوظة.
- PostGIS: 252 عملية ناجحة، 252 أصل intermediate، و1,008 processing I/O؛ جميع مخرجات قاعدة البيانات متطابقة البصمة مع الملفات.
- واجهات /api/health و/api/provenance و/api/lineage و/api/governance عادت HTTP 200؛ خادم API وواجهة الخرائط يعملان محلياً على 8008 و8009.
- لم تُحفظ COGs العالمية الأصلية محلياً؛ المخرجات مشتقات وطنية مقصوصة باستخدام HTTP range requests. حقول ترخيص WaPOR وتاريخ الإصدار والوصول لا تزال ناقصة.
- سُجلت بصمتا سكربت عبر العمليات (36 عملية مبكرة و216 لاحقة)؛ جميعها ناجحة، لكن نسخة السكربت المبكرة لم تُحفظ مستقلة. التفاصيل في تقرير QA.
- الملفات: reports/WAPOR_AETI_SYRIA_ARCHIVE_COMPLETION_QA_v1.md، reports/wapor_aeti_syria_archive_inventory_v1.json، reports/wapor_aeti_syria_archive_inventory_v1.csv، reports/build_wapor_aeti_archive_inventory.py.
- التالي: إتاحة طبقة AETI الزمنية في استعلامات وخرائط المنصة الوطنية؛ E/I/T خارج نطاق هذه المرحلة.


## v1.28 — إتاحة أرشيف AETI على الخريطة (2026-12-11)

- أضيفت API لفهرس 252 مشهداً، وبيانات المشهد وإحداثياته، وصورة PNG شفافة مشتقة من GeoTIFF.
- أضيفت لوحة خريطة مستقلة لاختيار تاريخ AETI وعرض/إخفاء المشهد فوق خريطة سوريا. لا تُفعّل تلقائياً ولا تستبدل مؤشرات المنصة الأخرى.
- عرض PNG بدقة 1,800×1,333 مع قناع شفاف خارج حدود سوريا وتدرج ثابت 0–6 mm/day؛ القيم الخام في GeoTIFF لم تتغير.
- اختبارات API: scenes/info/image HTTP 200، تاريخ غير موجود HTTP 400، صفحة UI HTTP 200؛ Python compile وJavaScript syntax نجحا.
- اجتاز العرض اختبار Chrome headless بصرياً على الرابط http://127.0.0.1:8009/?aeti=2024-07-21؛ كما يدعم ?aeti=1 فتح أحدث مشهد. صورة الاختبار: reports/wapor_aeti_ui_v1_28_summer_clean.png.
- نسخ احتياطية قبل تعديل الخريطة: server.py.pre_wapor_aeti_map_v1_28 وindex.html.pre_wapor_aeti_map_v1_28.


## v1.29 — Complete WaPOR v3 L2 Syria component archive and map controls (2026-12-11)

- Completed all four national dekadal archives for 2018–2024: AETI, E, I and T; 252 scenes each, 1,008 GeoTIFF outputs total.
- Total local raster storage: 2,786,672,444 bytes (2.787 GB decimal). All 1,008 outputs have unique SHA-256 hashes matching their JSON manifests.
- All components use EPSG:4326 and a 6,925 × 5,130 national grid. AETI retains Int16/NoData -9999; E/I/T retain UInt8/NoData 255. Raw values, scale 0.1, offset 0, and mm/day units are preserved.
- PostGIS registration: 252 succeeded runs, 252 hashed intermediate assets and 1,008 processing I/O records per component; 4,032 I/O records across the four batches.
- Added component-aware API routes /api/wapor/scenes, /api/wapor/info, /api/wapor/image; legacy AETI routes remain supported.
- Added a WaPOR component selector to the MapLibre UI. Fixed display stretches: AETI 0–6, E 0–6, I 0–1.5, T 0–6 mm/day; values above the display maximum saturate visually only.
- Integrity QA: 252 manifests and 252 TIFFs per component; 252 unique dates and hashes per component; all SHA-256, sizes, CRS, dimensions, dtype and NoData checks passed.
- Important provenance distinction: local GeoTIFFs are national polygon-clipped derivatives (intermediate); original global FAO COGs remain remote inputs and were not downloaded in full. Provider-side checksums are not claimed.
- QA report: reports/WAPOR_COMPONENTS_SYRIA_ARCHIVE_COMPLETION_QA_v1_29.md; combined inventory: reports/wapor_v3_syria_national_archive_inventory_v1.json and .csv.

- Browser acceptance passed: E deep link loaded correctly, then E/I/T/AETI were each selected and rendered on the live MapLibre map with 252 dates and zero page errors. Screenshot: reports/wapor_components_ui_v1_29_I.png.


## v1.30 — WaPOR monthly national derivatives and dual-frequency map (2026-12-11)

- Built 84 monthly national rasters per component (AETI, E, I, T), covering 2018-01 through 2024-12; 336 outputs total, 336 unique SHA-256 hashes, and 1,833,481,648 raster bytes.
- Monthly totals are derived from the three dekadal mean daily rates using each dekad's actual calendar-day duration; all three dekads must be valid at a pixel. Leap-year February and short/long final dekads are handled explicitly.
- Monthly rasters use Int16 raw storage, scale 0.1, unit mm/month, EPSG:4326, 6,925 × 5,130, NoData=-32768, and 19,413,328 valid pixels per scene. The monthly inventory validates all TIFF hashes, manifests, dates, source dekads and raster metadata.
- All 336 monthly assets are registered as intermediate derivatives in PostGIS. Each component has 84 succeeded runs, 84 assets, 84 unique hashes, and 420 processing I/O records; no monthly asset lacks a local SHA-256.
- Monthly product IDs are explicitly SFS-DERIVED-L2-AETI-M, SFS-DERIVED-L2-E-M, SFS-DERIVED-L2-I-M, and SFS-DERIVED-L2-T-M. These are derived national monthly layers, not official FAO monthly mapsets.
- Added GET /api/wapor/monthly/scenes, /info, and /image; the map UI now switches between dekadal (252 dates) and monthly (84 dates) views for all four components. Existing dekadal endpoints and UI still pass regression checks.
- Monthly display upper bounds are rounded from sampled national p98 values: AETI 100, E 30, I 2, T 70 mm/month. This is a visualization stretch only; raw data are unchanged.
- Browser QA passed: monthly E July 2024 displayed with 84 dates; dekadal T July 21, 2024 displayed with 252 dates; zero page errors. All monthly scene endpoints and one monthly PNG endpoint returned HTTP 200.
- AETI versus E+I+T sampled consistency diagnostic across 84 months and 404,947 common sampled cells/month: mean exact equality fraction 94.94%; mean monthly mean absolute difference 0.00000209 mm; largest isolated difference 3.20 mm. Do not treat this as exact pixelwise equality; isolated differences remain flagged for targeted inspection.
- QA report: reports/WAPOR_V3_SYRIA_DEKADAL_MONTHLY_ARCHIVE_QA_v1_30.md; combined and per-component JSON/CSV monthly inventories are stored alongside it.
- Active outputs remain in the TEMP workspace pending a separate promotion/release decision; the source repository and GitHub were not modified.


## v1.31 — Full-resolution geodesic national monthly summaries (2026-12-11)

- Calculated 84 national monthly summaries for each of AETI, E, I and T (336 rows) by reading the full monthly GeoTIFFs, not the sampled display values.
- Spatial mean weighting uses each EPSG:4326 pixel's WGS84 geodesic area computed from its four cell corners. Valid support is 19,413,328 pixels and 187,422.958 km² for every component/month.
- Added GET /api/wapor/monthly/series?component=AETI|E|I|T. The endpoint returns 84 monthly national area-weighted means, valid area and pixel support, unit and weighting method.
- Added a national monthly time-series chart to the WaPOR panel. It appears when monthly frequency is selected and is hidden in dekadal mode. The map and chart are linked to the selected component.
- Browser QA passed: monthly E displayed 84 chart points from 2018-01 to 2024-12 with the July 2024 map; dekadal T retained 252 dates and hid the monthly chart; zero page errors. Screenshot: reports/wapor_monthly_ui_v1_31_E_series.png.
- Descriptive 84-month means of monthly national means: AETI 13.620, E 7.445, I 0.053, T 6.121 mm/month. These are raster-derived summaries, not field-validated measurements.
- Files: reports/build_wapor_monthly_national_series_v1_31.py; reports/wapor_v3_syria_monthly_national_series_v1.csv; component CSVs and JSON metadata.


## v1.32 — Export monthly national WaPOR series (2026-12-11)

- Added a CSV export button under the WaPOR monthly national time-series chart.
- Export includes component, month, national area-weighted mean, unit, valid pixel count and valid area in km²; UTF-8 BOM is included.
- Chrome browser QA intercepted the actual export action and verified the expected filename, text/csv MIME type, header and all 84 monthly rows (85 lines including header). Existing monthly map, chart and dekadal switching still passed with zero page errors.


## v1.33 — Final visual overlay acceptance (2026-12-11)

- Repeated browser QA with an explicit wait for the MapLibre image source to load; the national monthly raster overlay is visibly rendered on the Syria map and no failed network requests were observed.
- Final side-by-side screenshot with map and national monthly series chart: reports/wapor_monthly_chart_visible_v1_32.png. Separate map overlay screenshot: reports/wapor_overlay_loaded_v1_32.png.
- Final browser regression passed monthly E map + 84-point series + CSV export, then dekadal T map + 252 dates; zero JavaScript page errors.

## v1.34 — WaPOR administrative monthly statistics

Added the PostGIS table platform.wapor_admin_monthly_stats with 116,928 rows: 14 ADM1 governorates, 62 ADM2 districts, and 272 ADM3 subdistricts; 84 months (2018–2024) for AETI, E, I, and T. ADM3 statistics use the native WaPOR grid with EPSG:6933 equal-area pixel weights and exact fractional polygon-cell intersections at boundaries. ADM2/ADM1 are roll-ups of child weighted sums and support areas. The processing run WAPOR_V3_SYRIA_ADMIN_ZONAL_2018_2024_V1 has run_id=1354 and 352 input/output lineage records and three registered intermediate CSV assets. WaPOR version 6 now has 1,353 registered assets, all SHA-256 hashed.

New endpoint: GET /api/wapor/admin-series?level=ADM1|ADM2|ADM3&code=SYR...&component=AETI|E|I|T. It reads the PostGIS statistics table with the read-only API role. The monthly WaPOR panel now charts the selected administrative unit and exports its 84-month series. Existing dekadal/monthly raster overlays and national series remain available.

QA: reports/WAPOR_ADMIN_ZONAL_STATS_QA_v1.md. Local-only services remain on 127.0.0.1:8008 and 127.0.0.1:8009.

## v1.35 — WaPOR administrative choropleth

Added the read-only route /api/wapor/admin-choropleth?level=ADM1|ADM2|ADM3&component=AETI|E|I|T&month=YYYY-MM, returning the selected month's administrative polygons joined to the WaPOR version 6 zonal statistics. MapLibre renders a toggleable polygon choropleth above the monthly raster, supports ADM1/ADM2/ADM3, and shows value and coverage in polygon popups. Five quantile-derived classes are recalculated for the current month and level; colours are relative within that map and should not be compared directly across months or levels.

## v1.36 — Fixed temporal choropleth classes

The administrative choropleth now defaults to fixed component × administrative-level quantile thresholds computed from the full 84-month 2018–2024 record. This keeps colours comparable across months within the selected administrative level. A second mode retains current-month quantiles for relative spatial ranking. Levels have separate reference distributions, so fixed-mode colours are not directly comparable between ADM1, ADM2, and ADM3.

## v1.37 — Leave-one-year-out administrative anomalies

Added GET /api/wapor/admin-anomaly?level=ADM1|ADM2|ADM3&component=AETI|E|I|T&month=YYYY-MM. The endpoint compares each administrative unit with the same calendar month in the other six years (2018–2024, excluding the selected year). It returns current value, six-year reference mean and sample SD, absolute anomaly (mm/month), z-score, percentage anomaly where the reference mean is non-zero, and coverage. The map selector switches between monthly depth and a diverging anomaly map. Z-score is not a probability or significance test; the seven-year record is short, and irrigation (I) is zero-inflated.

## v1.38 — Administrative anomalies and timeline

Added /api/wapor/admin-anomaly for same-calendar-month leave-one-year-out anomalies. For a selected year/month, the reference is the other six years of 2018–2024. The response includes current value, baseline mean/SD, absolute anomaly (mm/month), z-score, percentage anomaly where defined, coverage, and baseline_n. The UI provides a monthly-value/anomaly map switch, an 84-month timeline with Play/Stop and synchronized scrubbing, and anomaly CSV export. For component I, use absolute anomaly (mm/month), not z-score, because its zero-inflated distribution can produce unstable standardized values. This short archive is descriptive, not a significance test or formal drought classification. See reports/WAPOR_ADMIN_ANOMALY_QA_v1_38.md.


## v1.39 — National administrative anomaly-area summary

Added GET /api/wapor/national-anomaly-area?component=AETI|E|I|T, returning 84 monthly summaries from 2018-01 to 2024-12. The metric classifies ADM3 subdistricts by the sign of each unit's leave-one-year-out same-calendar-month zonal-mean anomaly, then weights the unit classification by its valid WaPOR support area. The UI adds a below/above-reference area-share time series, selected-month figures and CSV export when monthly anomaly mode is active.

Important: this is the area share of ADM3 units whose zonal mean is below/above its reference, not a pixel-level raster anomaly-area fraction. The denominator is valid ADM3 support area, not the entire legal area of Syria. July 2024 examples and acceptance checks are in reports/WAPOR_NATIONAL_ANOMALY_AREA_QA_v1_39.md. API Python compilation and UI JavaScript syntax checks passed; all four components returned 84 ordered months and area percentages summing to 100%. Services remain local-only.
