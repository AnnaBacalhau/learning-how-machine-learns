/* Learning how machine learns: code shared by every page.
   Plain JavaScript, no build step. Top-level names here are visible to each page's own script. */

const $=i=>document.getElementById(i), esc=s=>String(s).replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';');
const calm=matchMedia('(prefers-reduced-motion:reduce)').matches;

/* ---------- the chapters: [file name without .html, title, one-line summary, ready?] ---------- */
const CH=[
  ['linear-regression', 'Linear regression', 'How much electricity will a city need on a cold day? Drawing the straight line that passes closest to the data.', true],
  ['polynomial-regression', 'Polynomial regression', 'The same city over a whole year. When does a flexible curve stop learning and start memorising?', true],
  ['logistic-regression', 'Logistic regression', 'Is this message spam? Predicting a yes or a no, and choosing where to draw the boundary.', true],
  ['regression-tree', 'Regression tree', 'How many shared bikes will be needed? Learning by asking a series of simple questions.', true],
  ['k-means', 'K-means', 'Redraw a photo with only a few colours. Finding groups when nobody has labelled the data.', false],
  ['pca', 'PCA', 'Handwritten digits, each made of 64 numbers, summed up on 2 axes.', false],
  ['t-sne', 't-SNE', 'The same digits on a map that keeps neighbours together, and how that map can mislead you.', false],
  ['neural-network', 'A small neural network', 'Recognising the digits. All the ideas of the guide, working together.', false]];

/* The chapter menu in the top bar: every page has <ol id="menulist">, and <body data-chapter="…"> on chapter pages. */
function buildMenu(){const here=document.body.dataset.chapter,list=$('menulist');if(!list)return;
 list.innerHTML=CH.map((c,i)=>`<li><a href="${c[0]}.html"${c[0]===here?' aria-current="page"':''}><span>${i+1}. ${esc(c[1])}</span>${c[3]?'':'<small>soon</small>'}</a></li>`).join('');
 const menu=$('menu');list.onclick=()=>{menu.open=false};
 document.addEventListener('click',e=>{if(!menu.contains(e.target))menu.open=false});
 document.addEventListener('keydown',e=>{if(e.key==='Escape')menu.open=false})}
buildMenu();

