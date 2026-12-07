'use strict';
const $ = id => document.getElementById(id);
let current = null;
const setStatus = (message, error = false) => { $('status').textContent = message; $('status').classList.toggle('error',error); };
async function api(path, options = {}) {
  const response = await fetch(path, options);
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || 'Request failed');
  return data;
}
function count() { for (const id of ['resume','job']) $(id+'-count').textContent = `${$(id).value.length.toLocaleString()} / 25,000`; }
for (const id of ['resume','job']) {
  $(id).addEventListener('input',count);
  $(id+'-import').addEventListener('click',()=>$(id+'-file').click());
  $(id+'-file').addEventListener('change',async e=> {
    const file=e.target.files[0]; if (!file) return;
    try { if (file.size>100000) throw new Error('Choose a smaller plain text file.'); const text=await file.text(); if(text.length>25000) throw new Error('Maximum 25,000 characters.'); $(id).value=text; count(); setStatus('Text imported.'); } catch(err){setStatus(err.message,true);} finally {e.target.value='';}
  });
}
function el(tag, text, cls) {const node=document.createElement(tag); if(text!==undefined) node.textContent=text; if(cls) node.className=cls; return node;}
function chips(id, values) {$(id).replaceChildren(...(values.length?values.map(v=>el('span',v,'chip')):[el('span','None detected','small')]));}
function show(record) {
  current=record; const r=record.result;
  $('empty').hidden=true; $('report').hidden=false; $('export').disabled=false;
  $('score').textContent=r.score+'%'; $('ring').style.setProperty('--score',r.score+'%'); $('report-name').textContent=record.title;
  $('method').textContent=r.method; $('coverage').textContent=r.coverage===null?'N/A':r.coverage+'%'; $('similarity').textContent=r.similarity+'%'; $('gap-count').textContent=r.missing.length;
  $('categories').replaceChildren();
  for(const c of r.categories){const labels=el('div',undefined,'bar-label');labels.append(el('span',c.name),el('span',`${c.matched} / ${c.total}`)); const bar=el('div',undefined,'bar');const fill=el('div');fill.style.width=(100*c.matched/c.total)+'%';bar.append(fill);$('categories').append(labels,bar);}
  if(!r.categories.length) $('categories').append(el('p','No catalogued job skills detected.','small'));
  for(const id of ['matched','missing','extra','keywords']) chips(id,r[id]);
  $('tips').replaceChildren(...r.tips.map(t=>el('li',t)));
}
async function history(){
  try{ const records=await api('/api/reports'); const root=$('history');root.replaceChildren();
    if(!records.length)root.append(el('p','No saved reports yet. Run your first analysis.','small'));
    for(const record of records){const row=el('div',undefined,'history-row');const info=el('div',undefined,'history-info');info.append(el('strong',record.title),el('span',new Date(record.created).toLocaleString(),'small'));const view=el('button','View','secondary');view.addEventListener('click',()=>{show(record);$('result-title').scrollIntoView({behavior:'smooth',block:'start'});});const del=el('button','Delete','plain danger');del.addEventListener('click',async()=>{if(!confirm('Delete this saved report?'))return;try{await api('/api/reports/'+record.id,{method:'DELETE'});await history();}catch(err){setStatus(err.message,true);}});row.append(info,el('span',record.result.score+'%','score-pill'),view,del);root.append(row);}
  }catch(err){$('history').textContent='Could not load history: '+err.message;}
}
$('analysis-form').addEventListener('submit',async event=>{event.preventDefault();$('analyze').disabled=true;setStatus('Analyzing…');try{const record=await api('/api/analyze',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({title:$('title').value,resume:$('resume').value,job:$('job').value,save:$('save').checked})});show(record);setStatus(record.id?'Analysis complete and saved.':'Analysis complete (not saved).');await history();if(matchMedia('(max-width:780px)').matches)$('result-title').scrollIntoView({behavior:'smooth'});}catch(err){setStatus(err.message,true);}finally{$('analyze').disabled=false;}});
$('demo').addEventListener('click',async()=>{try{const sample=await api('/api/demo');$('title').value='Junior Full-Stack Developer';$('resume').value=sample.resume;$('job').value=sample.job;count();setStatus('Sample loaded. Select Analyze match.');$('editor-title').scrollIntoView({behavior:'smooth'});}catch(err){setStatus(err.message,true);}});
$('reset').addEventListener('click',()=>{$('analysis-form').reset();count();setStatus('');current=null;$('report').hidden=true;$('empty').hidden=false;$('export').disabled=true;});
$('export').addEventListener('click',()=>{if(!current)return;const url=URL.createObjectURL(new Blob([JSON.stringify(current,null,2)],{type:'application/json'}));const a=el('a');a.href=url;a.download='skillmatch-report.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);});
count();history();
