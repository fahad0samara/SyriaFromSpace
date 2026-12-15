from pathlib import Path
import pandas as pd, hashlib, json
from datetime import datetime, timezone
root=Path('.')
out=Path('outputs/work/imerg_recovery_20261215')
fig=Path('outputs/figures/syria_precipitation_evidence_synthesis_20261215.png')
md=out/'SYRIA_PRECIPITATION_EVIDENCE_BRIEF_AR.md'
content='''# موجز الأدلة المكانية للهطول في سوريا

**تاريخ الإصدار:** 2026-12-15
**المقارنة:** CHIRPS v3 وGPM IMERG Final V07B
**نطاق الشبكة:** 7,428 خلية سورية بدقة CHIRPS 0.05°
**الشكل الجامع:** `outputs/figures/syria_precipitation_evidence_synthesis_20261215.png`

![لوحة الأدلة](../../figures/syria_precipitation_evidence_synthesis_20261215.png)

## الرسالة العلمية

تُظهر المقارنة أن الفروق بين CHIRPS وIMERG ذات بنية مكانية واضحة، لكن فحص التضاريس على كامل شبكة سوريا لا يدعم تفسيراً رتيباً بسيطاً لهذه الفروق. وفي المقابل، توجد خلايا غربية تتكرر فيها قيم CHIRPS الشهرية الشديدة؛ وهي أهداف مناسبة للمراقبة والتحقيق، لا قياسات مؤكدة.

## النتائج الأربع

1. **التباين المكاني:** خريطة وسيط نسبة CHIRPS/IMERG عبر 7,428 خلية و15 شهراً مختاراً تُظهر مناطق تكون فيها CHIRPS أعلى أو أدنى من IMERG. هذه مقارنة بين منتجين وليست خريطة انحياز مقابل الحقيقة الأرضية.
2. **تكرار القيم الشديدة:** خلال 168 شهراً من أكتوبر 2001 إلى أبريل 2025، تجاوزت 206 خلايا عتبة 500 ملم شهرياً مرة واحدة على الأقل؛ 48 خلية تجاوزتها في خمسة أشهر أو أكثر، وست خلايا في عشرة أشهر أو أكثر. لا تمثل هذه العتبة فترة عودة إحصائية أو مستوى تصميم هيدرولوجياً.
3. **التضاريس:** بعد ضبط رتب الارتفاع وخطي الطول والعرض، بلغ ارتباط الميل مع فرق أقصى المنتجين `+0.0082`، ومع نسبة أقصى المنتجين `-0.0069`. فواصل bootstrap المكانية عند 0.25° و0.5° و1° شملت الصفر في كل الحالات (250 إعادة سحب لكل مقياس). النتيجة لا تدعم تفسيراً تضاريسياً وطنياً مستقراً ضمن عينة المقارنة.
4. **دراسة الحالات القصوى:** بلغت نسب CHIRPS/IMERG في الحالات الثلاث `2.80` و`2.91` و`2.66`. هذه حالات مختارة وليست تحققاً شاملاً؛ خلية IMERG الأقرب بدقة 0.1° تختلف في الدعم المكاني عن خلية CHIRPS 0.05°.

## ما يمكن قوله وما لا يمكن قوله

- يمكن القول إن هناك تبايناً مكانياً بين تقديرات المنتجين، وإن بعض خلايا CHIRPS تُظهر تجاوزات شهرية متكررة تستحق الفحص.
- يمكن القول إن فحص التضاريس الحالي لم يجد ارتباطاً رتيباً مستقراً يفسر الفروق على المستوى الوطني.
- لا يمكن وصف IMERG أو CHIRPS بأنه الحقيقة الأرضية؛ IMERG Final منتج فضائي-محطّي مدمج، وCHIRPS تقدير هطول بالأقمار الصناعية مع معلومات مساعدة.
- لا يمكن اعتبار المقارنات القصوى دليلاً على خطأ أحد المنتجين؛ اختلاف دقة الشبكة والموقع وطريقة التراكم مهم.
- لا توجد في هذه الدراسة سلسلة حديثة كافية من محطات المطر السورية المستقلة للتحقق الشامل.
- نتائج المقارنة المكانية بين CHIRPS وIMERG مبنية على 15 شهراً مختاراً فقط. لا تدّعي هذه اللوحة إعادة إنتاج سلسلة 168 شهراً للمنتجين.

## المدخلات والمنتجات المصدرية

- `outputs/reports/chirps_imerg_fullgrid_terrain_cell_metrics.csv`
- `outputs/reports/chirps_imerg_fullgrid_terrain_associations.csv`
- `outputs/reports/chirps_imerg_fullgrid_terrain_spatial_block_bootstrap.csv`
- `outputs/reports/chirps_extreme_pixel_recurrence_thresholds.csv`
- `outputs/reports/chirps_extreme_pixel_spatial_records.csv`
- `outputs/reports/imerg_chirps_extreme_pixel_comparison.csv`

## القرار التحريري

هذه اللوحة تصلح كملخص نتائج استكشافي/منهجي للمقارنة، مع عرض النتيجة السلبية للتضاريس وفصل دراسات الحالات عن النتائج الوطنية. لا تُستخدم لتصحيح القيم أو معايرة أحد المنتجين. تبقى حالة المجموعة `PARTIALLY_REVIEWED` لأن إعادة إنتاج المقارنة طويلة الفترة ما زالت متعذرة: 153 ملف IMERG من أصل 168 مفقودة محلياً، كما أن CHIRPS monthly rasters الكاملة غير موجودة في المسار المعتمد.
'''
md.write_text(content,encoding='utf-8')
# QA
qa={'figure_exists':fig.exists(),'figure_bytes':fig.stat().st_size if fig.exists() else 0,'brief_exists':md.exists(),'figure_sha256':hashlib.sha256(fig.read_bytes()).hexdigest() if fig.exists() else None,'brief_sha256':hashlib.sha256(md.read_bytes()).hexdigest(),'source_files_exist':all(Path(p).exists() for p in ['outputs/reports/chirps_imerg_fullgrid_terrain_cell_metrics.csv','outputs/reports/chirps_imerg_fullgrid_terrain_associations.csv','outputs/reports/chirps_imerg_fullgrid_terrain_spatial_block_bootstrap.csv','outputs/reports/chirps_extreme_pixel_recurrence_thresholds.csv','outputs/reports/chirps_extreme_pixel_spatial_records.csv','outputs/reports/imerg_chirps_extreme_pixel_comparison.csv'])}
qa_path=out/'syria_precipitation_evidence_synthesis_qa.json'; qa_path.write_text(json.dumps(qa,indent=2,ensure_ascii=False),encoding='utf-8')
# Register group links
lp=Path('catalog/analysis_group_file_links.csv'); links=pd.read_csv(lp); gid='precipitation_cross_product_validation'; existing=set(links.loc[links.group_id==gid,'file_path'])
new=[
{'group_id':gid,'file_role':'scientific_synthesis_figure','file_path':fig.as_posix(),'relationship_status':'reviewed_value_assessment','evidence_or_note':'لوحة 4 أقسام: نسبة CHIRPS/IMERG، تكرار العتبات، ارتباط التضاريس مع bootstrap مكاني، وثلاث حالات قصوى.','product_class':'core_summary'},
{'group_id':gid,'file_role':'scientific_synthesis_brief','file_path':md.as_posix(),'relationship_status':'reviewed_value_assessment','evidence_or_note':'موجز عربي يفسر النتائج الأربع ويفصل حدود الاستدلال والبيانات.','product_class':'documentation'},
{'group_id':gid,'file_role':'synthesis_qa','file_path':qa_path.as_posix(),'relationship_status':'reviewed_value_assessment','evidence_or_note':'فحص وجود الشكل والموجز والمدخلات وبصمات الملفات.','product_class':'reproducibility'},
{'group_id':gid,'file_role':'synthesis_builder','file_path':'tools/audit/build_syria_precipitation_evidence_synthesis.py','relationship_status':'source_code_write_call_confirmed','evidence_or_note':'سكربت إنشاء لوحة الأدلة الأربع من منتجات التحليل المسجلة.','product_class':'builder_reference'}]
for x in new:
 if x['file_path'] not in existing: links.loc[len(links)]=x
