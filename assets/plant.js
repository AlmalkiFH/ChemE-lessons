// ChE Mētis home page: the plant, the question of the day and the lessons by place.
// Data comes from the JSON block that tools/home.py writes into index.html; the drawing is tools/plant.py.
(function () {
'use strict';
const box=document.getElementById('plant-data');if(!box)return;
const {lessons:D,places:P,calls:C,width:PW}=JSON.parse(box.textContent);
const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)],pl=k=>P.find(p=>p.k===k);
const plate=$('#plate'),scr=$('#scr'),still=matchMedia('(prefers-reduced-motion:reduce)').matches,pan=()=>plate.clientWidth>scr.clientWidth+4;
let cur=null,touched=false;
const last=()=>D[D.length-1],at=k=>D.filter(d=>d.p===k).sort((a,b)=>b.n-a.n),url=d=>'lessons/L'+String(d.n).padStart(2,'0')+'.html',many=(n,w)=>n+' '+w+(n===1?'':'s');
const esc=s=>s.replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const row=d=>`<li><a href="${url(d)}"><span>${esc(d.t)}</span><i>${d.r} min</i></a></li>`;
const mark=k=>{$$('#plate .sel').forEach(x=>x.classList.remove('sel'));if(k)$$(`#plate [data-p="${k}"]`).forEach(x=>x.classList.add('sel'));$$('#bar button').forEach(b=>{const on=b.dataset.p===k;b.classList.toggle('on',on);if(on&&k)b.parentElement.scrollTo({left:b.offsetLeft-20,behavior:still?'auto':'smooth'})})};
const centre=(k,smooth)=>scr.scrollTo({left:pl(k).x*plate.clientWidth/PW-scr.clientWidth/2,behavior:smooth&&!still?'smooth':'auto'});
const arrows='<span><button data-s="-1" aria-label="Previous place">←</button><button data-s="1" aria-label="Next place">→</button></span>';
const latest=()=>{const d=last();cur=d.p;mark(cur);$('#cap').className='cap';$('#cap').innerHTML=`<div class="c"><p class="e">Latest lesson, in ${pl(d.p).n.toLowerCase()}</p><h2>${esc(d.t)}</h2><p class="s">${esc(d.s)}</p></div><div class="d"><a class="go" href="${url(d)}">Read, ${d.r} min</a>${d.a?`<a class="lk" href="${url(d)}">Listen</a>`:''}${arrows}</div>`};
const place=(k,move)=>{touched=true;cur=k;mark(k);const p=pl(k),L=at(k);$('#cap').className='cap pl';$('#cap').innerHTML=`<div class="c"><p class="e">${L.length?many(L.length,'lesson'):'Still in pencil'}</p><h2>${p.n}</h2><p class="s">${p.s}</p></div><div class="c"><ol>${L.slice(0,3).map(row).join('')||'<li>No lesson here yet. It gets inked in with its first one.</li>'}</ol>${L.length>3?`<button class="lk" data-all="${k}">All ${L.length} lessons here</button>`:''}</div><div class="d">${arrows}</div>`;if(move&&pan())centre(k,true)};
plate.addEventListener('click',e=>{const g=e.target.closest('.unit,.lab');if(g)place(g.dataset.p)});
plate.addEventListener('keydown',e=>{const g=e.target.closest('.lab');if(g&&(e.key==='Enter'||e.key===' ')){e.preventDefault();place(g.dataset.p)}});
$('#cap').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;if(b.dataset.s){const i=P.findIndex(p=>p.k===cur);place(P[(i+ +b.dataset.s+P.length)%P.length].k,true);const again=$(`#cap [data-s="${b.dataset.s}"]`);again&&again.focus({preventScroll:true})}
 if(b.dataset.all){clear();const t=$(`#cols details[data-p="${b.dataset.all}"]`);t.open=true;t.scrollIntoView({behavior:still?'auto':'smooth',block:'center'})}});
// names to jump by, on screens where the plate scrolls
$('#bar').innerHTML=P.map(p=>`<button data-p="${p.k}">${p.n}</button>`).join('');
$('#bar').addEventListener('click',e=>{const b=e.target.closest('button');if(b)place(b.dataset.p,true)});
const dim=set=>$$('#plate .unit,#plate .lab').forEach(x=>x.classList.toggle('dim',!!set&&!set.has(x.dataset.p)));
// ink: a place is drawn in ink once it holds a lesson
const ink=k=>$$(`#plate [data-p="${k}"]`).forEach(x=>x.classList.remove('raw')),blank=()=>$$('#plate .unit,#plate .lab').forEach(x=>x.classList.add('raw'));
const tally=()=>{const f=new Set(D.map(d=>d.p)).size;$('#cnt').textContent=`${D.length} lessons in ${f} of ${P.length} places.`+(f===P.length?'':f===P.length-1?' The faint one is waiting for its first.':' The faint ones are waiting for their first.')};
let run=0;const draw=async(ms,say)=>{const id=++run,seen=new Set(),S=D.filter(d=>!seen.has(d.p)&&seen.add(d.p));blank();mark(0);touched=false;await new Promise(r=>setTimeout(r,say?700:350));
 for(const d of S){if(id!==run)return;ink(d.p);if(say){$('#cnt').textContent=`${d.d}: ${pl(d.p).n.toLowerCase()}`;if(pan())centre(d.p,true)}await new Promise(r=>setTimeout(r,ms))}
 if(id!==run)return;tally();if(!touched){latest();if(say&&pan())centre(cur,true)}};
