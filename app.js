'use strict';
const $=id=>document.getElementById(id),NS='http://www.w3.org/2000/svg',map=$('map');
let data=null,positions=new Map(),dot=null,playing=false,frame=0,last=0,progress=0,request=0,signature='';
function svg(tag,attrs={},text=''){const e=document.createElementNS(NS,tag);Object.entries(attrs).forEach(([k,v])=>e.setAttribute(k,v));if(text)e.textContent=text;return e}
function text(tag,s,parent){const n=document.createElement(tag);n.textContent=s;parent.append(n);return n}
function current(){return data?.cases.find(c=>c.id===$('case').value)}
function stop(){playing=false;cancelAnimationFrame(frame);$('play').textContent='▶ Play';last=0}
function drawMap(){
  map.replaceChildren();positions.clear();
  if(!data)return;
  const acts=data.activities,n=acts.length,cols=Math.min(4,n),rows=Math.ceil(n/cols);
  const height=Math.max(300,rows*160+70);map.setAttribute('viewBox','0 0 900 '+height);
  acts.forEach((a,i)=>{const row=Math.floor(i/cols),col=i%cols;
    positions.set(a,{x:cols===1?450:105+col*690/(cols-1),y:85+row*150+(col%2)*35})});
  const defs=svg('defs'),marker=svg('marker',{id:'arrow',viewBox:'0 0 10 10',refX:9,refY:5,markerWidth:6,markerHeight:6,orient:'auto-start-reverse'});
  marker.append(svg('path',{d:'M0 0 L10 5 L0 10 Z',fill:'#7794a7'}));defs.append(marker);map.append(defs);
  data.edges.forEach(e=>{
    const a=positions.get(e.source),b=positions.get(e.target);if(!a||!b)return;
    const dx=b.x-a.x,dy=b.y-a.y,d=Math.hypot(dx,dy)||1;
    const path=e.source===e.target?'M'+(a.x-15)+' '+(a.y-15)+' C'+(a.x-75)+' '+(a.y-90)+' '+(a.x+75)+' '+(a.y-90)+' '+(a.x+15)+' '+(a.y-15):
      'M'+(a.x+dx/d*25)+' '+(a.y+dy/d*25)+' Q'+((a.x+b.x)/2)+' '+((a.y+b.y)/2-28)+' '+(b.x-dx/d*29)+' '+(b.y-dy/d*29);
    const line=svg('path',{d:path,fill:'none',stroke:'#7794a7','stroke-width':Math.min(7,2+Math.log2(e.count+1)),'marker-end':'url(#arrow)'});
    line.append(svg('title',{},e.source+' → '+e.target+' · '+e.count+' events'));map.append(line);
  });
  acts.forEach(a=>{const p=positions.get(a),g=svg('g',{transform:'translate('+p.x+' '+p.y+')'});
    g.append(svg('circle',{r:23,fill:a===data.reduce_activity?'#f4c078':'#66d5c0',stroke:'#14212b','stroke-width':3}),
      svg('text',{x:0,y:44,'text-anchor':'middle',fill:'#eaf1f5','font-size':16},a.length>20?a.slice(0,19)+'…':a));
    g.append(svg('title',{},a));map.append(g);
  });
  dot=svg('circle',{r:11,fill:'#fff',stroke:'#f4c078','stroke-width':4,'pointer-events':'none'});map.append(dot);updateDot();
}
function updateDot(){
  const c=current();if(!c||!dot)return;
  const end=c.scenario_minutes,t=end*progress,events=c.events;
  let i=0;while(i+1<events.length&&events[i+1].scenario<=t)i++;
  const a=positions.get(events[i].activity),b=positions.get(events[Math.min(i+1,events.length-1)].activity);
  if(!a||!b)return;
  const dt=(events[i+1]?.scenario??events[i].scenario)-events[i].scenario;
  const f=dt>0?Math.max(0,Math.min(1,(t-events[i].scenario)/dt)):0;
  dot.setAttribute('cx',a.x+(b.x-a.x)*f);dot.setAttribute('cy',a.y+(b.y-a.y)*f);
  $('time').textContent=t.toFixed(1)+' min · '+events[i].activity;
}
function render(){
  $('count').textContent=data.case_count;$('baseline').textContent=data.baseline_median+' min';
  $('scenario').textContent=data.scenario_median+' min';$('casecount').textContent=data.edges.length+' transition types';
  const act=$('activity'),old=act.value;act.replaceChildren(new Option('No change',''));
  data.activities.forEach(a=>act.add(new Option(a,a)));act.value=data.activities.includes(old)?old:'';
  const sel=$('case'),prev=sel.value;sel.replaceChildren();data.cases.forEach(c=>sel.add(new Option(c.id,c.id)));
  if(data.cases.some(c=>c.id===prev))sel.value=prev;
  const edges=$('edges');edges.replaceChildren();const max=Math.max(...data.edges.map(e=>e.total),1);
  data.edges.forEach(e=>{const row=text('div','',edges);row.className='edge-row';text('strong',e.source+' → '+e.target,row);
    const bar=text('div','',row);bar.className='bar';bar.style.width=(100*e.total/max)+'%';
    text('span',e.count+' transitions · median '+e.median+' min · p90 '+e.p90+' min · total '+e.total+' min',row);
  });
  drawMap();updateDot();
}
function sig(){return JSON.stringify([$('csv').value,$('activity').value,Number($('reduction').value)])}
async function analyze(){
  stop();const seq=++request,s=sig();$('status').textContent='Analyzing…';
  try{
    const r=await fetch('/api/run',{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({csv:$('csv').value,activity:$('activity').value,reduction:Number($('reduction').value)})});
    const d=await r.json();if(!r.ok)throw Error(d.error);if(seq!==request)return;
    data=d;progress=0;$('scrub').value=0;render();signature=sig();
    $('status').textContent='Complete · p90 case duration '+d.baseline_p90+' → '+d.scenario_p90+' min.';
  }catch(e){if(seq===request)$('status').textContent=e.message}
}
$('sample').onclick=async()=>{const r=await fetch('/api/example');$('csv').value=(await r.json()).csv;$('activity').value='';$('reduction').value=0;$('percent').textContent='0%';await analyze()};
$('analyze').onclick=analyze;
$('activity').onchange=analyze;
let debounce;
$('reduction').oninput=()=>{$('percent').textContent=$('reduction').value+'%';clearTimeout(debounce);debounce=setTimeout(analyze,200)};
$('case').onchange=()=>{stop();progress=0;$('scrub').value=0;updateDot()};
$('scrub').oninput=()=>{stop();progress=Number($('scrub').value)/1000;updateDot()};
$('play').onclick=()=>{
  if(playing){stop();return}if(!current())return;if(progress>=1)progress=0;
  playing=true;$('play').textContent='Ⅱ Pause';last=0;
  function tick(t){if(!playing)return;if(last)progress=Math.min(1,progress+(t-last)/9000);last=t;
    $('scrub').value=Math.round(progress*1000);updateDot();if(progress>=1){stop();return}frame=requestAnimationFrame(tick)}
  frame=requestAnimationFrame(tick);
};
$('export').onclick=()=>{
  if(!data||signature!==sig()){$('status').textContent='Analyze the current inputs before exporting.';return}
  const u=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{type:'application/json'}));
  const a=document.createElement('a');a.href=u;a.download='process-analysis.json';a.click();URL.revokeObjectURL(u);
};
