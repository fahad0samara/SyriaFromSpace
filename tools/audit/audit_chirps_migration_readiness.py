from pathlib import Path
import csv, json, hashlib, collections, datetime
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
CAN=ROOT/'data/external/chirps_v3_daily_rnl_syria'
PILOT=ROOT/'data/external/chirps_v3_daily_rnl_syria_pilot'
KEYS=('data/external/chirps_v3_daily_rnl_syria','data\\\\external\\\\chirps_v3_daily_rnl_syria','chirps_v3_daily_rnl_syria')
EXCLUDED={'.git','node_modules','.venv','venv','__pycache__'}
rows=[]
for f in ROOT.rglob('*'):
    if not f.is_file() or f.suffix.lower() not in {'.py','.ps1','.md','.json','.yml','.yaml','.toml','.html','.js','.ts','.tsx','.csv'}: continue
    rel=f.relative_to(ROOT)
    if f.resolve() == Path(__file__).resolve() or any(x in EXCLUDED for x in rel.parts): continue
    if rel.parts[0] in {'catalog','outputs'}: continue
    try: lines=f.read_text(encoding='utf-8-sig').splitlines()
    except Exception: continue
    found=[(i,line.strip()) for i,line in enumerate(lines,1) if any(k.lower() in line.lower() for k in KEYS)]
    if not found: continue
    area=rel.parts[0] if len(rel.parts)>1 else '(root)'
    kind='script' if f.suffix.lower() in {'.py','.ps1','.js','.ts','.tsx'} else ('documentation' if f.suffix.lower()=='.md' else 'manifest_or_web')
    rows.append({'file_path':f.relative_to(ROOT).as_posix(),'area':area,'kind':kind,'reference_count':len(found),'line_numbers':';'.join(str(x[0]) for x in found),'references':' || '.join(x[1][:220] for x in found[:6])})
files=[]
for f in sorted(CAN.iterdir()):
    if not f.is_file(): continue
    h=hashlib.sha256()
    with f.open('rb') as stream:
        for block in iter(lambda:stream.read(1024*1024),b''): h.update(block)
    files.append({'path':f.relative_to(ROOT).as_posix(),'size_bytes':f.stat().st_size,'sha256':h.hexdigest()})
meta=json.load(open(CAN/'metadata.json',encoding='utf-8'))
arr=np.load(CAN/'daily_precipitation_mm.npy',mmap_mode='r')
dates=list(csv.DictReader(open(CAN/'daily_dates.csv',encoding='utf-8-sig')))
grid=list(csv.DictReader(open(CAN/'grid_cells.csv',encoding='utf-8-sig')))
manifest=list(csv.DictReader(open(CAN/'daily_manifest.csv',encoding='utf-8-sig')))
pm=json.load(open(PILOT/'metadata.json',encoding='utf-8'))
pa=np.load(PILOT/'daily_precipitation_mm.npy',mmap_mode='r')
pmf=list(csv.DictReader(open(PILOT/'daily_manifest.csv',encoding='utf-8-sig')))
valid_pilot=int(pm.get('valid_data_days',len(pmf)))
pilot_eq=bool(pa.shape[0]>=3 and arr.shape[0]>=3 and np.array_equal(pa[:3],arr[:3],equal_nan=True))
checks={
 'array_shape_matches_metadata':list(arr.shape)==meta.get('array_shape'),
 'array_days_match_date_index':arr.shape[0]==len(dates),
 'array_cells_match_grid':arr.shape[1]==len(grid),
 'metadata_manifest_day_count_matches':meta.get('complete_days_in_manifest')==len(manifest),
 'pilot_three_slices_match_canonical':pilot_eq,
 'canonical_date_range_matches_metadata':bool(dates and dates[0].get('date','').startswith(meta['start_date']) and dates[-1].get('date','').startswith(meta['end_date'])),
 'no_partial_or_failed_manifest_days':meta.get('partial_missing_days_in_manifest')==0 and meta.get('failed_days_in_manifest')==0,
 'pilot_metadata_valid_days_match_manifest':valid_pilot==len(pmf),
}
impact=ROOT/'catalog/chirps_migration_impact.csv'
with impact.open('w',newline='',encoding='utf-8-sig') as stream:
    fields=list(rows[0]) if rows else ['file_path','area','kind','reference_count','line_numbers','references']
    writer=csv.DictWriter(stream,fieldnames=fields); writer.writeheader(); writer.writerows(rows)
