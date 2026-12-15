from pathlib import Path
import pandas as pd, json
root=Path('.')
df=pd.read_csv('outputs/reports/syria_governorate_24season_timeseries.csv')
# Stable chronological order
seasons=sorted(df.season.unique(), key=lambda s:int(s[:4]))
rows=[]
for gov,g in df.groupby(['governorate_en','governorate_ar'],sort=True):
    en,ar=gov
    g=g.copy()
    rain=g.loc[g.median_rain_anomaly_pct.idxmin()]
    veg=g.loc[g.median_winter_ndvi_delta.idxmin()]
    joint=g.loc[g.joint_below_baseline_pct.idxmax()]
    recent=g.loc[g.season.eq('2024-2025')].iloc[0]
    severe=int((g.joint_below_baseline_pct>=50).sum())
    rows.append({'governorate_en':en,'governorate_ar':ar,'grid_cells':int(g.grid_cells.iloc[0]),
      'worst_rain_season':rain.season,'worst_rain_median_anomaly_pct':round(float(rain.median_rain_anomaly_pct),2),
      'worst_vegetation_season':veg.season,'worst_vegetation_median_ndvi_delta':round(float(veg.median_winter_ndvi_delta),4),
      'highest_joint_season':joint.season,'highest_joint_below_baseline_pct':round(float(joint.joint_below_baseline_pct),1),
      'seasons_joint_ge_50pct':severe,'current_2024_25_joint_pct':round(float(recent.joint_below_baseline_pct),1),
      'current_2024_25_rain_anomaly_pct':round(float(recent.median_rain_anomaly_pct),1),
      'current_2024_25_ndvi_delta':round(float(recent.median_winter_ndvi_delta),4)})
summary=pd.DataFrame(rows).sort_values('current_2024_25_joint_pct',ascending=False)
out=Path('outputs/reports'); out.mkdir(parents=True,exist_ok=True)
summary.to_csv(out/'syria_governorate_extreme_seasons_summary.csv',index=False,encoding='utf-8-sig')
# Detailed long table retains all seasonal records, sorted chronologically
ordered=df.copy(); ordered['season_order']=ordered.season.map({s:i for i,s in enumerate(seasons)})
ordered=ordered.sort_values(['governorate_en','season_order']).drop(columns='season_order')
ordered.to_csv(out/'syria_governorate_extreme_seasons_timeseries.csv',index=False,encoding='utf-8-sig')
# JSON data for interactive page
payload=[]
for en,ar in sorted(df[['governorate_en','governorate_ar']].drop_duplicates().itertuples(index=False,name=None)):
    g=df[df.governorate_en.eq(en)].copy(); g['ord']=g.season.map({s:i for i,s in enumerate(seasons)}); g=g.sort_values('ord')
    payload.append({'en':en,'ar':ar,'n':int(g.grid_cells.iloc[0]),'series':g[['season','median_rain_anomaly_pct','median_winter_ndvi_delta','joint_below_baseline_pct','rain_below_baseline_pct','ndvi_below_baseline_pct']].round(4).to_dict('records')})
