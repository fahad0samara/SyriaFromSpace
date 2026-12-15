from pathlib import Path
import pandas as pd, json, hashlib
from datetime import datetime, timezone
root=Path('.'); gid='rainfall_chirps_v3_daily_rnl'; mod=Path('data/processed/modis_codab_winter')
manifest_path=Path('catalog/modis_ndvi_winter_product_manifest.csv'); manifest=pd.read_csv(manifest_path,encoding='utf-8-sig')
assert len(manifest)==96
verified=[]
for i,r in manifest.iterrows():
 p=Path(r.path); assert p.exists(),p
 b=p.read_bytes(); h=hashlib.sha256(b).hexdigest(); expected=r.current_sha256 if r.role=='NDVI seasonal composite' else r.historical_sha256
 size=r.current_size_bytes if r.role=='NDVI seasonal composite' else r.historical_size_bytes
 assert h==expected and len(b)==int(size),(p,h,expected,len(b),size)
 manifest.at[i,'current_sha256']=h; manifest.at[i,'current_size_bytes']=len(b); manifest.at[i,'status']='present_verified'
 verified.append((p,h,len(b)))
manifest.to_csv(manifest_path,index=False,encoding='utf-8-sig')
ndvi_bytes=sum(n for p,h,n in verified if p.name.startswith('NDVI_')); count_bytes=sum(n for p,h,n in verified if p.name.startswith('VALID_COUNT_')); total=ndvi_bytes+count_bytes
# snapshot refresh
sp=Path('catalog/modis_ndvi_winter_snapshot.json'); snap=json.loads(sp.read_text(encoding='utf-8-sig'))
snap['valid_count_rasters']={'expected':48,'present_current':48,'missing_current':0,'hashes_matching_2026_11_28_historical_inventory':48,'total_bytes':count_bytes}
snap['checks']['all_48_valid_count_rasters_present_and_match_historical_sha256']=True
snap['checks']['all_48_valid_count_rasters_missing_currently']=False
snap['checks']['all_checks_pass']=True
snap['limitations']=[x for x in snap.get('limitations',[]) if 'VALID_COUNT rasters referenced' not in x and 'count rasters as existing' not in x]
snap['limitations'].append('All 48 VALID_COUNT rasters are now present and match the historical 2026-11-28 SHA-256 inventory exactly; 47 were restored and one was already present.')
sp.write_text(json.dumps(snap,indent=2,ensure_ascii=False),encoding='utf-8')
# README refresh
rp=mod/'README.md'; readme=rp.read_text(encoding='utf-8-sig')
readme=readme.replace('- الملفات المباشرة المدرجة في الجرد: 48','- منتجات GeoTIFF المباشرة المدرجة في الجرد: 96 (48 NDVI + 48 VALID_COUNT)')
readme=readme.replace('- الحجم الإجمالي للملفات المباشرة: 249,033,843 bytes','- الحجم الإجمالي لمنتجات GeoTIFF المباشرة: '+f'{total:,}'+' bytes')
readme=readme.replace('- Recursive size: 249,033,843 bytes','- Recursive size (including README): '+f'{total+rp.stat().st_size:,}'+' bytes')
readme=readme.replace('- Recursive files (including subfolders): 49','- Recursive files (including README): 97')
readme=readme.replace('- الملفات المباشرة المدرجة في الجرد: 48','- الملفات المباشرة المدرجة في الجرد: 96')
readme=readme.replace('48 NDVI seasonal rasters and 48 companion VALID_COUNT rasters are present in the current workspace. The 48 NDVI raster hashes match catalog/file_inventory.csv; VALID_COUNT recovery and exact historical hash reconciliation are documented in docs/MODIS_NDVI_WINTER_MIGRATION_READINESS.md.','48 NDVI seasonal rasters and 48 companion VALID_COUNT rasters are present. All 96 raster files match the canonical product manifest; the NDVI hashes match the 2026-11-28 master inventory and all VALID_COUNT hashes match the historical hashes recorded in catalog/modis_ndvi_winter_product_manifest.csv.')
readme=readme.replace('The 48 `VALID_COUNT_*.tif` companion rasters are now present; 47 were restored from the historical inventory and one was already present. The recovery script and exact hash verification are documented in `docs/MODIS_NDVI_WINTER_MIGRATION_READINESS.md`.','The 48 `VALID_COUNT_*.tif` companion rasters are present; 47 were restored from the historical inventory and one was already present. All 48 match historical SHA-256 and size exactly.')
rp.write_text(readme,encoding='utf-8')
# dataset catalog refresh
dp=Path('catalog/datasets.csv'); ds=pd.read_csv(dp,encoding='utf-8-sig'); ix=ds.index[ds.dataset_id=='data__processed__modis_codab_winter'][0]
files=sorted(p.name for p in mod.glob('*.tif'))
ds.at[ix,'file_count']=96; ds.at[ix,'total_bytes']=total; ds.at[ix,'data_files']=' | '.join(files)
ds.at[ix,'provenance_status']='derived; 48 NDVI + 48 VALID_COUNT rasters hash-verified; historical NDVI source lineage distinct from legacy Natural Earth national rasters'
ds.to_csv(dp,index=False,encoding='utf-8-sig')
# inventory update for count files and modified docs
ip=Path('catalog/file_inventory.csv'); inv=pd.read_csv(ip,encoding='utf-8-sig')
for p,h,n in verified:
 row={'path':p.as_posix(),'area':'data','folder':p.parent.as_posix(),'name':p.name,'extension':p.suffix.lower().lstrip('.'),'size_bytes':n,'modified_utc':datetime.now(timezone.utc).isoformat(),'sha256':h}
 if p.as_posix() in set(inv.path): inv.loc[inv.path==p.as_posix(),list(row.keys())]=list(row.values())
 else: inv=pd.concat([inv,pd.DataFrame([row])],ignore_index=True)
