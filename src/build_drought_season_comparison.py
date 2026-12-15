from pathlib import Path
import pandas as pd, numpy as np, json
p=Path('outputs/reports/syria_national_grid_24season_timeseries.csv')
d=pd.read_csv(p)
seasons=['2007-2008','2024-2025']
assert set(seasons).issubset(set(d.season.unique()))
base=d[d.season.isin(seasons)].copy()
# validate fixed grid
counts=base.groupby('season').cell_id.nunique().to_dict(); print('CELL_COUNTS',counts)
assert counts['2007-2008']==7428 and counts['2024-2025']==7428
wide=base.pivot(index='cell_id',columns='season',values=['longitude','latitude','rain_pct_vs_23season_median','ndvi_delta_vs_23season_median'])
records=[]
for cid,row in wide.iterrows():
    lon=float(row[('longitude','2024-2025')]); lat=float(row[('latitude','2024-2025')])
    r07=row[('rain_pct_vs_23season_median','2007-2008')]; r24=row[('rain_pct_vs_23season_median','2024-2025')]
    n07=row[('ndvi_delta_vs_23season_median','2007-2008')]; n24=row[('ndvi_delta_vs_23season_median','2024-2025')]
    if not np.isfinite(lon) or not np.isfinite(lat): continue
    records.append({'type':'Feature','geometry':{'type':'Point','coordinates':[lon,lat]},'properties':{
      'cell_id':int(cid),'rain_0708':None if pd.isna(r07) else round(float(r07),2),'rain_2425':None if pd.isna(r24) else round(float(r24),2),
      'ndvi_0708':None if pd.isna(n07) else round(float(n07),4),'ndvi_2425':None if pd.isna(n24) else round(float(n24),4),
      'joint_0708':bool(pd.notna(r07) and pd.notna(n07) and r07<0 and n07<0),
      'joint_2425':bool(pd.notna(r24) and pd.notna(n24) and r24<0 and n24<0)}})
geo={'type':'FeatureCollection','features':records}
assets=Path('web/assets'); assets.mkdir(parents=True,exist_ok=True)
(assets/'syria_2007_08_vs_2024_25_grid.geojson').write_text(json.dumps(geo,separators=(',',':')),encoding='utf-8')
# summary metrics national, valid cells
summ=[]
for season,tag in [('2007-2008','0708'),('2024-2025','2425')]:
 g=d[d.season.eq(season)]
 rv=g.rain_pct_vs_23season_median.dropna(); nv=g.ndvi_delta_vs_23season_median.dropna()
 joint=((g.rain_pct_vs_23season_median<0)&(g.ndvi_delta_vs_23season_median<0))
 summ.append({'season':season,'cells':int(g.cell_id.nunique()),'rain_median_anomaly_pct':round(float(rv.median()),2),'rain_below_pct':round(float((rv<0).mean()*100),2),'ndvi_valid':int(nv.size),'ndvi_median_delta':round(float(nv.median()),4),'ndvi_below_pct':round(float((nv<0).mean()*100),2),'joint_cells':int(joint.sum()),'joint_pct_all_cells':round(float(joint.mean()*100),2)})