links.to_csv(lp,index=False,encoding='utf-8-sig')
# Inventory update, include builder and outputs, update changed register files
ip=Path('catalog/file_inventory.csv'); inv=pd.read_csv(ip); inv=inv[inv.path!='catalog/file_inventory.csv'].copy(); known=set(inv.path)
for rel in [fig.as_posix(),md.as_posix(),qa_path.as_posix(),'tools/audit/build_syria_precipitation_evidence_synthesis.py','catalog/analysis_group_file_links.csv']:
 p=Path(rel)
 if not p.exists(): continue
 b=p.read_bytes(); row={'path':rel,'area':'outputs' if rel.startswith('outputs/') else ('tools' if rel.startswith('tools/') else 'catalog'),'folder':p.parent.as_posix(),'name':p.name,'extension':p.suffix.lower().lstrip('.'),'size_bytes':len(b),'modified_utc':datetime.now(timezone.utc).isoformat(),'sha256':hashlib.sha256(b).hexdigest()}
 if rel in known: inv.loc[inv.path==rel,list(row.keys())]=list(row.values())
 else: inv=pd.concat([inv,pd.DataFrame([row])],ignore_index=True); known.add(rel)
inv.to_csv(ip,index=False,encoding='utf-8-sig')
# Update group register
rp=Path('catalog/analysis_group_register.csv'); reg=pd.read_csv(rp); ix=reg.index[reg.group_id==gid][0]
reg.at[ix,'files']=str(reg.at[ix,'files'])+';'+fig.as_posix()+';'+md.as_posix()+';'+qa_path.as_posix()
reg.at[ix,'completed_analysis']=str(reg.at[ix,'completed_analysis'])+' أُنتجت لوحة أدلة موحدة من أربع لوحات: التباين المكاني CHIRPS/IMERG على 7,428 خلية، تكرار تجاوز 500mm خلال 168 شهراً، فواصل bootstrap للتضاريس بعد الضبط، وثلاث حالات مقارنة قصوى. أُرفق موجز عربي يحدد النتائج وحدود الاستدلال.'
reg.at[ix,'next_step']='إعداد النسخة التحريرية النهائية لنتائج المقارنة القصيرة مع إبقاء نتائج 168 شهراً التاريخية منفصلة بوضوح عن المنتجات التي أمكن إعادة إنتاجها؛ لا توسعة تحليلية قبل سد فجوة المدخلات.'
reg.at[ix,'last_reviewed']='2026-12-15'; reg.at[ix,'record_status']='PARTIALLY_REVIEWED'
reg.to_csv(rp,index=False,encoding='utf-8-sig')
# refresh inventory hashes for modified catalog files
inv=pd.read_csv(ip)
for rel in ['catalog/analysis_group_register.csv','catalog/analysis_group_file_links.csv']:
 p=Path(rel); b=p.read_bytes(); inv.loc[inv.path==rel,['size_bytes','modified_utc','sha256']]=[len(b),datetime.now(timezone.utc).isoformat(),hashlib.sha256(b).hexdigest()]
inv.to_csv(ip,index=False,encoding='utf-8-sig')
# verify assets and hashes
assert qa['figure_exists'] and qa['brief_exists'] and qa['source_files_exist']
for rel in [fig.as_posix(),md.as_posix(),qa_path.as_posix(),'tools/audit/build_syria_precipitation_evidence_synthesis.py','catalog/analysis_group_register.csv','catalog/analysis_group_file_links.csv']:
 row=inv[inv.path==rel]
 assert len(row)==1 and hashlib.sha256(Path(rel).read_bytes()).hexdigest()==row.iloc[0].sha256, rel
print('SYNTHESIS_QA_PASS',json.dumps(qa,ensure_ascii=False))
print('LINKS',len(links),'INVENTORY',len(inv),'GROUP_STATUS',reg.loc[ix,'record_status'])
