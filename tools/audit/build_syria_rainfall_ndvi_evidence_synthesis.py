from pathlib import Path
import pandas as pd, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
from PIL import Image
root=Path('.')
w=Path('outputs/work/chirps_v3_rnl_rebuild_20261215')
out=Path('outputs/figures/syria_rainfall_ndvi_evidence_synthesis_20261215.png')
df=pd.read_csv(w/'spatial_rainfall_ndvi_associations.csv')
sub=df[(df.configuration=='t1_consecutive') & (df.class_code==0)].copy()
metrics=['wet_day_frequency_pct','event_count','longest_dry_spell_days','top_event_share_season_pct','mean_event_duration_days']
sub=sub.set_index('metric').loc[metrics].reset_index()
land=df[(df.configuration=='t1_consecutive') & (df.class_code.isin([10,20,30,40,50,60]))].copy()
land=land[land.metric=='wet_day_frequency_pct'].pivot(index='landcover_class',columns='metric',values='two_way_fixed_effect_partial_rank_rho_controlling_season_precip')
land_names={10:'Trees',20:'Shrubland',30:'Grassland',40:'Cropland',50:'Built-up',60:'Bare / sparse'}
land.index=[land_names.get(i,str(i)) for i in land.index]
fig=plt.figure(figsize=(13,6.2), constrained_layout=True)
gs=GridSpec(1,2,figure=fig,width_ratios=[1,1])
ax1=fig.add_subplot(gs[0,0])
x=np.arange(len(sub)); width=.36
ax1.bar(x-width/2,sub['two_way_fixed_effect_partial_rank_rho'],width,label='Before seasonal-rainfall control')
ax1.bar(x+width/2,sub['two_way_fixed_effect_partial_rank_rho_controlling_season_precip'],width,label='After seasonal-rainfall control')
ax1.axhline(0,color='black',linewidth=.8)
ax1.set_xticks(x); ax1.set_xticklabels(['Wet-day\nfrequency','Event\ncount','Longest dry\nspell','Top-event\nshare','Mean event\nduration'],fontsize=9)
ax1.set_ylabel('Partial rank correlation (rho)'); ax1.set_title('All valid pixels · 178,116 cell-season pairs',fontweight='bold')
ax1.legend(fontsize=8,frameon=False); ax1.grid(axis='y',alpha=.2)
ax2=fig.add_subplot(gs[0,1])
vals=land.to_numpy(); vmax=max(abs(np.nanmin(vals)),abs(np.nanmax(vals)))
im=ax2.imshow(vals,aspect='auto',cmap='RdBu_r',vmin=-vmax,vmax=vmax)
ax2.set_yticks(np.arange(len(land.index))); ax2.set_yticklabels(land.index,fontsize=9)
ax2.set_xticks([0]); ax2.set_xticklabels(['Wet-day frequency\n(after rainfall control)'],fontsize=9)
for i,v in enumerate(vals[:,0]): ax2.text(0,i,f'{v:+.3f}',ha='center',va='center',fontsize=9)
ax2.set_title('Land-cover strata · exploratory only',fontweight='bold')
fig.colorbar(im,ax=ax2,fraction=.045,pad=.04,label='Partial rank correlation (rho)')
fig.suptitle('Syria | Daily rainfall structure and seasonal MODIS NDVI · 2001–2025',fontsize=17,fontweight='bold')

