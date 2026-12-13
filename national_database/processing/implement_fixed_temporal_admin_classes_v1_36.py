import pathlib,shutil,subprocess
root=pathlib.Path(r"C:\Users\fahad\AppData\Local\Temp\sfs_chirps3_pentad_validation\esa_cci_soil_moisture_syria_national_2001_2024\national_database_v0_1")
api=root/"api_v1"; server=api/"server.py"; html=api/"index.html"
for p in (server,html):
 b=p.with_name(p.name+".pre_v1_36.bak")
 if not b.exists(): shutil.copy2(p,b)
s=server.read_text(encoding="utf-8")
old='''                values=[float(f["properties"]["value"]) for f in features if f["properties"]["value"] is not None]
                data={"type":"FeatureCollection","features":features,"level":level,"component":component,"month":month,
                      "unit":"mm/month","unit_count":len(features),"valid_units":len(values),"missing_units":len(features)-len(values),
                      "min":min(values) if values else None,"max":max(values) if values else None,
                      "classification":"quantile (computed by client from the returned administrative values)",
                      "source":"WaPOR v3 L2 monthly derivatives; platform.wapor_admin_monthly_stats"}'''
new='''                values=[float(f["properties"]["value"]) for f in features if f["properties"]["value"] is not None]
                reference=query(f"""SELECT json_build_object(
                    'min',min(area_weighted_mean_mm_month),
                    'breaks',to_json(percentile_cont(ARRAY[0.2,0.4,0.6,0.8]) WITHIN GROUP (ORDER BY area_weighted_mean_mm_month)),
                    'max',max(area_weighted_mean_mm_month),'count',count(*),
                    'period_start','2018-01','period_end','2024-12'
                ) FROM platform.wapor_admin_monthly_stats
                WHERE source_version_id=6 AND admin_level='{level}' AND component='{component}'""")[0]
                data={"type":"FeatureCollection","features":features,"level":level,"component":component,"month":month,
                      "unit":"mm/month","unit_count":len(features),"valid_units":len(values),"missing_units":len(features)-len(values),
                      "min":min(values) if values else None,"max":max(values) if values else None,
                      "temporal_reference":reference,
                      "classification":"fixed temporal quantiles (2018-2024) or current-month quantiles; selected by UI",
                      "source":"WaPOR v3 L2 monthly derivatives; platform.wapor_admin_monthly_stats"}'''
assert old in s
s=s.replace(old,new,1)
compile(s,str(server),"exec");server.write_text(s,encoding="utf-8")
h=html.read_text(encoding="utf-8")
old='''<label style="display:flex;align-items:center;gap:8px;margin:8px 0 5px;color:#365464;font-size:11px"><input id="waporAdminChoroplethToggle" type="checkbox" checked style="width:16px;min-height:16px;margin:0"> تلوين المحافظات / المناطق / النواحي على الخريطة</label>
<div class="legend"'''
new='''<label style="display:flex;align-items:center;gap:8px;margin:8px 0 5px;color:#365464;font-size:11px"><input id="waporAdminChoroplethToggle" type="checkbox" checked style="width:16px;min-height:16px;margin:0"> تلوين المحافظات / المناطق / النواحي على الخريطة</label>
<div class="field" style="margin:7px 0"><label for="waporAdminClassMode">نمط تصنيف الألوان</label><select id="waporAdminClassMode"><option value="temporal">ثابت عبر 2018–2024 (للمستوى المختار)</option><option value="monthly">نسبي للشهر الحالي</option></select></div>
<div class="legend"'''
assert old in h;h=h.replace(old,new,1)
old='''  const colors=['#fff7bc','#fec44f','#fe9929','#ec7014','#993404'];
  const quantile=p=>{if(!vals.length)return 0;const pos=(vals.length-1)*p,lo=Math.floor(pos),hi=Math.ceil(pos);return vals[lo]+(vals[hi]-vals[lo])*(pos-lo);};
  const min=vals.length?vals[0]:0,max=vals.length?vals[vals.length-1]:0;
  let thresholds=[.2,.4,.6,.8].map(quantile).filter((v,i,a)=>v>min&&v<max&&(!i||v>a[i-1]));
  const colorExpr=['step',['to-number',['get','value'], -999999],colors[0]];
  thresholds.forEach((v,i)=>colorExpr.push(v,colors[Math.min(i+1,colors.length-1)]));'''