/* ---------- the simulated city: the same random draws feed every page and Python ---------- */
let seed=20270;const rnd=()=>{seed=(seed+0x6D2B79F5)|0;let t=Math.imul(seed^seed>>>15,1|seed);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
const U=[],Z=[];for(let i=0;i<200;i++){U.push(rnd());Z.push(Math.sqrt(-2*Math.log(1-rnd()))*Math.cos(2*Math.PI*rnd()))}
const makeDays=(n,noise)=>{const t=[],d=[];for(let i=0;i<n;i++){t.push(-2+16*U[i]);d.push(170-6*t[i]+noise*Z[i])}return{t,d}};
const mean=a=>a.reduce((s,v)=>s+v,0)/a.length;

/* Gradient descent for a straight line, as in chapter 1's Python code.
   The temperature is rescaled (mean 0, spread 1) for the steps; the lines returned are in °C units: [slope, intercept]. */
function descend(t,d,lr,n){const m=mean(t),sd=Math.sqrt(mean(t.map(v=>(v-m)**2))),x=t.map(v=>(v-m)/sd);let w=0,b=0;const L=[[0,0]];
 for(let k=0;k<n;k++){let gw=0,gb=0;for(let i=0;i<x.length;i++){const e=w*x[i]+b-d[i];gw+=e*x[i];gb+=e}w-=lr*2*gw/x.length;b-=lr*2*gb/x.length;L.push([w/sd,b-w*m/sd])}
 return L}

/* ---------- drawing: scatter plot, model and error sticks, in SVG ----------
   plot(svg, o): o.x, o.y ranges; o.xt, o.yt ticks; o.t, o.d the data (blue dots).
   The model is either o.line = [slope, intercept] or o.f, a function of the temperature, drawn as a curve.
   o.sticks: error sticks to the data; o.extra: other points drawn as open circles, o.extraSticks: their error sticks (dashed).
   o.truth: true to draw chapter 1's rule, or a function: the true rule, dotted. o.zone: [from, to] shaded "seen in training".
   o.xl, o.yl: axis titles (default: temperature and demand). o.n: points used to draw o.f (default 160; more for a staircase). */
const lin=(a,b,c,d)=>v=>c+(v-a)/(b-a)*(d-c);
const seg=(x1,y1,x2,y2,a)=>`<line x1="${x1.toFixed(1)}" y1="${y1.toFixed(1)}" x2="${x2.toFixed(1)}" y2="${y2.toFixed(1)}" ${a}/>`;
const cl=v=>Math.max(-1e5,Math.min(1e5,v));
function plot(svg,o){const W=svg.clientWidth,H=svg.clientHeight;if(!W)return;const l=o.bare?6:44,r=o.bare?6:14,t=14,b=o.bare?8:42,[x0,x1]=o.x,[y0,y1]=o.y,X=lin(x0,x1,l,W-r),Y=lin(y0,y1,H-b,t);let s='';
 if(!o.bare){for(const v of o.yt)s+=seg(l,Y(v),W-r,Y(v),'stroke="var(--line)"')+`<text x="${l-8}" y="${Y(v)+4}" text-anchor="end">${v.toLocaleString('en')}</text>`;
  for(const v of o.xt)s+=`<text x="${X(v)}" y="${H-b+20}" text-anchor="middle">${v}</text>`;
  s+=`<text x="${W-r}" y="${H-4}" text-anchor="end">${o.xl||'Temperature (°C)'}</text><text x="${l+4}" y="${t+2}">${o.yl||'Demand (MW)'}</text>`}
 if(o.zone)s=`<rect x="${X(o.zone[0])}" y="${t}" width="${X(o.zone[1])-X(o.zone[0])}" height="${H-b-t}" fill="var(--tint)"/>`+s+`<text x="${X(o.zone[0])+6}" y="${H-b-8}">seen in training</text>`;
 const L=o.line,f=o.f||(v=>L[0]*v+L[1]),id=svg.id+'c';
 const N=o.n||160,path=g=>{let p='';for(let k=0;k<=N;k++){const v=x0+(x1-x0)*k/N;p+=X(v).toFixed(1)+','+cl(Y(g(v))).toFixed(1)+' '}return p};
 s+=`<clipPath id="${id}"><rect x="${l}" y="${t}" width="${W-l-r}" height="${H-b-t}"/></clipPath><g clip-path="url(#${id})">`;
 if(o.sticks)o.t.forEach((v,i)=>{s+=seg(X(v),cl(Y(o.d[i])),X(v),cl(Y(f(v))),`stroke="var(--err)" stroke-width="${o.bare?2.5:1.5}" opacity="${o.bare?.85:.6}"`)});
 if(o.extraSticks)(o.extra||[]).forEach(q=>{s+=seg(X(q[0]),cl(Y(q[1])),X(q[0]),cl(Y(f(q[0]))),'stroke="var(--err)" stroke-width="1.5" stroke-dasharray="3 3" opacity=".7"')});
 if(o.truth){const g=typeof o.truth==='function'?o.truth:v=>170-6*v;s+=`<polyline fill="none" points="${path(g)}" stroke="var(--soft)" stroke-width="2" stroke-dasharray="3 6"/>`}
 s+=o.f?`<polyline fill="none" points="${path(f)}" stroke="var(--ink)" stroke-width="3.5" stroke-linejoin="round" stroke-linecap="round"/>`
  :seg(X(x0),cl(Y(f(x0))),X(x1),cl(Y(f(x1))),`stroke="var(--ink)" stroke-width="${o.bare?6:3.5}" stroke-linecap="round"`);
 (o.extra||[]).forEach(p=>{s+=`<circle cx="${X(p[0]).toFixed(1)}" cy="${cl(Y(p[1])).toFixed(1)}" r="3.8" fill="var(--bg)" stroke="var(--data)" stroke-width="1.5" opacity=".75"/>`});
 o.t.forEach((v,i)=>{s+=`<circle cx="${X(v).toFixed(1)}" cy="${cl(Y(o.d[i])).toFixed(1)}" r="${o.bare?7:4.5}" fill="var(--data)" stroke="var(--bg)" stroke-width="1.5"/>`});
  if(o.ask!=null){const y=cl(Y(f(o.ask)));s+=seg(X(o.ask),H-b,X(o.ask),y,'stroke="var(--ink)" stroke-width="1.5" stroke-dasharray="4 4"')+`<circle cx="${X(o.ask)}" cy="${y}" r="9" fill="var(--sun)" stroke="var(--ink)" stroke-width="3"/>`}
 s+='</g>';
 (o.labels||[]).forEach(q=>{const y=Y(q[1]);s+=`<text x="${X(q[0])}" y="${y}" style="fill:var(--ink);font-weight:700;paint-order:stroke;stroke:var(--bg);stroke-width:4px" text-anchor="${q[3]||'start'}">${q[2]}</text>`});
 svg.innerHTML=s;svg._m={X,Y,l,r,t,b,W,H}}

/* ---------- numbers shown on the page ---------- */
const nice=v=>v>=1e6?v.toExponential(1).replace('e+',' × 10^'):v>=1000?Math.round(v).toLocaleString('en'):v>=10?v.toFixed(0):v.toFixed(1);

/* A small label that follows the pointer over a chart: tip(event, html), or tip() to hide it. Needs <div class="tip" id="tip" hidden>. */
const tip=(e,h)=>{const t=$('tip');if(!h){t.hidden=true;return}t.innerHTML=h;t.hidden=false;t.style.left=Math.max(8,Math.min(innerWidth-t.offsetWidth-8,e.clientX+14))+'px';t.style.top=Math.max(8,e.clientY-t.offsetHeight-12)+'px'};

/* ---------- settings: sliders linked to lines of the Python code ----------
   CTL = {key: [label, Python variable, min, max, step, help]}. P is the page's settings object (always modified in place).
   Every <div data-ctl="key"> becomes a slider. Moving it rewrites "variable = value" in the code, then calls onInput(key). */
function linkSettings({CTL,P,code,template,fmt=(k,v)=>String(v),onInput}){
 const setIn=(src,k,v)=>src.replace(new RegExp('^('+CTL[k][1]+'\\s*=\\s*)[^#\\n]*?(\\s*(?:#.*)?)$','m'),(m,a,b)=>a+fmt(k,v)+b);
 const readIn=src=>{const p={};for(const k in CTL){const m=src.match(new RegExp('^'+CTL[k][1]+'\\s*=\\s*([-+\\d.eE]+)\\s*(?:#.*)?$','m'));if(m&&isFinite(+m[1]))p[k]=+m[1]}return p};
 /* True when the code is exactly the page's template with some settings: then the page's own copy of the calculation is valid. */
 const isPlain=()=>{const p=readIn(code.value);return Object.keys(p).length===Object.keys(CTL).length&&code.value.trim()===template(p).trim()};
 const outs=[];
 const sync=()=>outs.forEach(([k,i,o])=>{i.value=P[k];o.textContent=fmt(k,P[k])});
 document.querySelectorAll('[data-ctl]').forEach((el,n)=>{const k=el.dataset.ctl,c=CTL[k],id='s-'+k+'-'+n;el.className='ctl';
  el.innerHTML=`<label for="${id}">${c[0]} <output for="${id}"></output></label><input type="range" id="${id}" min="${c[2]}" max="${c[3]}" step="${c[4]}"><small>${c[5]}</small>`;
  const inp=el.querySelector('input');outs.push([k,inp,el.querySelector('output')]);
  inp.oninput=()=>{P[k]=+inp.value;code.value=setIn(code.value,k,P[k]);sync();onInput(k)}});
 return{setIn,readIn,isPlain,sync}}

/* ---------- Python, in a Web Worker, so that a runaway loop cannot freeze the page ----------
   Pyodide (Python compiled for the browser) and NumPy are loaded from jsDelivr, once.
   startPython(o): o.boot is Python run once, which must define _run(src) returning JSON; o.globals are values sent to Python.
   Callbacks: o.state(text), o.ready(again), o.result(r), o.dead(reason), o.stopped().
   A run that lasts more than 10 seconds is stopped, and Python restarts (then o.ready(true)). */
const PYODIDE='https://cdn.jsdelivr.net/pyodide/v0.27.7/full/';
const PY_WORKER=`let py;const say=m=>postMessage({state:m});
onmessage=async e=>{const m=e.data;if(m.init){try{say('Python is loading in the background (about 15 MB, the first time only).');importScripts(m.url+'pyodide.js');py=await loadPyodide({indexURL:m.url});say('Python is ready. Now loading NumPy, its number library.');await py.loadPackage('numpy');
for(const k in m.globals)py.globals.set(k,py.toPy(m.globals[k]));py.runPython(m.boot);postMessage({ready:1})}catch(x){postMessage({dead:String(x)})}return}
try{py.globals.set('_src',m.src);postMessage({id:m.id,res:py.runPython('_run(_src)')})}catch(x){postMessage({id:m.id,err:String(x)})}};`;
function startPython(o){let W=null,ready=false,job=0,watch=0,again=false;
 const on=m=>{if(m.state)return o.state(m.state);
  if(m.dead){ready=false;console.warn('Python:',m.dead);return o.dead(m.dead)}
  if(m.ready){ready=true;const a=again;again=false;return o.ready(a)}
  if(m.id!==job)return;clearTimeout(watch);let r;try{r=m.err?{error:m.err}:JSON.parse(m.res)}catch(x){r={error:'The result could not be read.'}}o.result(r)};
 const boot=()=>{ready=false;try{W=new Worker(URL.createObjectURL(new Blob([PY_WORKER],{type:'text/javascript'})));W.onmessage=e=>on(e.data);W.onerror=e=>on({dead:e.message||'worker'});W.postMessage({init:1,url:PYODIDE,boot:o.boot,globals:o.globals||{}})}catch(x){on({dead:String(x)})}};
 boot();
 return{get ready(){return ready},
  run(src){if(!ready)return false;job++;W.postMessage({id:job,src});clearTimeout(watch);
   watch=setTimeout(()=>{W.terminate();job++;again=true;o.stopped();boot()},10000);return true}}}
