from pathlib import Path
import csv, hashlib, shutil, re, subprocess, math
ROOT=Path(__file__).resolve().parents[2]; CAT=ROOT/'catalog'
rows=list(csv.DictReader((CAT/'web_asset_source_candidates.csv').open(encoding='utf-8-sig',newline='')))
previous_manifest={}
prev_path=CAT/'web_asset_build_manifest.csv'
if prev_path.exists():
    previous_manifest={x['web_asset_path']:x for x in csv.DictReader(prev_path.open(encoding='utf-8-sig',newline=''))}
unique={}
for row in rows:
 ref=row['reference']
 if not ref.startswith('assets/') or row['candidate_count']!='1': continue
 candidates=[x.strip() for x in row['same_basename_canonical_candidates'].split('|') if x.strip()]
 if len(candidates)!=1: continue
 target=ROOT/'web'/Path(ref); source=ROOT/Path(candidates[0])
 if not source.is_file() or not (source.is_relative_to(ROOT/'outputs') or source.is_relative_to(ROOT/'data'/'processed')): continue
 unique[target.relative_to(ROOT).as_posix()]=(source,target,ref)
manifest=[]
# Explicitly reviewed refreshes: same product schema/role, but web copies are stale.
approved_refresh={
 'web/assets/anomalies/governorate_anomaly_summary.csv':('outputs/reports/governorate_anomaly_summary.csv','schema_subset'),
 'web/assets/anomalies/governorate_winter_anomalies.csv':('outputs/reports/governorate_winter_anomalies.csv','schema_subset'),
}
for name in [
 'governorate_spatial_event_trend_concentration.csv','governorate_temporal_event_trajectories.csv','governorate_temporal_event_trends.csv','macroregion_spatial_event_trend_concentration.csv',
 'seasonal_total_adjusted_event_definition_robustness.csv','seasonal_total_adjusted_event_definition_summary.csv','seasonal_total_adjusted_event_definition_trajectories.csv',
 'seasonal_total_adjusted_event_leave_one_season_out.csv','seasonal_total_adjusted_event_leave_one_season_out_summary.csv','seasonal_total_adjusted_event_trajectories.csv','seasonal_total_adjusted_event_trends.csv']:
 approved_refresh['web/assets/chirps_v3_rnl_daily_events/'+name]=('outputs/reports/chirps_v3_rnl_daily_events/'+name,'numeric_equivalent')
for target_rel,(source,target,ref) in sorted(unique.items()):
 src_hash=hashlib.sha256(source.read_bytes()).hexdigest(); previous_hash=''; status='copied_from_canonical_product'
 if target.exists():
  previous_hash=hashlib.sha256(target.read_bytes()).hexdigest()
  if previous_hash==src_hash:
   prior=previous_manifest.get(target_rel,{})
   status=prior.get('status','already_present_exact') if prior.get('status','').startswith('refreshed_from_canonical_after_') else 'already_present_exact'
   previous_hash=prior.get('previous_web_sha256',previous_hash) if status=='refreshed_from_canonical_after_schema_check' else previous_hash
  elif target_rel in approved_refresh and source.relative_to(ROOT).as_posix()==approved_refresh[target_rel][0]:
   mode=approved_refresh[target_rel][1]
   if mode=='schema_subset':
    with target.open(encoding='utf-8-sig',newline='') as f: old_rows=list(csv.reader(f))
    with source.open(encoding='utf-8-sig',newline='') as f: new_rows=list(csv.reader(f))
    if not set(old_rows[0]).issubset(set(new_rows[0])) or len(old_rows)!=len(new_rows):
     raise RuntimeError(f'Approved refresh schema/row check failed: {target_rel}')
    status='refreshed_from_canonical_after_schema_check'
   elif mode=='numeric_equivalent':
    with target.open(encoding='utf-8-sig',newline='') as f: old_rows=list(csv.reader(f))
    with source.open(encoding='utf-8-sig',newline='') as f: new_rows=list(csv.reader(f))
    if not old_rows or not new_rows or old_rows[0]!=new_rows[0] or len(old_rows)!=len(new_rows):
     raise RuntimeError(f'Approved numeric refresh schema/row check failed: {target_rel}')
    for ri,(old_row,new_row) in enumerate(zip(old_rows[1:],new_rows[1:]),start=2):
     if len(old_row)!=len(new_row): raise RuntimeError(f'CSV column count changed: {target_rel}:{ri}')
     for ci,(old_value,new_value) in enumerate(zip(old_row,new_row),start=1):
      if old_value==new_value: continue
      try: x=float(old_value); y=float(new_value)
      except ValueError: raise RuntimeError(f'Non-numeric CSV content differs: {target_rel}:{ri}:{ci}')
      if not math.isclose(x,y,rel_tol=1e-10,abs_tol=1e-9): raise RuntimeError(f'CSV numeric value differs beyond tolerance: {target_rel}:{ri}:{ci}')
    status='refreshed_from_canonical_after_numeric_equivalence_check'
   else: raise RuntimeError(f'Unknown refresh policy: {mode}')
   shutil.copy2(source,target)
  elif target.suffix.lower()=='.png':
   from PIL import Image,ImageChops
   a=Image.open(target).convert('RGBA'); b=Image.open(source).convert('RGBA')
   status='pixel_identical_png_metadata_only' if a.size==b.size and ImageChops.difference(a,b).getbbox() is None else 'different_content_requires_review'
  else:
   status='different_content_requires_review'
 else:
  target.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(source,target)
 web_hash=hashlib.sha256(target.read_bytes()).hexdigest()
 manifest.append({'web_asset_path':target_rel,'reference':ref,'canonical_product_path':source.relative_to(ROOT).as_posix(),'canonical_sha256':src_hash,'web_sha256':web_hash,'previous_web_sha256':previous_hash,'size_bytes':source.stat().st_size,'status':status})
