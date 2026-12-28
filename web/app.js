'use strict';
const $ = id => document.getElementById(id);
const buttons = [...document.querySelectorAll('nav button')];
let data, birth, sample, comparing, report;
const point = p => p.gate+'.'+p.line+(p.near_line_boundary?'*':'');
const label = name => name.replaceAll('_',' ');
function element(parent, tag, text, cls) {
  const node = document.createElement(tag);
  node.textContent = text;
  if (cls) node.className = cls;
  parent.append(node);
  return node;
}
function row(parent, key, value) {
  const line = element(parent,'div',key,'row');
  element(line,'b',value);
}
function select(button, group) {
  for(const item of group) item.setAttribute('aria-pressed',item===button);
}
async function post(path, values) {
  const response = await fetch(path,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(values)});
  const result = await response.json();
  if (!response.ok) throw Error(result.error || 'Unable to calculate.');
  return result;
}
function showSelection(kind, value) {
  const box = $('selection'), graph = data.chart.graph;
  box.replaceChildren();
  element(box,'small','Selected '+kind);
  if(kind==='channel'){
    element(box,'h2',value.gates.join(' – '));
    element(box,'p',value.circuit+' · '+value.status);
    value.gates.forEach((gate,i)=>row(box,'Gate '+gate,value.halves[i]));
  } else if(kind==='centre'){
    element(box,'h2',value);
    element(box,'p',graph.centres[value]);
  } else {
    element(box,'h2','Gate '+value);
    element(box,'p',graph.gates[value]);
    for(const c of graph.channels.filter(c=>c.gates.includes(value))){
      element(box,'button',c.gates.join('–')+' · '+c.status).onclick=()=>showSelection('channel',c);
    }
  }
}
function draw(filter) {
  renderGraph($('graph'),data.chart.graph,filter,showSelection);
}
function bodyGraph(){
  const {graph,activations,sky,profile,cross}=data.chart;
  for(const side of ['design','personality']){
    const panel=$(side);
    panel.replaceChildren();
    element(panel,'small',side);
    for(const [body,p] of Object.entries(activations[side])){
      const btn=element(panel,'button','');
      element(btn,'span',label(body));
      element(btn,'b',point(p));
      btn.onclick=()=>{
        showSelection('gate',p.gate);
        element($('selection'),'p',side+' · '+label(body)+' · '+sky[side].longitude_deg[body].toFixed(6)+'°');
      };
    }
  }
  $('summary').replaceChildren();
  for(const key of ['type','strategy','authority','definition','signature','not_self']){
    row($('summary'),label(key).replace(/^./,x=>x.toUpperCase()),graph[key]);
  }
  row($('summary'),'Profile',profile);
  row($('summary'),'Cross',cross.angle+' · '+cross.gates.join(' / '));
  $('meta').textContent=JSON.stringify(sky,null,2);
  $('filters').firstElementChild.click();
  const full=graph.channels.find(c=>c.status==='defined');
  full?showSelection('channel',full):showSelection('gate',activations.personality.sun.gate);
}
for(const button of $('filters').children){
  button.onclick=()=>{select(button,$('filters').children);draw(button.dataset.filter);};
}
function keysView(box){
  const {spheres,sequences}=data.keys;
  const nav=element(box,'div',''), path=element(box,'div','','path'), info=element(box,'article','');
  for(const [sequence,names] of Object.entries(sequences)){
    const btn=element(nav,'button',sequence);
    btn.onclick=()=>{
      select(btn,nav.children);
      path.replaceChildren();
      for(const name of names){
        const p=spheres[name], dot=element(path,'button',name);
        element(dot,'span',point(p),'big');
        dot.onclick=()=>{
          select(dot,path.children);
          info.replaceChildren();
          element(info,'h2',name);
          element(info,'p',p.side+' · '+p.body+' · Key '+p.gate+' · Line '+p.line);
          if(p.near_line_boundary) element(info,'p','Close to a line boundary. Verify birth time and wheel convention.');
        };
      }
      path.firstElementChild.click();
    };
  }
  nav.firstElementChild.click();
}
function transitView(box){
  const form=element(box,'form',''), field=element(form,'label','Transit time (UTC)');
  const time=element(field,'input','');
  time.type='datetime-local'; time.required=true;
  time.value=new Date().toISOString().slice(0,16);
  element(form,'button','Calculate transit','primary');
  const list=element(box,'div','');
  form.onsubmit=async event=>{
    event.preventDefault();
    const instant=time.value+'Z';
    try{
      const positions=await post('/transit',{instant});
      if(!list.isConnected) return;
      report={instant,positions}; list.replaceChildren();
      for(const [name,p] of Object.entries(positions)){
        row(list,label(name),point(p)+' · natal '+point(data.chart.activations.personality[name]));
      }
      $('save').disabled=false;
    }catch(err){list.textContent=err.message;$('save').disabled=true;}
  };
  form.requestSubmit();
}
function openForm(second){
  comparing=second;
  $('birth').reset();
  $('birth').querySelector('h2').textContent=second?'Second chart':'New chart';
  $('error').textContent='';
  $('dialog').showModal();
}
function tab(i){
  select(buttons[i],buttons);
  $('title').textContent=buttons[i].textContent;
  $('body').hidden=i!==0;
  const box=$('other');
  box.hidden=i===0; box.replaceChildren();
  $('save').disabled=i>1;
  report=i===1?data.keys:data;
  if(i===1) keysView(box);
  if(i===2) transitView(box);
  if(i===3){
    element(box,'p','Compare this chart with another person. Only completed connections are listed.');
    element(box,'button','Enter second chart','primary').onclick=()=>openForm(true);
    element(box,'div','').id='links';
  }
}
buttons.forEach((btn,i)=>btn.onclick=()=>{if(data)tab(i);});
async function load(input, demo){
  const result=await post('/chart',input);
  birth=input;data=result;sample=demo;
  $('context').textContent=(sample?'Sample · ':'')+input.local.replace('T',' ')+' · '+input.zone;
  $('message').textContent=data.chart.sky.metadata.warnings.join(' ');
  tab(0);bodyGraph();
}
$('birth').onsubmit=async event=>{
  event.preventDefault();
  const fields=Object.fromEntries(new FormData(event.target));
  if(fields.fold==='') delete fields.fold; else fields.fold=Number(fields.fold);
  if(!fields.birthplace) delete fields.birthplace;
  try{
    if(comparing){
      report=await post('/compare',{first:birth,second:fields});
      $('links').replaceChildren();
      for(const link of report.connections){
        row($('links'),link.gates.join(' – ')+' · '+link.kind,link.contributors.map(g=>g.join(', ')||'—').join(' / '));
      }
      if(!report.connections.length) $('links').textContent='No completed connections.';
      $('save').disabled=false;
    }else await load(fields,false);
    $('dialog').close();event.target.reset();
  }catch(err){$('error').textContent=err.message;}
};
$('cancel').onclick=()=>$('dialog').close();
$('new').onclick=()=>openForm(false);
$('theme').onclick=()=>document.body.classList.toggle('dark');
$('print').onclick=()=>window.print();
$('save').onclick=()=>{
  if(!report)return;
  const link=document.createElement('a');
  link.href=URL.createObjectURL(new Blob([JSON.stringify(report,null,2)],{type:'application/json'}));
  link.download='inner-atlas.json'; link.click();
  setTimeout(()=>URL.revokeObjectURL(link.href),1000);
};
for(const zone of ['UTC',...(Intl.supportedValuesOf?.('timeZone')||[])]) element($('zones'),'option',zone);
load({local:'2024-03-21T05:45',zone:'Asia/Kathmandu'},true).catch(e=>$('message').textContent=e.message);
