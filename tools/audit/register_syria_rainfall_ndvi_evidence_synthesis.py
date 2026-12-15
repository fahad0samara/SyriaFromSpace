from pathlib import Path
import pandas as pd, hashlib, json
from datetime import datetime, timezone
root=Path('.')
gid='rainfall_chirps_v3_daily_rnl'
fig=Path('outputs/figures/syria_rainfall_ndvi_evidence_synthesis_20261215.png')
w=Path('outputs/work/chirps_v3_rnl_rebuild_20261215')
brief=w/'SYRIA_RAINFALL_NDVI_EVIDENCE_BRIEF_AR.md'
builder=Path('tools/audit/build_syria_rainfall_ndvi_evidence_synthesis.py')
qa_path=w/'syria_rainfall_ndvi_evidence_synthesis_qa.json'
qa={'figure_exists':fig.exists(),'figure_bytes':fig.stat().st_size if fig.exists() else 0,'brief_exists':brief.exists(),'builder_exists':builder.exists(),'source_associations_exist':(w/'spatial_rainfall_ndvi_associations.csv').exists(),'source_cellwise_maps_exist':(w/'spatial_cellwise_ndvi_association_maps.png').exists(),'source_landcover_heatmap_exist':(w/'landcover_partial_association_heatmap.png').exists()}
for p in [fig,brief,builder]:
 if p.exists(): qa[p.as_posix()+'_sha256']=hashlib.sha256(p.read_bytes()).hexdigest()
qa_path.write_text(json.dumps(qa,indent=2,ensure_ascii=False),encoding='utf-8')
assert all([qa['figure_exists'],qa['brief_exists'],qa['builder_exists'],qa['source_associations_exist'],qa['source_cellwise_maps_exist'],qa['source_landcover_heatmap_exist']])
# register group
rp=Path('catalog/analysis_group_register.csv'); reg=pd.read_csv(rp,encoding='utf-8-sig'); ix=reg.index[reg.group_id==gid][0]
files=str(reg.at[ix,'files'])
for p in [fig,brief,qa_path,builder]:
 if p.as_posix() not in files: files+=';'+p.as_posix()
reg.at[ix,'files']=files
reg.at[ix,'completed_analysis']=str(reg.at[ix,'completed_analysis'])+' أُنشئت لوحة أدلة موحدة للمطر اليومي وNDVI، تجمع الخرائط الخلوية والارتباطات قبل/بعد ضبط المطر الموسمي ونتائج فئات الغطاء الأرضي؛ وأُرفق موجز عربي. النتيجة الأساسية: ارتباط تكرار الأيام الممطرة مع NDVI انخفض من +0.119 إلى -0.010 بعد ضبط إجمالي المطر الموسمي.'
reg.at[ix,'next_step']='إجراء مراجعة تحريرية مستقلة للوحة والموجز، ثم اتخاذ قرار موثق بشأن ترقية الملفات التحليلية المطلوبة فقط إلى outputs/reports؛ لا توسعة جديدة لتحليل فئات الغطاء الأرضي ولا إعادة بناء event_catalogue حالياً.'
reg.at[ix,'last_reviewed']='2026-12-15'; reg.at[ix,'record_status']='PARTIALLY_REVIEWED'
reg.to_csv(rp,index=False,encoding='utf-8-sig')
# links
lp=Path('catalog/analysis_group_file_links.csv'); links=pd.read_csv(lp,encoding='utf-8-sig'); existing=set(links.loc[links.group_id==gid,'file_path'])
rows=[
(gid,'scientific_synthesis_figure',fig.as_posix(),'verified_derived_product','لوحة علمية تجمع خريطة الارتباط الخلوي وارتباطات كل البكسلات قبل/بعد ضبط المطر ونتائج الغطاء الأرضي.','core_summary'),
(gid,'scientific_synthesis_brief',brief.as_posix(),'verified_derived_product','موجز عربي للنتائج والقيود والقرار التحريري.','documentation'),
(gid,'synthesis_qa',qa_path.as_posix(),'verified_qa','فحص وجود الشكل والموجز والمصادر وبصمات الملفات.','reproducibility'),
(gid,'synthesis_builder',builder.as_posix(),'source_code_write_call_confirmed','سكربت إنشاء لوحة أدلة المطر وNDVI من المنتجات المعزولة.','builder_reference')]
for row in rows:
 if row[2] not in existing: links.loc[len(links)]=dict(zip(['group_id','file_role','file_path','relationship_status','evidence_or_note','product_class'],row))
links.to_csv(lp,index=False,encoding='utf-8-sig')
# inventory: ensure each path unique and update hashes for new/changed assets
ip=Path('catalog/file_inventory.csv'); inv=pd.read_csv(ip,encoding='utf-8-sig'); inv=inv.drop_duplicates(subset=['path'],keep='last').copy()
for p in [fig,brief,qa_path,builder,rp,lp]:
 if not p.exists(): continue
 b=p.read_bytes(); rel=p.as_posix(); row={'path':rel,'area':'outputs' if rel.startswith('outputs/') else ('tools' if rel.startswith('tools/') else 'catalog'),'folder':p.parent.as_posix(),'name':p.name,'extension':p.suffix.lower().lstrip('.'),'size_bytes':len(b),'modified_utc':datetime.now(timezone.utc).isoformat(),'sha256':hashlib.sha256(b).hexdigest()}
 if rel in set(inv.path): inv.loc[inv.path==rel,list(row.keys())]=list(row.values())
 else: inv=pd.concat([inv,pd.DataFrame([row])],ignore_index=True)
# inventory's own row cannot self-hash; preserve established convention
inv.to_csv(ip,index=False,encoding='utf-8-sig')
# verify required group links and paths
reg2=pd.read_csv(rp,encoding='utf-8-sig'); links2=pd.read_csv(lp,encoding='utf-8-sig'); inv2=pd.read_csv(ip,encoding='utf-8-sig')
assert reg2.loc[reg2.group_id==gid,'record_status'].iloc[0]=='PARTIALLY_REVIEWED'
assert all(p.as_posix() in set(links2.loc[links2.group_id==gid,'file_path']) for p in [fig,brief,qa_path,builder])
assert all(p.exists() for p in [fig,brief,qa_path])
for p in [fig,brief,qa_path,builder,rp,lp]:
 row=inv2[inv2.path==p.as_posix()]
 assert len(row)==1 and row.iloc[0].sha256==hashlib.sha256(p.read_bytes()).hexdigest(),p
print('GROUP_REGISTER_PASS',gid,'status=',reg2.loc[reg2.group_id==gid,'record_status'].iloc[0])
print('LINKS',len(links2),'INVENTORY',len(inv2),'QA',json.dumps(qa,ensure_ascii=False))