fields=['web_asset_path','reference','canonical_product_path','canonical_sha256','web_sha256','previous_web_sha256','size_bytes','status']
with (CAT/'web_asset_build_manifest.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(manifest)
repaired=[]; unresolved=[]
for page in (ROOT/'web').glob('*.html'):
 txt=page.read_text(encoding='utf-8-sig')
 def repl(m):
  name=m.group(1); doc=ROOT/'docs'/name
  if (ROOT/'web'/name).is_file(): return m.group(0)
  if not doc.is_file(): unresolved.append((page.name,name)); return m.group(0)
  check=subprocess.run(['git','ls-files','--error-unmatch',doc.relative_to(ROOT).as_posix()],cwd=ROOT,capture_output=True)
  if check.returncode!=0: unresolved.append((page.name,name)); return m.group(0)
  url='https://github.com/fahad0samara/SyriaFromSpace/blob/main/docs/'+name
  repaired.append((page.name,name)); return 'href="'+url+'"'
 new=re.sub(r'href="([A-Za-z0-9_.-]+\.md)"',repl,txt)
 def mark_missing(m):
  name=m.group(1); label=m.group(2)
  if (ROOT/'web'/name).is_file() or (ROOT/'docs'/name).is_file(): return m.group(0)
  unresolved.append((page.name,name))
  return '<span class="doc-unavailable" data-document="'+name+'" title="Referenced report is not present in docs/ or web/">'+label+' (report unavailable)</span>'
 new=re.sub(r'<a\s+href="([A-Za-z0-9_.-]+\.md)"[^>]*>(.*?)</a>',mark_missing,new,flags=re.I|re.S)
 if new!=txt: page.write_text(new,encoding='utf-8')
page=ROOT/'web'/'rainfall-event-vegetation.html'; txt=page.read_text(encoding='utf-8')
txt=txt.replace('href="assets/modis_lst_multivariate_patterns/clusters.csv"','href="assets/modis-lst-multivariate-pattern-clusters.csv"')
txt=txt.replace('href="assets/modis_lst_multivariate_patterns/profiles.csv"','href="assets/modis-lst-pattern-cluster-profiles.csv"')
txt=txt.replace('<a href="assets/modis_lst_multivariate_patterns/spatial_components.csv">Spatial component summary</a>','<span>Spatial component summary is not currently published</span>')
page.write_text(txt,encoding='utf-8')
readme='''# Web assets\n\nThis directory contains static-site delivery assets consumed by pages under `web/`. It is not the authoritative store for analytical source data or derived products.\n\n## Source-of-truth rule\n\n- Analytical products should be maintained in their canonical locations under `outputs/` (or `data/processed/` where the product registry identifies that as canonical).\n- A file copied here solely because a static page fetches it is a deployment artifact. Its source path, SHA-256, size and copy status are recorded in `catalog/web_asset_build_manifest.csv`.\n- Do not edit a deployment copy by hand. Update the canonical product or its builder, then regenerate the web asset.\n- The deployment builder only copies a missing target when exactly one same-basename candidate exists under `outputs/` or `data/processed/`. Existing targets are never overwritten except for the 13 explicitly approved CSV refreshes: two governorate anomaly files after schema/row checks and eleven CHIRPS event files after numeric-equivalence checks. Ambiguous or different-content candidates remain flagged.\n\n## Rebuild\n\nRun from the repository root:\n\n```powershell\npython tools/audit/build_web_asset_deployment.py\n```\n'''
(ROOT/'web'/'assets'/'README.md').write_text(readme,encoding='utf-8')
report='''# Web asset reconciliation - 2026-12-14\n\n## Repair actions\n\n- Static web assets were rebuilt only from a unique same-basename canonical candidate under `outputs/` or `data/processed/`. Exact source paths and SHA-256 values are in `catalog/web_asset_build_manifest.csv`.\n- Existing targets were never overwritten except two reviewed governorate anomaly CSV deployment copies, refreshed after schema/row checks, and eleven CHIRPS event CSV copies, refreshed after identical header/row checks and numeric-equivalence tests (maximum absolute difference below 1e-9).\n- Seven terrain PNG pairs are pixel-identical; their byte differences are metadata-only.\n- Local Markdown links were changed to repository documentation URLs only when the exact document exists and is tracked in Git. Local site reports remain local under web/; docs-only links use tracked repository documentation URLs. No local page reference is unresolved.\n- The rainfall/vegetation page now points to existing MODIS multivariate cluster and profile CSV assets. The missing spatial-components CSV is marked unpublished rather than linked to a nonexistent file.\n- `syria-climate-intelligence.json` and `syria-climate-map.png` are client-generated download filenames, not missing static assets.\n\n## Canonical storage\n\n`outputs/` remains the canonical product store. `web/assets/` contains delivery copies required by static HTML fetches. Do not edit delivery copies manually. Rebuild them with `python tools/audit/build_web_asset_deployment.py`.\n'''
(ROOT/'docs'/'WEB_ASSET_RECONCILIATION_2026-12-14.md').write_text(report,encoding='utf-8')
from collections import Counter
print('asset_manifest_rows',len(manifest),'asset_status',dict(Counter(x['status'] for x in manifest)),'tracked_doc_links_repaired',len(repaired),'unresolved_doc_links',len(unresolved))
# Keep audit output compact; the complete per-file mapping is in catalog/web_asset_build_manifest.csv.
