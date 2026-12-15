from pathlib import Path
import re
p=Path(r'C:\Users\fahad\Developer\SyriaFromSpace\web\monthly-events.html')
s=p.read_text(encoding='utf-8')
s=s.replace('Monthly joint rainfall�?"vegetation anomaly episodes','Monthly joint rainfall and vegetation anomaly episodes')
s=s.replace('Baseline catalogue (threshold �^\'1; minimum duration 2 months)','Baseline catalogue (threshold -1; minimum duration 2 months)')
s=s.replace('> A� <',' | <').replace('z-scores �%\x0f selected threshold','z-scores less than or equal to the selected threshold').replace('2001�?"2025','2001-2025').replace('analysis A� Syria','analysis | Syria')
# Replace the inline application script with explicit DOM references and defensive data handling.
script=r'''<script>
(async()=>{
 const $=id=>document.getElementById(id);
 const govSel=$('gov'),thrSel=$('thr'),durSel=$('dur'),chart=$('chart'),table=$('table'),baseline=$('baseline');
 try{
  const response=await fetch('assets/monthly_events.json');
  if(!response.ok) throw new Error('Data request failed: '+response.status);
  const d=await response.json();
  if(!Array.isArray(d.events)||!Array.isArray(d.sensitivity)) throw new Error('Unexpected event data format');
  [...new Set(d.sensitivity.map(x=>x.governorate))].sort().forEach(g=>govSel.add(new Option(g,g)));
  const esc=v=>String(v??'').replace(/[&<>\"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','\"':'&quot;',"'":'&#39;'}[c]));
  const fmt=v=>Number.isFinite(Number(v))?Number(v).toFixed(2):'N/A';
  function tableRows(rs){return rs.length?'<div style="overflow-x:auto"><table><thead><tr><th>Governorate</th><th>Start</th><th>End</th><th>Duration</th><th>Mean NDVI z</th><th>Mean rainfall z</th><th>Severity</th></tr></thead><tbody>'+rs.map(x=>'<tr><td>'+esc(x.governorate)+'</td><td>'+esc(x.start)+'</td><td>'+esc(x.end)+'</td><td>'+esc(x.duration_months)+'</td><td>'+fmt(x.ndvi_z_mean)+'</td><td>'+fmt(x.rain_z_mean)+'</td><td>'+fmt(x.joint_severity)+'</td></tr>').join('')+'</tbody></table></div>':'<p>No episodes match these filters.</p>'}
  function draw(){
   const governorate=govSel.value,threshold=Number(thrSel.value),duration=Number(durSel.value);
   const rs=d.sensitivity.filter(x=>Number(x.threshold)===threshold&&Number(x.min_duration)===duration&&(governorate==='All'||x.governorate===governorate));
   if(window.Plotly){Plotly.react(chart,[{type:'bar',x:rs.map(x=>x.start),y:rs.map(x=>x.duration_months),text:rs.map(x=>x.governorate),customdata:rs.map(x=>[x.end,x.ndvi_z_mean,x.rain_z_mean]),hovertemplate:'%{text}<br>Start: %{x}<br>End: %{customdata[0]}<br>Duration: %{y} months<br>Mean NDVI z: %{customdata[1]:.2f}<br>Mean rainfall z: %{customdata[2]:.2f}<extra></extra>'}],{title:'Detected episodes by start month',xaxis:{title:'Episode start',automargin:true},yaxis:{title:'Duration (months)',rangemode:'tozero'},paper_bgcolor:'white',plot_bgcolor:'white',margin:{b:85,l:55,r:15,t:45},height:450},{responsive:true,displayModeBar:false});}
   else chart.innerHTML='<p>Chart library unavailable. The event table is still available.</p>';
   table.innerHTML=tableRows(rs);
  }
  [govSel,thrSel,durSel].forEach(el=>el.addEventListener('change',draw));
  draw();
  baseline.innerHTML=tableRows(d.events);
 }catch(err){chart.textContent='Unable to load monthly event data: '+err.message;table.textContent='Please refresh the page or use the CSV downloads.';}
})();
</script>'''
s=re.sub(r'<script>(?:(?!</script>).)*</script>\s*</body>',script+'</body>',s,flags=re.S)
p.write_text(s,encoding='utf-8')
# Repair a real missing-value display bug in the climate dashboard.
p=Path(r'C:\Users\fahad\Developer\SyriaFromSpace\web\climate-intelligence.html');s=p.read_text(encoding='utf-8');s=s.replace("const fmt=(v,n=3)=>Number.isFinite(Number(v))?Number(v).toFixed(n):'�';","const fmt=(v,n=3)=>v===null||v===undefined||v===''||!Number.isFinite(Number(v))?'N/A':Number(v).toFixed(n);")
p.write_text(s,encoding='utf-8')
print('Patched monthly event controls/error handling and climate dashboard missing-value formatting')