snapshot={'generated_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'canonical_path':CAN.relative_to(ROOT).as_posix(),'pilot_path':PILOT.relative_to(ROOT).as_posix(),'canonical_files':files,'canonical_bytes':sum(x['size_bytes'] for x in files),'array_shape':list(arr.shape),'array_dtype':str(arr.dtype),'dates':len(dates),'grid_cells':len(grid),'manifest_rows':len(manifest),'pilot_date_index_rows':len(list(csv.DictReader(open(PILOT/'daily_dates.csv',encoding='utf-8-sig')))),'pilot_valid_days':valid_pilot,'pilot_nodata_rows':int(pa.shape[0]-valid_pilot),'impact_files':len(rows),'impact_by_kind':dict(collections.Counter(x['kind'] for x in rows)),'impact_by_area':dict(collections.Counter(x['area'] for x in rows)),'checks':checks,'all_checks_pass':all(checks.values()),'empty_legacy_processed_folders':[p.relative_to(ROOT).as_posix() for p in (ROOT/'data/processed').glob('*chirps*') if p.is_dir() and not any(x.is_file() and x.name!='README.md' for x in p.rglob('*'))]}
(ROOT/'catalog/chirps_migration_snapshot.json').write_text(json.dumps(snapshot,indent=2),encoding='utf-8')
md=['# CHIRPS Daily RNL - migration readiness audit','',f"Audit date (UTC): {snapshot['generated_utc']}",'','## Decision','', 'The canonical CHIRPS package already resides in one coherent source directory. No data relocation is justified at this stage. First establish a controlled dataset interface and update consumers in small batches; preserve the current canonical path until every consumer is verified.','', '## Verified source package','',f"- Canonical path: `{snapshot['canonical_path']}/`",f"- Pilot path: `{snapshot['pilot_path']}/` (test-only)",f"- Canonical package: {len(files)} files; {snapshot['canonical_bytes']:,} bytes",f"- Daily array: {arr.shape}, dtype `{arr.dtype}`",f"- Dates: {len(dates)}; grid cells: {len(grid)}; manifest rows: {len(manifest)}",f"- Pilot date-index rows: {snapshot['pilot_date_index_rows']}; valid days: {valid_pilot}; NoData rows: {snapshot['pilot_nodata_rows']}; first three valid array slices match canonical: `{pilot_eq}`",'', '## Integrity checks','']
for k,v in checks.items(): md.append(f"- [{'x' if v else ' '}] `{k}`")
md += ['', '## Consumer impact', '', f"- {len(rows)} files reference the canonical CHIRPS path or package identifier."]
for area,count in snapshot['impact_by_area'].items(): md.append(f'- `{area}/`: {count} files')
md += ['', 'The detailed file/line inventory is `catalog/chirps_migration_impact.csv`. SHA-256 values for every canonical package file are in `catalog/chirps_migration_snapshot.json`.','', '## Existing legacy folders','']
for x in snapshot['empty_legacy_processed_folders']: md.append(f'- `{x}/`: no non-README data files; do not treat as an input or destination.')
md += ['', '## Safe next steps','', '1. Keep the canonical package unchanged and immutable during migration.','2. Introduce a single documented path/config constant for CHIRPS consumers; do not change output paths.','3. Update production scripts in small groups and test each group against the canonical array/grid/date index.','4. Mark old root-level inspection scripts as diagnostics only; do not delete them without approval.','5. Rebuild the catalog and run the complete test suite after each consumer batch.','6. Only consider moving the package if a later architecture decision establishes a better canonical source location and a complete rollback plan.','', '## Scope and safeguards','', 'This audit only reads source files and data, then writes its own CSV/JSON/Markdown audit outputs. It does not move, rename, delete, overwrite or transform source data.']
(ROOT/'docs/CHIRPS_MIGRATION_READINESS.md').write_text('\n'.join(md)+'\n',encoding='utf-8')
print(json.dumps(snapshot,ensure_ascii=True))
