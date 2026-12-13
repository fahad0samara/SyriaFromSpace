from pathlib import Path
import shutil, hashlib, subprocess, json, re
base=Path(r"C:\Users\fahad\AppData\Local\Temp\sfs_chirps3_pentad_validation\esa_cci_soil_moisture_syria_national_2001_2024\national_database_v0_1")
server=base/"api_v1"/"server.py"
ui=base/"api_v1"/"index.html"
bak_s=server.with_suffix(".py.pre_v1_39.bak")
bak_u=ui.with_suffix(".html.pre_v1_39.bak")
if not bak_s.exists(): shutil.copy2(server,bak_s)
if not bak_u.exists(): shutil.copy2(ui,bak_u)
s=server.read_text(encoding="utf-8")
needle='''            if path=="/api/wapor/admin-series":'''
route='''            if path=="/api/wapor/national-anomaly-area":
                component=q.get("component",["AETI"])[0].upper()
                if component not in WAPOR_COMPONENTS: raise ValueError("component must be AETI, E, I, or T")
                sql=f"""WITH current_data AS (
                    SELECT admin_code,month,area_weighted_mean_mm_month AS current_value,
                           valid_area_km2,coverage_pct
                    FROM platform.wapor_admin_monthly_stats
                    WHERE source_version_id=6 AND admin_level='ADM3' AND component='{component}'
                ), reference AS (
                    SELECT c.admin_code,c.month,count(b.*) AS baseline_n,
                           avg(b.area_weighted_mean_mm_month) AS baseline_mean
                    FROM current_data c
                    JOIN platform.wapor_admin_monthly_stats b
                      ON b.source_version_id=6 AND b.admin_level='ADM3' AND b.component='{component}'
                     AND b.admin_code=c.admin_code
                     AND extract(month FROM b.month)=extract(month FROM c.month)
                     AND extract(year FROM b.month)<>extract(year FROM c.month)
                    GROUP BY c.admin_code,c.month
                ), classified AS (
                    SELECT c.month,c.valid_area_km2,c.coverage_pct,
                           c.current_value-r.baseline_mean AS anomaly
                    FROM current_data c JOIN reference r USING(admin_code,month)
                    WHERE r.baseline_n=6
                ), monthly AS (
                    SELECT month,count(*) AS unit_count,sum(valid_area_km2) AS classified_area_km2,
                           sum(valid_area_km2) FILTER(WHERE anomaly < -0.000001) AS below_area_km2,
                           sum(valid_area_km2) FILTER(WHERE anomaly > 0.000001) AS above_area_km2,
                           sum(valid_area_km2) FILTER(WHERE abs(anomaly)<=0.000001) AS near_normal_area_km2,
                           avg(coverage_pct) AS mean_unit_coverage_pct
                    FROM classified GROUP BY month
                )
                SELECT coalesce(json_agg(json_build_object(
                    'month',to_char(month,'YYYY-MM'),'unit_count',unit_count,
                    'classified_area_km2',classified_area_km2,
                    'below_area_km2',coalesce(below_area_km2,0),
                    'above_area_km2',coalesce(above_area_km2,0),
                    'near_normal_area_km2',coalesce(near_normal_area_km2,0),
                    'below_pct',100*coalesce(below_area_km2,0)/nullif(classified_area_km2,0),
                    'above_pct',100*coalesce(above_area_km2,0)/nullif(classified_area_km2,0),
                    'near_normal_pct',100*coalesce(near_normal_area_km2,0)/nullif(classified_area_km2,0),
                    'mean_unit_coverage_pct',mean_unit_coverage_pct
                ) ORDER BY month),'[]'::json)
                FROM monthly"""
                rows=query(sql)
                if len(rows)!=84: raise RuntimeError(f"Expected 84 monthly summaries, got {len(rows)}")
                data={"component":component,"period":["2018-01","2024-12"],"count":len(rows),
                      "classification_level":"ADM3","rows":rows,
                      "method":"area of ADM3 units classified by the sign of each unit's leave-one-year-out same-calendar-month anomaly; weighted by valid_area_km2",
                      "caution":"This is the area of administrative units whose zonal mean is below/above its reference, not the fraction of individual raster pixels below/above reference."}
            elif path=="/api/wapor/admin-series":'''