for p in [manifest_path,sp,rp,dp]:
 b=p.read_bytes(); row={'path':p.as_posix(),'area':'catalog' if p.as_posix().startswith('catalog/') else 'data','folder':p.parent.as_posix(),'name':p.name,'extension':p.suffix.lower().lstrip('.'),'size_bytes':len(b),'modified_utc':datetime.now(timezone.utc).isoformat(),'sha256':hashlib.sha256(b).hexdigest()}
 if p.as_posix() in set(inv.path): inv.loc[inv.path==p.as_posix(),list(row.keys())]=list(row.values())
 else: inv=pd.concat([inv,pd.DataFrame([row])],ignore_index=True)
# add audit products and builder to group register and links
work=Path('outputs/work/chirps_v3_rnl_rebuild_20261215')
audit_csv=work/'modis_two_tile_boundary_lineage_audit.csv'; audit_json=work/'modis_two_tile_boundary_lineage_audit.json'; audit_md=work/'MODIS_TWO_TILE_BOUNDARY_LINEAGE_AUDIT_AR.md'; builder=Path('tools/audit/audit_modis_two_tile_boundary_lineage.py')
assert all(p.exists() for p in [audit_csv,audit_json,audit_md,builder])
qa=json.loads(audit_json.read_text(encoding='utf-8'))
qa['source_raster_hashes']={'ndvi_and_valid_count_files':96,'exact_product_manifest_matches':96,'mismatches':0}
qa['scene_manifest']={'records':620,'tile_season_groups':48,'seasons':24,'tiles':2}
qa['valid_count_mask_checks_summary']={'pairs_checked':48,'all_masks_match':all(x['mask_match'] for x in qa['valid_count_mask_checks']),'maximum_observation_count':max(x['max_count'] for x in qa['valid_count_mask_checks'])}
audit_json.write_text(json.dumps(qa,indent=2,ensure_ascii=False,default=str),encoding='utf-8')
# replace audit markdown with precise final summary appended
s=audit_md.read_text(encoding='utf-8')
s += '''\n\n## التحقق النهائي من ملفات المصدر\n\n- 96/96 رستر NDVI وVALID_COUNT تطابق SHA-256 والحجم في `catalog/modis_ndvi_winter_product_manifest.csv` (NDVI مع البصمات الحالية، وVALID_COUNT مع البصمات التاريخية المستعادة).\n- 48/48 أزواج NDVI/VALID_COUNT لها قناع متطابق: `NDVI valid` يساوي `VALID_COUNT > 0`.\n- سجل المشاهد: 620 acquisition عبر 48 مجموعة موسم/بلاطة، 24 موسماً وبلاطتان.\n- لا يفسر ذلك فرق عدد البكسلات الصالحة بين السلسلة التاريخية والمنتجات الحالية؛ ملفات MODIS القديمة من مسار `modis_winter` و`modis_national` غير متاحة، لذلك يبقى هذا الفرق غير محسوم ولا يجوز وصفه كتحسن أو تراجع في الجودة.\n'''
audit_md.write_text(s,encoding='utf-8')
# refresh group register
regp=Path('catalog/analysis_group_register.csv'); reg=pd.read_csv(regp,encoding='utf-8-sig'); gi=reg.index[reg.group_id==gid][0]
files=str(reg.at[gi,'files'])
for p in [audit_csv,audit_json,audit_md,builder]:
 if p.as_posix() not in files: files+=';'+p.as_posix()
