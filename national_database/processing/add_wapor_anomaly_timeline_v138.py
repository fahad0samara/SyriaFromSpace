import pathlib,shutil,subprocess
root=pathlib.Path(r"C:\Users\fahad\AppData\Local\Temp\sfs_chirps3_pentad_validation\esa_cci_soil_moisture_syria_national_2001_2024\national_database_v0_1")
p=root/"api_v1"/"index.html";h=p.read_text(encoding="utf-8")
b=p.with_name(p.name+".pre_v1_38.bak")
if not b.exists():shutil.copy2(p,b)
old='<div class="field"><label for="aetiScene">تاريخ المشهد</label><select id="aetiScene"><option value="">جارٍ تحميل المشاهد...</option></select></div></div><div class="grid2"><button id="aetiApply"'
new='''<div class="field"><label for="aetiScene">تاريخ المشهد</label><select id="aetiScene"><option value="">جارٍ تحميل المشاهد...</option></select></div></div>
<div id="waporTimelinePanel" style="display:none;margin:8px 0 10px;padding:8px 10px;border:1px solid #dce5e9;border-radius:8px;background:#f8fafb">
 <div style="display:flex;align-items:center;justify-content:space-between;gap:8px"><strong style="font-size:11px;color:#244454">الخط الزمني — تشغيل التغير الشهري</strong><span id="waporTimelineLabel" style="font-size:11px;color:#087f78">—</span></div>
 <input id="waporTimeline" type="range" min="0" max="83" value="0" step="1" style="width:100%;margin:7px 0" aria-label="التنقل بين أشهر أرشيف WaPOR">
 <div style="display:flex;align-items:center;justify-content:space-between;gap:8px"><span id="waporTimelineStart" style="font-size:9px;color:#647987">2018-01</span><button id="waporTimelinePlay" class="secondary-action" type="button" style="min-width:92px">تشغيل ▶</button><span id="waporTimelineEnd" style="font-size:9px;color:#647987">2024-12</span></div>
</div>
<div class="grid2"><button id="aetiApply"'''
assert old in h;h=h.replace(old,new,1)
# add timeline functions before load archive
marker='''async function loadAetiArchive(){'''
timeline='''let waporTimelineRunId=0;
function stopWaporTimeline(){
 waporTimelineRunId++;
 const b=$('waporTimelinePlay');if(b)b.textContent='تشغيل ▶';
}
function syncWaporTimeline(){
 const panel=$('waporTimelinePanel'),slider=$('waporTimeline');
 if(!aetiScenes.length){panel.style.display='none';return;}
 const monthly=$('aetiFrequency').value==='monthly';
 panel.style.display=monthly?'block':'none';
 slider.max=String(aetiScenes.length-1);
 const idx=aetiScenes.findIndex(x=>x.date===$('aetiScene').value);
 if(idx>=0)slider.value=String(idx);
 $('waporTimelineStart').textContent=aetiScenes[0].date;
 $('waporTimelineEnd').textContent=aetiScenes[aetiScenes.length-1].date;
 $('waporTimelineLabel').textContent=$('aetiScene').value||'—';
}
async function runWaporTimeline(){
 if(!aetiScenes.length||$('aetiFrequency').value!=='monthly')return;
 if(waporTimelineRunId){stopWaporTimeline();return;}
 const runId=++waporTimelineRunId;
 $('waporTimelinePlay').textContent='إيقاف ■';
 while(runId===waporTimelineRunId){
  const idx=Number($('waporTimeline').value);
  const scene=aetiScenes[idx];if(!scene)break;
  $('aetiScene').value=scene.date;$('waporTimelineLabel').textContent=scene.date;
  await showAetiScene();
  if(runId!==waporTimelineRunId)break;
  await new Promise(resolve=>setTimeout(resolve,900));
  $('waporTimeline').value=String((idx+1)%aetiScenes.length);
 }
 if(runId===waporTimelineRunId)stopWaporTimeline();
}
'''
assert h.count(marker)==1;h=h.replace(marker,timeline+marker,1)
old="  if(aetiScenes.length)sel.value=aetiScenes[aetiScenes.length-1].date;"
new=old+"\n  syncWaporTimeline();"
assert old in h;h=h.replace(old,new,1)
old="function hideAetiScene(){$('waporAdminChoroplethPanel').style.display='none';"
new="function hideAetiScene(){stopWaporTimeline();$('waporAdminChoroplethPanel').style.display='none';"
assert old in h;h=h.replace(old,new,1)
old="function wire(){$('aetiApply').addEventListener('click',showAetiScene);"
new="function wire(){$('aetiApply').addEventListener('click',showAetiScene);$('waporTimelinePlay').addEventListener('click',runWaporTimeline);$('waporTimeline').addEventListener('change',()=>{stopWaporTimeline();const x=aetiScenes[Number($('waporTimeline').value)];if(x){$('aetiScene').value=x.date;$('waporTimelineLabel').textContent=x.date;showAetiScene();}});$('aetiScene').addEventListener('change',()=>{syncWaporTimeline();});"
assert old in h;h=h.replace(old,new,1)
htmlscript=root/"reports"/"wapor_admin_timeline_v138.js";a=h.rfind("<script>");z=h.rfind("</script>");htmlscript.write_text(h[a+8:z],encoding="utf-8")
r=subprocess.run(["node","--check",str(htmlscript)],capture_output=True,text=True);assert r.returncode==0,r.stderr
p.write_text(h,encoding="utf-8")
print("TIMELINE_V138_PATCHED_AND_JS_CHECKED")
