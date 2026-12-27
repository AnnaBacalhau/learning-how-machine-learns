/* Learning how machine learns: code shared by every page.
   Plain JavaScript, no build step. Top-level names here are visible to each page's own script. */

const $=i=>document.getElementById(i), esc=s=>String(s).replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';');
const calm=matchMedia('(prefers-reduced-motion:reduce)').matches;

/* ---------- the chapters: [file name without .html, title, one-line summary, ready?] ---------- */
const CH=[
  ['linear-regression', 'Linear regression', 'How much electricity will a city need on a cold day? Drawing the straight line that passes closest to the data.', true],
  ['polynomial-regression', 'Polynomial regression', 'The same city over a whole year. When does a flexible curve stop learning and start memorising?', false],
  ['logistic-regression', 'Logistic regression', 'Is this message spam? Predicting a yes or a no, and choosing where to draw the boundary.', false],
  ['regression-tree', 'Regression tree', 'How many shared bikes will be needed? Learning by asking a series of simple questions.', false],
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

/* ---------- drawing: scatter plot, model line and error sticks, in SVG ---------- */
const lin=(a,b,c,d)=>v=>c+(v-a)/(b-a)*(d-c);
const seg=(x1,y1,x2,y2,a)=>`<line x1="${x1.toFixed(1)}" y1="${y1.toFixed(1)}" x2="${x2.toFixed(1)}" y2="${y2.toFixed(1)}" ${a}/>`;
const cl=v=>Math.max(-1e5,Math.min(1e5,v));
function plot(svg,o){const W=svg.clientWidth,H=svg.clientHeight;if(!W)return;const l=o.bare?6:44,r=o.bare?6:14,t=14,b=o.bare?8:42,[x0,x1]=o.x,[y0,y1]=o.y,X=lin(x0,x1,l,W-r),Y=lin(y0,y1,H-b,t);let s='';
 if(!o.bare){for(const v of o.yt)s+=seg(l,Y(v),W-r,Y(v),'stroke="var(--line)"')+`<text x="${l-8}" y="${Y(v)+4}" text-anchor="end">${v}</text>`;
  for(const v of o.xt)s+=`<text x="${X(v)}" y="${H-b+20}" text-anchor="middle">${v}</text>`;
  s+=`<text x="${W-r}" y="${H-4}" text-anchor="end">Temperature (°C)</text><text x="${l+4}" y="${t+2}">Demand (MW)</text>`}
 if(o.zone)s=`<rect x="${X(o.zone[0])}" y="${t}" width="${X(o.zone[1])-X(o.zone[0])}" height="${H-b-t}" fill="var(--tint)"/>`+s+`<text x="${X(o.zone[0])+6}" y="${H-b-8}">seen in training</text>`;
 const L=o.line,f=v=>L[0]*v+L[1],id=svg.id+'c';
 s+=`<clipPath id="${id}"><rect x="${l}" y="${t}" width="${W-l-r}" height="${H-b-t}"/></clipPath><g clip-path="url(#${id})">`;
 if(o.sticks)o.t.forEach((v,i)=>{s+=seg(X(v),cl(Y(o.d[i])),X(v),cl(Y(f(v))),`stroke="var(--err)" stroke-width="${o.bare?2.5:1.5}" opacity="${o.bare?.85:.6}"`)});
 if(o.truth)s+=seg(X(x0),Y(170-6*x0),X(x1),Y(170-6*x1),'stroke="var(--soft)" stroke-width="2" stroke-dasharray="3 6"');
 s+=seg(X(x0),cl(Y(f(x0))),X(x1),cl(Y(f(x1))),`stroke="var(--ink)" stroke-width="${o.bare?6:3.5}" stroke-linecap="round"`);
 o.t.forEach((v,i)=>{s+=`<circle cx="${X(v).toFixed(1)}" cy="${cl(Y(o.d[i])).toFixed(1)}" r="${o.bare?7:4.5}" fill="var(--data)" stroke="var(--bg)" stroke-width="1.5"/>`});
 (o.extra||[]).forEach(p=>{s+=`<circle cx="${X(p[0])}" cy="${Y(p[1])}" r="4.5" fill="none" stroke="var(--data)" stroke-width="2"/>`});
 if(o.ask!=null){const y=cl(Y(f(o.ask)));s+=seg(X(o.ask),H-b,X(o.ask),y,'stroke="var(--ink)" stroke-width="1.5" stroke-dasharray="4 4"')+`<circle cx="${X(o.ask)}" cy="${y}" r="9" fill="var(--sun)" stroke="var(--ink)" stroke-width="3"/>`}
 s+='</g>';
 (o.labels||[]).forEach(q=>{const y=Y(q[1]);s+=`<text x="${X(q[0])}" y="${y}" style="fill:var(--ink);font-weight:700;paint-order:stroke;stroke:var(--bg);stroke-width:4px" text-anchor="${q[3]||'start'}">${q[2]}</text>`});
 svg.innerHTML=s;svg._m={X,Y,l,r,t,b,W,H}}
