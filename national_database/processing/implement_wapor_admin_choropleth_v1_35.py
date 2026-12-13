import pathlib,shutil,re,sys
root=pathlib.Path(r"C:\Users\fahad\AppData\Local\Temp\sfs_chirps3_pentad_validation\esa_cci_soil_moisture_syria_national_2001_2024\national_database_v0_1")
api=root/"api_v1"; server=api/"server.py"; html=api/"index.html"
for p in (server,html):
 b=p.with_name(p.name+".pre_v1_35.bak")
 if not b.exists(): shutil.copy2(p,b)
s=server.read_text(encoding="utf-8")
marker='            elif path=="/api/wapor/monthly/series":'
assert marker in s and '/api/wapor/admin-choropleth' not in s
route='''            elif path=="/api/wapor/admin-choropleth":
                level=q.get("level",["ADM1"])[0]
                component=q.get("component",["AETI"])[0].upper()
                month=q.get("month",[""])[0]
                if level not in ("ADM1","ADM2","ADM3"): raise ValueError("Level must be ADM1, ADM2, or ADM3")
                if component not in WAPOR_COMPONENTS: raise ValueError("component must be AETI, E, I, or T")
                if not re.fullmatch(r"2018-(0[1-9]|1[0-2])|2019-(0[1-9]|1[0-2])|202[0-4]-(0[1-9]|1[0-2])",month):
                    raise ValueError("WaPOR monthly choropleth supports 2018-01 through 2024-12")
                digit=level[-1]
                code_col=f"adm{digit}_pcode"
                name_col=f"adm{digit}_name"
                parent_col="adm1_pcode" if level=="ADM2" else ("adm2_pcode" if level=="ADM3" else "adm0_pcode")
                parent_expr=f"a.{parent_col}" if level!="ADM1" else "NULL::text"
                sql=f"""SELECT coalesce(json_agg(json_build_object(
                    'type','Feature',
                    'geometry',ST_AsGeoJSON(a.geom_valid)::json,
                    'properties',json_build_object(
                        'code',a.{code_col},'name',a.{name_col},'parent_code',{parent_expr},
                        'value',s.area_weighted_mean_mm_month,'unit',coalesce(s.unit,'mm/month'),
                        'coverage_pct',s.coverage_pct,'valid_area_km2',s.valid_area_km2,
                        'admin_area_km2',s.admin_area_km2,'fractional_pixel_equivalents',s.fractional_pixel_equivalents,
                        'component','{component}','month','{month}'
                    )
                ) ORDER BY a.{code_col}),'[]'::json)
                FROM admin_ref.syria_adm{digit} a
                LEFT JOIN platform.wapor_admin_monthly_stats s
                  ON s.admin_level='{level}' AND s.admin_code=a.{code_col}
                 AND s.source_version_id=6 AND s.component='{component}' AND s.month='{month}-01'::date
                WHERE a.geom_valid IS NOT NULL"""
                features=query(sql)
                values=[float(f["properties"]["value"]) for f in features if f["properties"]["value"] is not None]
                data={"type":"FeatureCollection","features":features,"level":level,"component":component,"month":month,
                      "unit":"mm/month","unit_count":len(features),"valid_units":len(values),"missing_units":len(features)-len(values),
                      "min":min(values) if values else None,"max":max(values) if values else None,
                      "classification":"quantile (computed by client from the returned administrative values)",
                      "source":"WaPOR v3 L2 monthly derivatives; platform.wapor_admin_monthly_stats"}
'''
s=s.replace(marker,route+marker,1)
compile(s,str(server),"exec")
server.write_text(s,encoding="utf-8")
h=html.read_text(encoding="utf-8")
marker='<div class="legend-head"><span id="aetiLegendTitle">'
assert marker in h and 'waporAdminChoroplethPanel' not in h
panel='''<div id="waporAdminChoroplethPanel" style="display:none;margin-top:12px;padding:10px;border:1px solid #dce5e9;background:#f8fafb">
<div class="legend-head"><strong style="font-size:11px;color:#244454">التدرج المكاني حسب الوحدات الإدارية</strong><span style="font-size:9px">WaPOR · mm/month</span></div>
<label style="display:flex;align-items:center;gap:8px;margin:8px 0 5px;color:#365464;font-size:11px"><input id="waporAdminChoroplethToggle" type="checkbox" checked style="width:16px;min-height:16px;margin:0"> تلوين المحافظات / المناطق / النواحي على الخريطة</label>
<div class="legend" style="gap:2px"><i style="background:#fff7bc"></i><i style="background:#fec44f"></i><i style="background:#fe9929"></i><i style="background:#ec7014"></i><i style="background:#993404"></i></div>
<div class="legend-labels"><span id="waporAdminChoroplethMin">—</span><span id="waporAdminChoroplethMax">—</span></div>
<div id="waporAdminChoroplethMeta" class="data-provenance" aria-live="polite">يُلوّن كل مضلع وفق متوسط WaPOR الشهري الموزون بمساحة التقاطع؛ الفئات محسوبة كمياً ضمن المستوى المختار.</div>
</div>
'''
h=h.replace(marker,panel+marker,1)
assert 'let waporAdminMapEventsBound=false;' not in h
# add state alongside chart declarations
state_marker='let waporChart=null,waporAdminChart=null;'
if state_marker not in h:
 print("STATE_MARKER_NOT_FOUND")