$('#rp').onclick=()=>{$('.stage').scrollIntoView({behavior:still?'auto':'smooth',block:'center'});draw(pan()?620:330,true)};
// your call: one question per lesson goes in the pool; the day picks which one shows
const now=new Date();let ci=Math.floor((new Date(now.getFullYear(),now.getMonth(),now.getDate())-new Date(2026,11,22))/864e5);ci=((ci%C.length)+C.length)%C.length;
const ask=()=>{const c=C[ci];$('#cq').textContent=c.q;$('#cw').innerHTML='';$('#co').innerHTML=c.o.map((o,i)=>[Math.random(),`<button data-i="${i}">${esc(o.t)}</button>`]).sort((a,b)=>a[0]-b[0]).map(x=>x[1]).join('');const [a,x,y,r]=c.v;$('#lens').innerHTML=`<svg viewBox="${x-r} ${y-r} ${2*r} ${2*r}"><rect x="${x-r}" y="870" width="${2*r}" height="${2*r}" fill="var(--ground)"/><path class="l" d="M${x-r} 870h${2*r}"/>${$(`#plate .unit[data-a="${a}"] .art`).outerHTML}</svg>`};
$('#co').addEventListener('click',e=>{const b=e.target.closest('button');if(!b||b.disabled)return;const c=C[ci],o=c.o[+b.dataset.i],d=D.find(q=>q.n===c.n);$$('#co button').forEach(x=>{x.disabled=true;x.className=c.o[+x.dataset.i].ok?'y':x===b?'x':''});
 $('#cw').innerHTML=`<p><b>${o.ok?'Good call.':'Look again.'}</b> ${esc(o.w)}</p><div><a class="lk" href="${url(d)}">${esc(d.t)}, ${d.r} min</a><button class="lk" id="more">Another one</button></div>`;$('#more').onclick=()=>{ci=(ci+1)%C.length;ask()}});
// lessons by place: always the same twelve rows, each opening onto its own lessons
let tag='';const keys=()=>{const q=$('#find').value.trim().toLowerCase(),M=D.filter(d=>(!tag||d.g.includes(tag))&&(!q||(d.t+' '+d.s+' '+pl(d.p).n+' '+pl(d.p).s+' '+d.g.join(' ')).toLowerCase().includes(q))).sort((a,b)=>b.n-a.n);
 $('#cols').hidden=!!q;$('#cols').style.display=q?'none':'';$('#hits').hidden=!q;$('#hits').innerHTML=q?M.slice(0,12).map(row).join(''):'';$('#zero').hidden=!(q&&(M.length>12||!M.length));$('#zero').textContent=M.length?`And ${M.length-12} more. Add a word to narrow it.`:'No lesson on that yet.';
 const per=Math.ceil(P.length/3);$('#cols').innerHTML=[0,1,2].map(c=>'<div>'+P.slice(c*per,c*per+per).map(p=>{const L=M.filter(d=>d.p===p.k);return`<details name="k" data-p="${p.k}" class="${L.length?'':'z'}"><summary><span>${p.n}</span><i>${L.length||''}</i></summary><ol class="rows">${L.map(row).join('')||'<li>'+(tag?'Nothing on this subject here yet.':'Waiting for its first lesson.')+'</li>'}</ol></details>`}).join('')+'</div>').join('');dim(tag||q?new Set(M.map(d=>d.p)):null)};
const clear=()=>{$('#find').value='';tag='';$$('#chips button').forEach((x,i)=>x.classList.toggle('on',!i));keys()};
$('#find').addEventListener('input',keys);$('#chips').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;tag=b.dataset.t;$$('#chips button').forEach(x=>x.classList.toggle('on',x===b));keys()});
const fill=()=>{run++;blank();new Set(D.map(d=>d.p)).forEach(ink);tally();$('#rec').innerHTML=D.slice(-5).reverse().map(row).join('');clear();latest();centre(cur)};
if(C.length)ask();else $('.call').hidden=true;fill();if(!still)draw(85,false);
})();