js=json.dumps({'governorates':payload},ensure_ascii=False)
html='''<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>السنوات الاستثنائية في المحافظات السورية</title><script src="https://cdn.jsdelivr.net/npm/chart.js"></script><style>
:root{color-scheme:dark}body{margin:0;background:#101820;color:#edf2f4;font-family:Tahoma,Arial,sans-serif;line-height:1.6}.wrap{max-width:1180px;margin:auto;padding:24px}.muted{color:#aab8c2}.panel{background:#192630;border:1px solid #344550;border-radius:14px;padding:18px;margin:14px 0}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:12px}.metric{font-size:26px;font-weight:bold}.chart{height:320px;position:relative}select{background:#263944;color:white;border:1px solid #536775;border-radius:8px;padding:10px;font-size:16px;min-width:220px}table{width:100%;border-collapse:collapse;font-size:14px}th,td{padding:9px;border-bottom:1px solid #354550;text-align:right}th{color:#b9d1df} .scroll{overflow:auto}a{color:#8ed0e8}@media(max-width:600px){.wrap{padding:12px}.chart{height:260px}}
</style></head><body><main class="wrap"><h1>السنوات الاستثنائية في المحافظات السورية</h1><p class="muted">مقارنة 24 موسماً (2001–2002 إلى 2024–2025): أدنى شذوذ مطري، وأضعف NDVI شتوي، وأعلى تزامن مكاني لانخفاض المؤشرين.</p>
<div class="panel"><label for="gov">اختر المحافظة: </label> <select id="gov"></select><div class="grid" id="metrics"></div></div>
<div class="panel"><h2>تاريخ شذوذ المطر</h2><p class="muted">وسيط انحراف المطر الموسمي لكل خلية عن وسيطها في المواسم الـ23 السابقة؛ القيم السالبة تعني أقل من خط الأساس.</p><div class="chart"><canvas id="rain"></canvas></div></div>
<div class="panel"><h2>تاريخ NDVI الشتوي</h2><p class="muted">فرق NDVI عن وسيط الخلية التاريخي؛ لا يمثل قياساً مباشراً لإنتاجية المحاصيل.</p><div class="chart"><canvas id="ndvi"></canvas></div></div>
<div class="panel"><h2>نسبة خلايا المحافظة التي اجتمع فيها انخفاض المطر وNDVI</h2><p class="muted">نسبة مكانية لكل موسم، وليست نسبة السكان أو الأراضي الزراعية المتضررة.</p><div class="chart"><canvas id="joint"></canvas></div></div>
<div class="panel"><h2>ملخص السنوات القصوى للمحافظات</h2><div class="scroll"><table><thead><tr><th>المحافظة</th><th>أسوأ موسم مطري</th><th>شذوذ المطر</th><th>أضعف NDVI</th><th>الموسم</th><th>أعلى تزامن مشترك</th><th>الموسم</th><th>مواسم التزامن ≥50%</th></tr></thead><tbody id="summary"></tbody></table></div></div>
<div class="panel"><b>حدود التفسير</b><ul><li>كل خلية تقارن بخط أساسها الخاص؛ ثم تلخص القيم بوسيط المحافظة.</li><li>عتبة 50% في عدّ المواسم المتكررة حد وصفي اختير لتسهيل المقارنة، وليست عتبة علمية للضرر.</li><li>CHIRPS daily RNL يعيد توزيع المجاميع الخماسية زمنياً باستخدام ERA5؛ لذلك يفضّل تفسير المجاميع الموسمية لا توقيت الأيام كقياس مستقل.</li><li>NDVI يقيس اخضرار السطح ولا يقيس الغلة. لا تثبت هذه المقارنة علاقة سببية بين المطر والغطاء النباتي.</li><li>دمشق (5 خلايا)، القنيطرة (65)، وطرطوس (73) عينات صغيرة نسبياً؛ تُقرأ نتائجها بحذر.</li></ul></div>
<p class="muted">مصدر الرسوم: سلسلة CHIRPS وMODIS الشتوية المحضّرة ضمن مشروع SyriaFromSpace.</p></main><script>
const DATA=__DATA__; const sel=document.getElementById('gov'); DATA.governorates.forEach((g,i)=>{let o=document.createElement('option');o.value=i;o.textContent=g.ar+' — '+g.en+' ('+g.n+')';sel.appendChild(o)});
let charts={};function chart(id,label,labels,values,color){if(charts[id])charts[id].destroy();charts[id]=new Chart(document.getElementById(id),{type:'line',data:{labels,datasets:[{label,data:values,borderColor:color,backgroundColor:color+'22',fill:true,tension:.22,pointRadius:2}]},options:{responsive:true,maintainAspectRatio:false,plugins:{legend:{labels:{color:'#edf2f4'}}},scales:{x:{ticks:{color:'#b8c5cc',maxRotation:60,minRotation:45},grid:{color:'#344550'}},y:{ticks:{color:'#b8c5cc'},grid:{color:'#344550'}}}}});}
function show(){let g=DATA.governorates[+sel.value],s=g.series,last=s[s.length-1];document.getElementById('metrics').innerHTML=[['عدد خلايا الشبكة',g.n],['أدنى شذوذ مطري',Math.min(...s.map(x=>x.median_rain_anomaly_pct)).toFixed(1)+'%'],['أضعف NDVI شتوي',Math.min(...s.map(x=>x.median_winter_ndvi_delta)).toFixed(4)],['التزامن في 2024–25',last.joint_below_baseline_pct.toFixed(1)+'%']].map(x=>'<div class="panel"><div class="muted">'+x[0]+'</div><div class="metric">'+x[1]+'</div></div>').join('');let labels=s.map(x=>x.season);chart('rain','وسيط شذوذ المطر %',labels,s.map(x=>x.median_rain_anomaly_pct),'#54b4d3');chart('ndvi','وسيط فرق NDVI',labels,s.map(x=>x.median_winter_ndvi_delta),'#a6c875');chart('joint','خلايا ذات انخفاض مشترك %',labels,s.map(x=>x.joint_below_baseline_pct),'#e7a65a');}
sel.addEventListener('change',show);show();
const rows=__SUMMARY__;document.getElementById('summary').innerHTML=rows.map(r=>'<tr><td>'+r.governorate_ar+'</td><td>'+r.worst_rain_season+'</td><td>'+r.worst_rain_median_anomaly_pct+'%</td><td>'+r.worst_vegetation_median_ndvi_delta+'</td><td>'+r.worst_vegetation_season+'</td><td>'+r.highest_joint_below_baseline_pct+'%</td><td>'+r.highest_joint_season+'</td><td>'+r.seasons_joint_ge_50pct+'</td></tr>').join('');
</script></body></html>'''
html=html.replace('__DATA__',js).replace('__SUMMARY__',json.dumps(summary.to_dict('records'),ensure_ascii=False))
Path('web/governorate-extremes.html').write_text(html,encoding='utf-8')
# Arabic report
lines=['# السنوات المناخية الاستثنائية في المحافظات السورية','', 'تحليل وصفي لـ14 محافظة عبر 24 موسماً من 2001–2002 إلى 2024–2025.','', '## التعريفات','- أسوأ موسم مطري: أقل وسيط لشذوذ المطر الموسمي بين خلايا المحافظة.','- أضعف موسم NDVI: أقل وسيط لفرق NDVI الشتوي عن وسيط الخلية في المواسم الـ23 السابقة.','- أعلى تزامن: أعلى نسبة من خلايا المحافظة التي اجتمع فيها انخفاض المطر وNDVI عن خط أساس كل خلية.','- تكرار التزامن: عدد المواسم التي بلغت فيها نسبة التزامن 50% أو أكثر؛ حد وصفي وليس عتبة ضرر.','', '## النتائج حسب المحافظة','']
for _,r in summary.iterrows():
    lines.append(f"- **{r.governorate_ar}** ({r.governorate_en}, {r.grid_cells} خلايا): أسوأ مطر {r.worst_rain_season} ({r.worst_rain_median_anomaly_pct:+.1f}%)؛ أضعف NDVI {r.worst_vegetation_season} ({r.worst_vegetation_median_ndvi_delta:+.4f})؛ أعلى تزامن {r.highest_joint_season} ({r.highest_joint_below_baseline_pct:.1f}%)؛ مواسم التزامن ≥50%: {r.seasons_joint_ge_50pct}.")
lines += ['', '## قيود التفسير','- المقاييس تلخص شذوذات الخلايا عن خطوط أساسها الخاصة، ولا تقارن قيماً خاماً بين المحافظات.','- CHIRPS daily RNL يعيد توزيع المجاميع الخماسية باستخدام ERA5؛ المجاميع الموسمية أوثق تفسيراً من توقيت الأيام.','- NDVI مؤشر اخضرار وليس غلة محصول. النتائج لا تثبت السببية أو الضرر الزراعي.','- دمشق 5 خلايا فقط، والقنيطرة 65، وطرطوس 73؛ يجب الحذر عند تفسير نتائج العينات الصغيرة.','']
(out/'Syria_Governorate_Extreme_Seasons_AR.md').write_text('\n'.join(lines),encoding='utf-8')
print('DONE rows',len(df),'governorates',len(summary),'seasons',len(seasons))
print(summary[['governorate_en','worst_rain_season','worst_rain_median_anomaly_pct','worst_vegetation_season','worst_vegetation_median_ndvi_delta','highest_joint_season','highest_joint_below_baseline_pct','seasons_joint_ge_50pct']].to_string(index=False))
print('HTML_BYTES',Path('web/governorate-extremes.html').stat().st_size)