else:
 h=h.replace(state_marker,state_marker+"\nlet waporAdminMapEventsBound=false;",1)
# function before export
marker='function exportWaporAdminSeriesCsv(){'
assert marker in h and 'async function loadWaporAdminChoropleth()' not in h
fn='''async function loadWaporAdminChoropleth(){
 const panel=$('waporAdminChoroplethPanel');
 const toggle=$('waporAdminChoroplethToggle');
 if($('aetiFrequency').value!=='monthly'||!$('aetiScene').value){
  panel.style.display='none';
  if(map){if(map.getLayer('wapor-admin-fill'))map.removeLayer('wapor-admin-fill');if(map.getLayer('wapor-admin-line'))map.removeLayer('wapor-admin-line');if(map.getSource('wapor-admin-choropleth'))map.removeSource('wapor-admin-choropleth');}
  return;
 }
 panel.style.display='block';
 const level=$('adminLevel').value,component=$('aetiComponent').value,month=$('aetiScene').value;
 try{
  const d=await get('/api/wapor/admin-choropleth?level='+encodeURIComponent(level)+'&component='+encodeURIComponent(component)+'&month='+encodeURIComponent(month));
  const features=d.features||[],vals=features.map(f=>f.properties.value).filter(v=>v!==null&&Number.isFinite(Number(v))).map(Number).sort((a,b)=>a-b);
  if(map.getLayer('wapor-admin-fill'))map.removeLayer('wapor-admin-fill');
  if(map.getLayer('wapor-admin-line'))map.removeLayer('wapor-admin-line');
  if(map.getSource('wapor-admin-choropleth'))map.removeSource('wapor-admin-choropleth');
  map.addSource('wapor-admin-choropleth',{type:'geojson',data:d});
  const colors=['#fff7bc','#fec44f','#fe9929','#ec7014','#993404'];
  const quantile=p=>{if(!vals.length)return 0;const pos=(vals.length-1)*p,lo=Math.floor(pos),hi=Math.ceil(pos);return vals[lo]+(vals[hi]-vals[lo])*(pos-lo);};
  const min=vals.length?vals[0]:0,max=vals.length?vals[vals.length-1]:0;
  let thresholds=[.2,.4,.6,.8].map(quantile).filter((v,i,a)=>v>min&&v<max&&(!i||v>a[i-1]));
  const colorExpr=['step',['to-number',['get','value'], -999999],colors[0]];
  thresholds.forEach((v,i)=>colorExpr.push(v,colors[Math.min(i+1,colors.length-1)]));
  map.addLayer({id:'wapor-admin-fill',type:'fill',source:'wapor-admin-choropleth',paint:{'fill-color':['case',['==',['get','value'],null],'#d9e0e4',colorExpr],'fill-opacity':0.64,'fill-outline-color':'#ffffff'}});
  map.addLayer({id:'wapor-admin-line',type:'line',source:'wapor-admin-choropleth',paint:{'line-color':'#ffffff','line-width':0.65,'line-opacity':0.78}});
  if(map.getLayer('national-admin-lines'))map.moveLayer('national-admin-lines');
  if(map.getLayer('admin-outline'))map.moveLayer('admin-outline');
  if(!waporAdminMapEventsBound){
   map.on('click','wapor-admin-fill',e=>{
    const f=e.features&&e.features[0];if(!f)return;const p=f.properties||{};
    const value=p.value===null||p.value===undefined?'لا توجد قيمة':Number(p.value).toFixed(2)+' mm/month';
    const coverage=p.coverage_pct===null||p.coverage_pct===undefined?'غير متاح':Number(p.coverage_pct).toFixed(2)+'%';
    new maplibregl.Popup({closeButton:true,closeOnClick:true,maxWidth:'260px'}).setLngLat(e.lngLat).setHTML('<div style="font-family:Tahoma,Arial;direction:rtl;text-align:right"><strong>'+String(p.name||p.code).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]))+'</strong><div>'+component+' · '+month+'</div><div style="font-size:16px;font-weight:700">'+value+'</div><div>التغطية المكانية: '+coverage+'</div><div style="font-size:10px;color:#647987">متوسط موزون بمساحة التقاطع</div></div>').addTo(map);
   });
   map.on('mouseenter','wapor-admin-fill',()=>map.getCanvas().style.cursor='pointer');
   map.on('mouseleave','wapor-admin-fill',()=>map.getCanvas().style.cursor='');
   waporAdminMapEventsBound=true;
  }
  map.setLayoutProperty('wapor-admin-fill','visibility',toggle.checked?'visible':'none');
  map.setLayoutProperty('wapor-admin-line','visibility',toggle.checked?'visible':'none');
  $('waporAdminChoroplethMin').textContent=vals.length?min.toFixed(2)+' mm/month':'—';
  $('waporAdminChoroplethMax').textContent=vals.length?max.toFixed(2)+' mm/month':'—';
  $('waporAdminChoroplethMeta').textContent=d.valid_units+' من '+d.unit_count+' وحدات ذات قيم صالحة | '+d.missing_units+' دون قيمة | '+level+' | '+component+' | '+month+' | فئات كمية ضمن المستوى الإداري.';
 }catch(e){$('waporAdminChoroplethMeta').textContent='تعذر تحميل التدرج الإداري: '+e.message;}
}
'''
h=h.replace(marker,fn+marker,1)
# call after raster is on map in showAetiScene
marker="  if(map.getLayer('admin-outline'))map.moveLayer('admin-outline');\n  const b=info.bounds;"
assert marker in h
h=h.replace(marker,"  if(map.getLayer('admin-outline'))map.moveLayer('admin-outline');\n  if(monthly)await loadWaporAdminChoropleth();else await loadWaporAdminChoropleth();\n  const b=info.bounds;",1)
# hide choropleth when hiding WaPOR raster
marker="function hideAetiScene(){if(map&&map.getLayer('wapor-aeti-raster'))"
assert marker in h
h=h.replace(marker,"function hideAetiScene(){if(map){if(map.getLayer('wapor-admin-fill'))map.removeLayer('wapor-admin-fill');if(map.getLayer('wapor-admin-line'))map.removeLayer('wapor-admin-line');if(map.getSource('wapor-admin-choropleth'))map.removeSource('wapor-admin-choropleth');}if(map&&map.getLayer('wapor-aeti-raster'))",1)
# wire toggle
marker="$('waporAdminSeriesExport').addEventListener('click',exportWaporAdminSeriesCsv);"
assert marker in h
h=h.replace(marker,marker+"$('waporAdminChoroplethToggle').addEventListener('change',()=>{if(map&&map.getLayer('wapor-admin-fill')){const v=$('waporAdminChoroplethToggle').checked?'visible':'none';map.setLayoutProperty('wapor-admin-fill','visibility',v);map.setLayoutProperty('wapor-admin-line','visibility',v);}});",1)
# update after admin-level change, only exact current listener segment
marker="await loadWaporAdminSeries();}catch(e){$('adminStats').textContent=e.message;}});$('adminUnit').addEventListener"
assert marker in h
h=h.replace(marker,"await loadWaporAdminSeries();if($('aetiFrequency').value==='monthly'&&$('aetiScene').value)await loadWaporAdminChoropleth();}catch(e){$('adminStats').textContent=e.message;}});$('adminUnit').addEventListener",1)
compile(h,str(html),"exec") if False else None
html.write_text(h,encoding="utf-8")
print("PATCHED",server,html,"bytes",server.stat().st_size,html.stat().st_size)