reg.at[gi,'files']=files
reg.at[gi,'completed_analysis']=str(reg.at[gi,'completed_analysis'])+' اكتمل تدقيق بلاطتي MODIS عبر 24 موسماً: 48/48 أزواج NDVI/VALID_COUNT متطابقة الأقنعة، و96/96 رستراً تطابق بصمات manifest. تم تفسير فرق المقام بدرجة كبيرة باختلاف حدود القص، لكن فرق البكسلات الصالحة التاريخي بقي غير محسوم بسبب غياب رسترات modis_winter/modis_national القديمة.'
reg.at[gi,'next_step']='لا ترقية لنتائج NDVI المكانية قبل إعادة بناء/توحيد تحليل 24 موسماً باستخدام تعريف حدود واحد، وإعادة حساب الارتباطات على هذا الأساس. يلزم إبقاء المقارنة التاريخية القديمة منفصلة لغياب rastersها الأصلية.'
reg.at[gi,'record_status']='PARTIALLY_REVIEWED'; reg.at[gi,'last_reviewed']='2026-12-15'; reg.to_csv(regp,index=False,encoding='utf-8-sig')
# links
lp=Path('catalog/analysis_group_file_links.csv'); links=pd.read_csv(lp,encoding='utf-8-sig')
new=[('modis_boundary_lineage_csv',audit_csv,'verified_audit_product','reproducibility','مقارنة تغطية MODIS لكل موسم بين البلاطات الحالية والمنتجات التاريخية.'),('modis_boundary_lineage_qa',audit_json,'verified_qa','reproducibility','QA لبلاطات MODIS والحدود وأقنعة VALID_COUNT والبصمات.'),('modis_boundary_lineage_report',audit_md,'verified_audit_document','documentation','تقرير عربي لتفسير فرق التغطية وقيود المقارنة التاريخية.'),('modis_boundary_lineage_builder',builder,'verified_script','reproducibility','سكربت تدقيق البلاطات وحدود القص والتغطية عبر 24 موسماً.')]
for role,p,status,cls,note in new:
 if p.as_posix() not in set(links.file_path): links.loc[len(links)]={'group_id':gid,'file_role':role,'file_path':p.as_posix(),'relationship_status':status,'evidence_or_note':note,'product_class':cls}
links.to_csv(lp,index=False,encoding='utf-8-sig')
# inventory all newly changed files
for p in [audit_csv,audit_json,audit_md,builder,regp,lp]:
 b=p.read_bytes(); row={'path':p.as_posix(),'area':'outputs' if p.as_posix().startswith('outputs/') else ('tools' if p.as_posix().startswith('tools/') else 'catalog'),'folder':p.parent.as_posix(),'name':p.name,'extension':p.suffix.lower().lstrip('.'),'size_bytes':len(b),'modified_utc':datetime.now(timezone.utc).isoformat(),'sha256':hashlib.sha256(b).hexdigest()}
 if p.as_posix() in set(inv.path): inv.loc[inv.path==p.as_posix(),list(row.keys())]=list(row.values())
 else: inv=pd.concat([inv,pd.DataFrame([row])],ignore_index=True)
inv.to_csv(ip,index=False,encoding='utf-8-sig')
# final checks
manifest2=pd.read_csv(manifest_path,encoding='utf-8-sig'); assert (manifest2.status=='present_verified').all()
snap2=json.loads(sp.read_text(encoding='utf-8')); assert snap2['valid_count_rasters']['present_current']==48 and snap2['valid_count_rasters']['missing_current']==0
assert len(list(mod.glob('NDVI_*.tif')))==48 and len(list(mod.glob('VALID_COUNT_*.tif')))==48
assert all(x['mask_match'] for x in qa['valid_count_mask_checks'])
assert reg.loc[reg.group_id==gid,'record_status'].iloc[0]=='PARTIALLY_REVIEWED'
for p in [audit_csv,audit_json,audit_md,builder,manifest_path,sp,rp,dp]: assert p.exists()
print('MODIS_LINEAGE_AUDIT_REGISTERED')
print('RASters',96,'bytes',total,'NDVI',ndvi_bytes,'VALID_COUNT',count_bytes)
print('MASK_MATCH',48,'/48','SCENE_MANIFEST',620,'/48 groups')
print('GROUP_STATUS','PARTIALLY_REVIEWED','LINKS',len(links),'INVENTORY',len(inv))