if needle not in s: raise SystemExit("SERVER_ROUTE_ANCHOR_MISSING")
s=s.replace(needle,route,1)
server.write_text(s,encoding="utf-8")
h=server.read_bytes(); sh=hashlib.sha256(h).hexdigest()
t=ui.read_text(encoding="utf-8")
mark='''<button id="waporAdminAnomalyExport" class="secondary-action" type="button" style="display:none;margin-top:8px">تصدير شذوذ الوحدات الإدارية CSV</button>'''
panel=mark+'''
<div id="waporNationalAnomalyAreaPanel" style="display:none;margin-top:12px;padding:10px;border:1px solid #dce5e9;border-radius:8px;background:#f8fafb">
 <div class="legend-head"><strong style="font-size:11px;color:#244454">المساحة الإدارية تحت / فوق المرجع التاريخي</strong><span id="waporNationalAnomalyAreaMonth">—</span></div>
 <div class="grid2" style="margin:8px 0">
  <div class="admin-summary"><strong id="waporAreaBelowPct">—</strong><br><span>مساحة وحدات دون المرجع</span><br><small id="waporAreaBelowKm2">—</small></div>
  <div class="admin-summary"><strong id="waporAreaAbovePct">—</strong><br><span>مساحة وحدات فوق المرجع</span><br><small id="waporAreaAboveKm2">—</small></div>
 </div>
 <div class="chartbox" style="height:185px"><canvas id="waporNationalAnomalyAreaChart"></canvas></div>
 <div id="waporNationalAnomalyAreaMeta" class="data-provenance">المساحة محسوبة من وحدات ADM3 الموزونة بمساحة الدعم الصالح؛ لا تمثل نسبة خلايا البكسل الشاذة.</div>
 <button id="waporNationalAnomalyAreaExport" class="secondary-action" type="button">تصدير الملخص الوطني CSV</button>
</div>'''
if mark not in t: raise SystemExit("UI_PANEL_ANCHOR_MISSING")
t=t.replace(mark,panel,1)
fn='''let waporNationalAreaChart=null, waporNationalAreaRows=[], waporNationalAreaComponent="";
async function loadWaporNationalAnomalyArea(){
 const component=$('aetiComponent').value,month=$('aetiScene').value;
 if($('aetiFrequency').value!=='monthly'||!month||$('waporAdminMapMetric').value!=='anomaly'){
  $('waporNationalAnomalyAreaPanel').style.display='none';return;
 }
 try{
  const d=await get('/api/wapor/national-anomaly-area?component='+encodeURIComponent(component));
  waporNationalAreaRows=d.rows||[];waporNationalAreaComponent=component;
  if(waporNationalAreaRows.length!==84)throw new Error('السلسلة الوطنية لا تحتوي 84 شهراً');
  $('waporNationalAnomalyAreaPanel').style.display='block';
  const labels=waporNationalAreaRows.map(x=>x.month), selected=waporNationalAreaRows.find(x=>x.month===month);
  if(!selected)throw new Error('الشهر المختار غير موجود في الملخص');
  $('waporNationalAnomalyAreaMonth').textContent=month;
  $('waporAreaBelowPct').textContent=Number(selected.below_pct).toFixed(1)+'%';
  $('waporAreaBelowKm2').textContent=Number(selected.below_area_km2).toLocaleString('en',{maximumFractionDigits:1})+' km²';
  $('waporAreaAbovePct').textContent=Number(selected.above_pct).toFixed(1)+'%';
  $('waporAreaAboveKm2').textContent=Number(selected.above_area_km2).toLocaleString('en',{maximumFractionDigits:1})+' km²';
  if(waporNationalAreaChart)waporNationalAreaChart.destroy();
  waporNationalAreaChart=new Chart($('waporNationalAnomalyAreaChart'),{type:'line',data:{labels,datasets:[
   {label:'دون المرجع (%)',data:waporNationalAreaRows.map(x=>x.below_pct),borderColor:'#b2182b',pointRadius:labels.map(x=>x===month?4:0),pointHoverRadius:4,borderWidth:1.8,tension:.2},
   {label:'فوق المرجع (%)',data:waporNationalAreaRows.map(x=>x.above_pct),borderColor:'#2166ac',pointRadius:labels.map(x=>x===month?4:0),pointHoverRadius:4,borderWidth:1.8,tension:.2}
  ]},options:{responsive:true,maintainAspectRatio:false,interaction:{mode:'index',intersect:false},plugins:{legend:{labels:{color:'#365464',font:{size:10}}}},scales:{x:{ticks:{color:'#647987',maxTicksLimit:7},grid:{display:false}},y:{min:0,max:100,ticks:{color:'#647987',callback:v=>v+'%'},grid:{color:'rgba(100,121,135,.15)'}}}}});
  $('waporNationalAnomalyAreaMeta').textContent='84 شهراً | '+selected.unit_count+' ناحية | مساحة مصنفة '+Number(selected.classified_area_km2).toLocaleString('en',{maximumFractionDigits:1})+' كم² | متوسط تغطية الوحدة '+Number(selected.mean_unit_coverage_pct).toFixed(2)+'%. التصنيف حسب متوسط الناحية، وليس بكسلات الرستر.';
 }catch(e){$('waporNationalAnomalyAreaPanel').style.display='block';$('waporNationalAnomalyAreaMeta').textContent='تعذر تحميل الملخص الوطني: '+e.message;console.error(e);}
}
function exportWaporNationalAnomalyAreaCsv(){
 if(!waporNationalAreaRows.length)return;
 const cols=['month','unit_count','classified_area_km2','below_area_km2','below_pct','above_area_km2','above_pct','near_normal_area_km2','near_normal_pct','mean_unit_coverage_pct'];
 const csv='\\uFEFF'+[cols.join(','),...waporNationalAreaRows.map(r=>cols.map(k=>'"'+String(r[k]??'').replaceAll('"','""')+'"').join(','))].join('\\r\\n');
 downloadFile('Syria_WaPOR_'+waporNationalAreaComponent+'_national_anomaly_area_2018_2024.csv',csv,'text/csv;charset=utf-8');
}
'''
wire='''function wire(){'''
if wire not in t: raise SystemExit("UI_FUNCTION_ANCHOR_MISSING")
t=t.replace(wire,fn+wire,1)
t=t.replace("$('waporAdminAnomalyExport').addEventListener('click',exportWaporAdminAnomalyCsv);","$('waporAdminAnomalyExport').addEventListener('click',exportWaporAdminAnomalyCsv);$('waporNationalAnomalyAreaExport').addEventListener('click',exportWaporNationalAnomalyAreaCsv);",1)
t=t.replace("if(monthly)await loadWaporAdminChoropleth();else await loadWaporAdminChoropleth();","if(monthly){await loadWaporAdminChoropleth();await loadWaporNationalAnomalyArea();}else{await loadWaporAdminChoropleth();$('waporNationalAnomalyAreaPanel').style.display='none';}",1)
t=t.replace("$('waporAdminMapMetric').addEventListener('change',()=>{if(map&&map.getLayer('wapor-admin-fill'))loadWaporAdminChoropleth();});","$('waporAdminMapMetric').addEventListener('change',()=>{if(map&&map.getLayer('wapor-admin-fill')){loadWaporAdminChoropleth();loadWaporNationalAnomalyArea();}});",1)
ui.write_text(t,encoding="utf-8")
print("PATCH_OK",len(s),len(t),"server_sha256",sh,"ui_sha256",hashlib.sha256(ui.read_bytes()).hexdigest())