new='''  const colors=['#fff7bc','#fec44f','#fe9929','#ec7014','#993404'];
  const quantile=p=>{if(!vals.length)return 0;const pos=(vals.length-1)*p,lo=Math.floor(pos),hi=Math.ceil(pos);return vals[lo]+(vals[hi]-vals[lo])*(pos-lo);};
  const mode=$('waporAdminClassMode').value,ref=d.temporal_reference||{};
  const min=mode==='temporal'&&Number.isFinite(Number(ref.min))?Number(ref.min):(vals.length?vals[0]:0);
  const max=mode==='temporal'&&Number.isFinite(Number(ref.max))?Number(ref.max):(vals.length?vals[vals.length-1]:0);
  const rawThresholds=mode==='temporal'&&Array.isArray(ref.breaks)?ref.breaks.map(Number):[.2,.4,.6,.8].map(quantile);
  const thresholds=[...new Set(rawThresholds.filter(v=>Number.isFinite(v)&&v>min&&v<max))].sort((a,b)=>a-b);
  const colorExpr=['step',['to-number',['get','value'], -999999],colors[0]];
  thresholds.forEach((v,i)=>colorExpr.push(v,colors[Math.min(i+1,colors.length-1)]));'''
assert old in h;h=h.replace(old,new,1)
old="  $('waporAdminChoroplethMeta').textContent=d.valid_units+' من '+d.unit_count+' وحدات ذات قيم صالحة | '+d.missing_units+' دون قيمة | '+level+' | '+component+' | '+month+' | فئات كمية تُعاد معايرتها حسب الشهر والمستوى؛ لا تُقارن الألوان مباشرةً بين أشهر أو مستويات مختلفة.';"
new="  $('waporAdminChoroplethMeta').textContent=d.valid_units+' من '+d.unit_count+' وحدات ذات قيم صالحة | '+d.missing_units+' دون قيمة | '+level+' | '+component+' | '+month+' | '+(mode==='temporal'?'حدود ثابتة محسوبة من كامل 2018–2024 لهذا المستوى والمكون؛ الألوان قابلة للمقارنة زمنياً ضمن المستوى.':'فئات كمية للشهر الحالي؛ الألوان نسبية ولا تقارن مباشرةً بين الأشهر.');"
assert old in h;h=h.replace(old,new,1)
old="$('waporAdminChoroplethToggle').addEventListener('change',()=>{if(map&&map.getLayer('wapor-admin-fill')){const v=$('waporAdminChoroplethToggle').checked?'visible':'none';map.setLayoutProperty('wapor-admin-fill','visibility',v);map.setLayoutProperty('wapor-admin-line','visibility',v);}});"
new=old+"$('waporAdminClassMode').addEventListener('change',()=>{if(map&&map.getLayer('wapor-admin-fill'))loadWaporAdminChoropleth();});"
assert old in h;h=h.replace(old,new,1)
html.write_text(h,encoding="utf-8")
# version notes
for p,addition in [
(api/"README.md","\n## v1.36 — Fixed temporal choropleth classes\n\nThe administrative choropleth now defaults to fixed component × administrative-level quantile thresholds computed from the full 84-month 2018–2024 record. This keeps colours comparable across months within the selected administrative level. A second mode retains current-month quantiles for relative spatial ranking. Levels have separate reference distributions, so fixed-mode colours are not directly comparable between ADM1, ADM2, and ADM3.\n"),
(root/"reports"/"WAPOR_ADMIN_CHOROPLETH_QA_v1_35.md","\n## v1.36 — Temporal comparability improvement\n\nAdded a fixed-temporal classification mode. For each component and selected administrative level, thresholds are calculated from all 84 monthly observations (2018–2024) and remain constant as the month changes. Current-month quantile mode remains available for relative spatial ranking. Fixed classes are comparable across months within the same level/component, but not across different administrative levels or components.\n"),
(root/"reports"/"WAPOR_V3_SYRIA_DEKADAL_MONTHLY_ARCHIVE_QA_v1_30.md","\n## v1.36 — Fixed temporal colour thresholds (2026-12-13)\n\nAdded stable quantile thresholds derived from the full 84-month 2018–2024 zonal-statistics distribution for each WaPOR component and administrative level. This allows month-to-month visual comparison without recalculating the colour breaks. The UI also retains current-month quantiles for within-month relative ranking. Thresholds remain level- and component-specific.\n")
]:
 t=p.read_text(encoding="utf-8")
 if "v1.36" not in t: p.write_text(t+addition,encoding="utf-8")
print("V1_36_PATCHED")