summary=pd.DataFrame(summ)
Path('outputs/reports/syria_2007_08_vs_2024_25_national_comparison.csv').write_text(summary.to_csv(index=False),encoding='utf-8-sig')
# map page
html='''<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>مقارنة جفاف سوريا: 2007–08 و2024–25</title><link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css"><script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script><style>
*{box-sizing:border-box}body{margin:0;background:#101820;color:#edf2f4;font-family:Tahoma,Arial,sans-serif;line-height:1.55}.wrap{max-width:1450px;margin:auto;padding:18px}.muted{color:#aab8c2}.controls,.stats,.mapcard{background:#192630;border:1px solid #354550;border-radius:12px;padding:14px;margin:12px 0}.controls{display:flex;gap:14px;align-items:center;flex-wrap:wrap}select{background:#263944;color:white;border:1px solid #617482;padding:9px;border-radius:7px;font-size:15px}.maps{display:grid;grid-template-columns:1fr 1fr;gap:14px}.map{height:590px;border-radius:8px;overflow:hidden}.mapcard h2{margin:0 0 8px;font-size:19px}.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:10px}.stat{padding:10px;background:#22333e;border-radius:8px}.value{font-size:23px;font-weight:bold}.legend{display:flex;gap:12px;flex-wrap:wrap;font-size:13px}.dot{display:inline-block;width:11px;height:11px;border-radius:50%;margin-left:5px}.note{font-size:13px;color:#b9c7ce}@media(max-width:850px){.maps{grid-template-columns:1fr}.map{height:430px}}
</style></head><body><main class="wrap"><h1>سوريا: مقارنة موسمي 2007–2008 و2024–2025</h1><p class="muted">مقارنة مكانية على شبكة CHIRPS الوطنية (7,428 خلية)، باستخدام خط أساس مستقل لكل خلية من المواسم الـ23 السابقة لها.</p>
<div class="controls"><label>المؤشر: <select id="metric"><option value="rain">شذوذ المطر (%)</option><option value="ndvi">فرق NDVI الشتوي</option><option value="joint">انخفاض المطر وNDVI معاً</option></select></label><span class="note">المقياس اللوني موحد بين الخريطتين حتى تكون المقارنة عادلة.</span></div>
<div class="stats" id="stats"></div><div class="maps"><section class="mapcard"><h2>2007–2008</h2><div id="map07" class="map"></div></section><section class="mapcard"><h2>2024–2025</h2><div id="map24" class="map"></div></section></div>
<section class="mapcard"><h2>مفتاح القراءة</h2><div id="legend" class="legend"></div><p class="note">كل نقطة تمثل مركز خلية شبكية تقريبية 0.05°؛ لا تمثل حدود حقل أو وحدة إدارية. في وضع التزامن، الأحمر يعني أن شذوذ المطر وفرق NDVI كلاهما دون خط الأساس الخاص بالخلية.</p></section>
<section class="mapcard"><h2>ملاحظات منهجية</h2><ul class="note"><li>المطر هو مجموع الموسم، وشذوذه النسبي محسوب مقابل وسيط المواسم الـ23 السابقة لكل خلية.</li><li>NDVI الشتوي هو فرق عن وسيط الخلية في المواسم الـ23 السابقة؛ وهو مؤشر اخضرار وليس غلة محصول.</li><li>بيانات CHIRPS اليومية RNL توزع المجاميع الخماسية زمنياً باستخدام ERA5؛ لا ينبغي تفسير تواريخ الأيام كقياسات مطر مستقلة.</li><li>المقارنة وصفية ولا تثبت أن نقص المطر سبب تغير NDVI أو خسارة إنتاجية.</li></ul></section>
</main><script>
const DATA_URL='assets/syria_2007_08_vs_2024_25_grid.geojson';let geo;const center=[35.1,38.5];
const m07=L.map('map07').setView(center,6),m24=L.map('map24').setView(center,6);[m07,m24].forEach(m=>L.tileLayer('https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}{r}.png',{attribution:'© OpenStreetMap © CARTO',maxZoom:18}).addTo(m));
function color(v,metric){if(v===null||v===undefined||!Number.isFinite(v))return '#89949b';if(metric==='joint')return v?'#d73027':'#2c7fb8';if(metric==='rain'){if(v< -50)return '#8c2d04';if(v< -30)return '#d94801';if(v< -10)return '#fdae6b';if(v<0)return '#fee6ce';if(v<20)return '#deebf7';if(v<50)return '#9ecae1';return '#3182bd'}if(v<-.15)return '#8c2d04';if(v<-.05)return '#d94801';if(v<-.02)return '#fdae6b';if(v<0)return '#fee6ce';if(v<.02)return '#deebf7';if(v<.05)return '#9ecae1';return '#3182bd'}
function val(p,season,metric){return metric==='rain'?p['rain_'+season]:metric==='ndvi'?p['ndvi_'+season]:p['joint_'+season]}
function popup(p,season){return '<b>الخلية '+p.cell_id+'</b><br>شذوذ المطر: '+(p['rain_'+season]??'لا بيانات')+'%<br>فرق NDVI: '+(p['ndvi_'+season]??'لا بيانات')+'<br>انخفاض مشترك: '+(p['joint_'+season]?'نعم':'لا')}
let layers=[];function draw(){layers.forEach(x=>x.remove());layers=[];let metric=document.getElementById('metric').value;[['0708',m07],['2425',m24]].forEach(([s,m])=>{let layer=L.geoJSON(geo,{pointToLayer:(f,ll)=>L.circleMarker(ll,{radius:3.1,weight:.25,color:'#202b33',fillColor:color(val(f.properties,s,metric),metric),fillOpacity:.85}),onEachFeature:(f,l)=>l.bindPopup(popup(f.properties,s))}).addTo(m);layers.push(layer)});let items=metric==='joint'?[['#d73027','انخفاض مشترك'],['#2c7fb8','ليس انخفاضاً مشتركاً']]:metric==='rain'?[['#8c2d04','أقل من −50%'],['#d94801','−50 إلى −30%'],['#fdae6b','−30 إلى −10%'],['#fee6ce','−10 إلى 0%'],['#deebf7','0 إلى +20%'],['#9ecae1','+20 إلى +50%'],['#3182bd','أعلى من +50%']]:[['#8c2d04','أقل من −0.15'],['#d94801','−0.15 إلى −0.05'],['#fdae6b','−0.05 إلى −0.02'],['#fee6ce','−0.02 إلى 0'],['#deebf7','0 إلى +0.02'],['#9ecae1','+0.02 إلى +0.05'],['#3182bd','أعلى من +0.05']];document.getElementById('legend').innerHTML=items.map(x=>'<span><i class="dot" style="background:'+x[0]+'"></i>'+x[1]+'</span>').join('');}
function stats(){const vals=__SUMMARY__;document.getElementById('stats').innerHTML=vals.map(x=>'<div class="stat"><div class="muted">'+x.season+'</div><div>وسيط شذوذ المطر</div><div class="value">'+x.rain_median_anomaly_pct+'%</div><div>الخلايا ذات انخفاض مشترك: '+x.joint_pct_all_cells+'%</div><div>وسيط فرق NDVI: '+x.ndvi_median_delta+'</div></div>').join('')}
document.getElementById('metric').addEventListener('change',draw);fetch(DATA_URL).then(r=>r.json()).then(x=>{geo=x;draw();stats()}).catch(e=>{document.getElementById('stats').textContent='تعذر تحميل بيانات الخريطة: '+e});
</script></body></html>'''.replace('__SUMMARY__',json.dumps(summ,ensure_ascii=False))
Path('web/drought-season-comparison.html').write_text(html,encoding='utf-8')
# Arabic report
lines=['# مقارنة موسمي 2007–2008 و2024–2025 على الشبكة الوطنية السورية','', 'استخدمت المقارنة 7,428 خلية شبكية في الموسمين، مع baseline مستقل لكل خلية مبني على وسيط المواسم الـ23 السابقة.','', '## ملخص المؤشرات']
for x in summ:
 lines += ['',f"### {x['season']}",f"- وسيط شذوذ المطر: {x['rain_median_anomaly_pct']}%.",f"- خلايا المطر دون خط الأساس: {x['rain_below_pct']}%.",f"- عدد خلايا NDVI الصالحة: {x['ndvi_valid']}.",f"- وسيط فرق NDVI الشتوي: {x['ndvi_median_delta']}.",f"- خلايا NDVI دون خط الأساس: {x['ndvi_below_pct']}%.",f"- الخلايا ذات الانخفاض المشترك: {x['joint_cells']} ({x['joint_pct_all_cells']}% من خلايا الشبكة)."]
lines += ['', '## القيود','- CHIRPS daily RNL يستخدم ERA5 لإعادة توزيع المجاميع الخماسية زمنياً؛ استخدمت هنا المجاميع الموسمية/شذوذها.','- NDVI مؤشر اخضرار لا يقيس الغلة أو الخسارة الزراعية.','- النتائج لا تثبت السببية بين المطر وNDVI، كما أن مراكز الخلايا ليست حدود حقول.','- الخريطة تعرض نقاط الشبكة، ولا تعني أن كل نقطة تمثل تجمعاً سكانياً أو مزرعة.','']
Path('outputs/reports/Syria_2007_08_vs_2024_25_Comparison_AR.md').write_text('\n'.join(lines),encoding='utf-8')
print('DONE',len(records),'features','GEOJSON_BYTES',(assets/'syria_2007_08_vs_2024_25_grid.geojson').stat().st_size)
print(summary.to_string(index=False))