fig.savefig(out,dpi=190,bbox_inches='tight'); plt.close(fig)
# Arabic brief
brief=w/'SYRIA_RAINFALL_NDVI_EVIDENCE_BRIEF_AR.md'
brief.write_text('''# موجز الأدلة: بنية المطر اليومي وعلاقتها بـNDVI في سوريا\n\n**الفترة:** 2001-10-01 إلى 2025-04-30؛ 24 موسماً مطرياً.  \n**المكان:** 7,428 خلية CHIRPS بدقة 0.05°، و7,425 خلية دخلت التحليل الخلوي.  \n**البيانات:** CHIRPS v3 Daily RNL، وMODIS MOD13Q1 winter NDVI، وESA WorldCover 2021.\n\n![ملخص الارتباطات](../../figures/syria_rainfall_ndvi_evidence_synthesis_20261215.png)\n\n![الخرائط الخلوية](spatial_cellwise_ndvi_association_maps.png)\n\n## النتيجة الرئيسية\n\nتوجد علاقة موجبة خام بين تكرار الأيام الممطرة وNDVI على مستوى الخلايا والمواسم (rho=+0.119)، لكنها تقترب من الصفر بعد ضبط إجمالي المطر الموسمي (rho=-0.010). كذلك ينخفض ارتباط عدد الأحداث من +0.046 إلى -0.042. هذا يعني أن الارتباط الخام لا يقدم دليلاً مستقلاً على أثر توزيع المطر اليومي بعد احتساب كمية المطر الموسمية.\n\n## التباين المكاني\n\nفي التحليل الخلوي لتكرار الأيام الممطرة، كان الارتباط الخام مع NDVI موجباً في 83.41% من الخلايا (الوسيط +0.2729). بعد ضبط إجمالي المطر الموسمي أصبح سالباً في 62.87% من الخلايا (الوسيط -0.0723). هذه ارتباطات زمنية استكشافية لكل خلية وليست خرائط أثر سببي.\n\n## الغطاء الأرضي\n\nبعد ضبط إجمالي المطر الموسمي، معاملات الارتباط الجزئي لتكرار الأيام الممطرة صغيرة ومتباينة الإشارة بين فئات WorldCover: الأشجار +0.014، الشجيرات +0.012، المراعي -0.018، الأراضي الزراعية +0.017، المباني +0.027، والأراضي العارية تقارب الصفر. لا يوجد أساس قوي لترتيب الفئات أو إعلان فئة أكثر حساسية. تصنيف WorldCover 2021 ثابت عبر المواسم، والتعرض المطري على مستوى خلية CHIRPS ويُكرر عبر فئات الغطاء داخل الخلية.\n\n## البيانات والتحليل\n\n- 5,094 شريحة يومية CHIRPS، و24 موسماً مطرياً.\n- 713,088 سجل خلية–موسم–تعريف حدث؛ 536,381 سجل NDVI؛ 2,145,524 سجل في لوحة الربط.\n- تغطية MODIS الصالحة داخل خلايا CHIRPS: 98.70–98.77% حسب الموسم.\n- استخدمت بلاطتا MODIS الموسميتان h20v5 وh21v5؛ لم يستخدم مجلد modis_national لأنه لا يحتوي رسترات NDVI.\n\n## القيود والنواقص\n\n1. CHIRPS اليومي ناتج عن تفكيك ERA5 لمجاميع خماسية، وليس رصداً يومياً مستقلاً من محطات.\n2. NDVI مجمّع على أثر خلية CHIRPS 0.05°؛ لا توجد دلالة على مطر أدق من هذه الشبكة.\n3. لا توجد معايرة شاملة بمحطات مطر حديثة داخل سوريا.\n4. WorldCover 2021 لا يمثل تغير الغطاء الأرضي عبر 24 موسماً.\n5. دمشق ممثلة بخمس خلايا فقط في الملخص الخلوي.\n6. الارتباطات لا تثبت السببية ولا تزيل كل الاعتماد المكاني والزمني.\n\n## القرار\n\nالمنتج مناسب كملخص علمي استكشافي يوضح أن العلاقة الخام بين تكرار الأيام الممطرة وNDVI تضعف بشدة بعد ضبط كمية المطر الموسمية. لا نوصي بتوسيع تحليل الغطاء الأرضي أو ادعاء ترتيب فئاته. تبقى الحزمة معزولة في outputs/work ولا تُرقّى نتائجها إلى الإنتاج قبل مراجعة واعتماد منفصلين.\n\n**الحالة:** `ANALYSIS_COMPLETE_ISOLATED_REVIEW_PENDING`؛ وسجل المجموعة العام يبقى `PARTIALLY_REVIEWED`.\n''',encoding='utf-8')
print('FIGURE',out,out.stat().st_size)
print('BRIEF',brief,brief.stat().st_size)
print('LANDCOVER',land.to_string())
print('ALL_PIXEL',sub[['metric','two_way_fixed_effect_partial_rank_rho','two_way_fixed_effect_partial_rank_rho_controlling_season_precip']].to_string(index=False))
