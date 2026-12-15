from pathlib import Path
root=Path('.')
marker='## Final scientific and visual QA review (2026-12-15)'
section='''

## Final scientific and visual QA review (2026-12-15)

The isolated reconstruction was checked against the actual CSV outputs and figures:

- Key uniqueness passed: no duplicate `(cell_id, season, configuration)` keys in the 713,088-row rainfall event table; no duplicate `(cell_id, season, class_code)` keys in the 536,381-row NDVI table; and no duplicate `(configuration, season, cell_id, class_code)` keys in the 2,145,524-row joined panel.
- The primary all-pixel `t1_consecutive` panel contains 178,116 cell-season pairs across 7,425 cells and 24 seasons. This differs from the earlier retained panel (177,036 pairs / 7,380 cells); the isolated reconstruction uses both MODIS seasonal tiles and achieves 98.70–98.77% valid-pixel coverage. Treat the earlier tables as a historical run, not as the exact current reconstruction.
- Recomputed two-way fixed-effect partial-rank coefficients match the CSV. For wet-day frequency, event count, longest dry spell, top-event share and mean event duration, coefficients before / after seasonal precipitation control are respectively `+0.118903 / -0.010252`, `+0.045644 / -0.041671`, `-0.018827 / +0.014897`, `+0.006392 / +0.020689`, and `+0.091206 / +0.039162`.
- Alternating-projection residualization reached the configured `1e-9` tolerance in six iterations for the primary wet-day, event-count, longest-dry-spell and top-event-share variables and for NDVI/seasonal precipitation. Mean event duration did not cross that strict tolerance within 100 iterations; however, its raw and precipitation-controlled coefficients were unchanged to floating-point precision when independently extended to 1,000 iterations. This is recorded as a numerical convergence note, not a substantive change to the result.
- Cellwise correlations: 7,420 cells have sufficient paired seasons (at least 18); five cells have fewer than 18 and are excluded from correlation summaries. Wet-day-frequency raw median rho is `+0.272876` (83.41% positive), changing after seasonal-precipitation control to median `-0.072309` (62.87% negative). Longest-dry-spell raw median rho is `-0.234705` (86.44% negative), changing after control to `-0.067686` (64.91% negative).
- Current land-cover wet-day-frequency coefficients after precipitation control are: tree `+0.014379` (552 cells), shrub `+0.011648` (296), grass `-0.018208` (4,017), cropland `+0.016625` (3,696), built-up `+0.027181` (1,091), and bare/sparse `-0.000215` (5,272). Herbaceous wetland is not estimated (10 cells only). These small mixed-sign coefficients are not an ecological sensitivity ranking.
- Both generated figures were visually inspected. Syria/admin boundaries and the 0.05-degree cell pattern are legible, the four map panels use a consistent diverging scale, and the land-cover heatmap labels and coefficients are readable. No obvious spatial misalignment was observed.

Interpretation remains exploratory: no causal inference, no independent local gauge validation, and no correction for all spatial/serial dependence. The five sparse cellwise records and Damascus's five-cell governorate sample must not support local ranking claims. `event_catalogue.csv` remains intentionally unbuilt. Outputs remain in `outputs/work/`; no production files were promoted or altered.

Status remains `PARTIALLY_REVIEWED` for the overall group because legacy product lineage and the final production-promotion decision remain open.
'''
p=root/'docs/CHIRPS_V3_RNL_SPATIAL_EVENT_NDVI.md';s=p.read_text(encoding='utf-8-sig')
if marker not in s:p.write_text(s.rstrip()+section+'\n',encoding='utf-8')
# Append concise status note once.
sm='## CHIRPS v3 RNL × MODIS NDVI final QA (2026-12-15)'
status='''

## CHIRPS v3 RNL × MODIS NDVI final QA (2026-12-15)

- Audited uniqueness and dimensions of the isolated rainfall, NDVI and joined panels; all analysis keys are unique.
- Confirmed current all-pixel panel: 178,116 cell-season pairs / 7,425 cells / 24 seasons; MODIS valid coverage 98.70–98.77%. The earlier retained panel has different support and is documented as a historical run.
- Rechecked the five primary fixed-effect partial-rank coefficients, cellwise correlations, land-cover estimates and both figures. A 100-versus-1,000-iteration check showed no material coefficient change; mean-event-duration residualization has a tiny numerical tolerance plateau, recorded in the analysis note.
- Cellwise summaries use 7,420 eligible cells; five cells have fewer than 18 paired seasons. Damascus remains a five-cell governorate sample.
- No production promotion, data deletion/move, source-data modification, Git commit/push or deployment. Overall group status remains `PARTIALLY_REVIEWED` pending legacy lineage review and a separate promotion decision.
- Detailed results: `docs/CHIRPS_V3_RNL_SPATIAL_EVENT_NDVI.md`; isolated files: `outputs/work/chirps_v3_rnl_rebuild_20261215/`.
'''
p=root/'docs/STATUS.md';s=p.read_text(encoding='utf-8-sig')
if sm not in s:p.write_text(s.rstrip()+status+'\n',encoding='utf-8')
# Add the final QA note to the isolated Arabic readme.
rm='## مراجعة الجودة العلمية والبصرية'
readme='''

## مراجعة الجودة العلمية والبصرية

- مفاتيح الجداول فريدة: لا توجد ازدواجية في جداول المطر أو NDVI أو لوحة الربط.
- لوحة كل البكسلات للتعريف الأساسي تضم 178,116 زوج خلية–موسم عبر 7,425 خلية و24 موسماً؛ تغطية MODIS الصالحة 98.70–98.77%. تختلف عن اللوحة التاريخية المحتفظ بها لأن إعادة البناء الحالية استخدمت بلاطتي MODIS الموسميتين.
- الارتباط الخلوي: 7,420 خلية مؤهلة (18 موسماً على الأقل)، وخمس خلايا لا تملك عدداً كافياً من المواسم. وسيط ارتباط تكرار الأيام الممطرة الخام `+0.272876` (83.41% موجب)، وبعد ضبط المطر الموسمي `-0.072309` (62.87% سالب). وسيط ارتباط أطول فترة جفاف الخام `-0.234705`، وبعد الضبط `-0.067686`.
- فُحصت الخرائط بصرياً؛ حدود المحافظات وشبكة 0.05° واضحة ولا يظهر انزياح مكاني واضح. معاملات الغطاء الأرضي صغيرة ومختلطة الإشارة، ولا تصلح لترتيب الحساسية البيئية.
- اختبار التكرارات أظهر ثبات معاملات الارتباط الأساسية عملياً؛ تفصيل تقارب متغير مدة الحدث موثق في تقرير التحليل.
- بقيت دمشق ممثلة بخمس خلايا فقط. لا سببية ولا تحقق مستقل شامل بمحطات محلية.
- لا ترقية إلى الإنتاج؛ الحالة `ANALYSIS_COMPLETE_ISOLATED_REVIEW_PENDING`، وسجل المجموعة العام ما زال `PARTIALLY_REVIEWED`.
'''
p=root/'outputs/work/chirps_v3_rnl_rebuild_20261215/README_AR.md';s=p.read_text(encoding='utf-8-sig')
if rm not in s:p.write_text(s.rstrip()+readme+'\n',encoding='utf-8')
print('UPDATED docs and isolated README; markers present:')
for f,m in [('docs/CHIRPS_V3_RNL_SPATIAL_EVENT_NDVI.md',marker),('docs/STATUS.md',sm),('outputs/work/chirps_v3_rnl_rebuild_20261215/README_AR.md',rm)]:print(f,m in (root/f).read_text(encoding='utf-8-sig'))
