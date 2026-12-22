// ChE Mētis home page: the plant, the question of the day and the lessons by place.
// Data comes from the JSON block that tools/home.py writes into index.html; the drawing is tools/plant.py.
(function () {
'use strict';
const box=document.getElementById('plant-data');if(!box)return;
const {lessons:D,places:P,calls:C,width:PW}=JSON.parse(box.textContent);
const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)],pl=k=>P.find(p=>p.k===k);
const plate=$('#plate'),scr=$('#scr'),still=matchMedia('(prefers-reduced-motion:reduce)').matches,pan=()=>plate.clientWidth>scr.clientWidth+4;
const pw=$('#pw'),hero=$('#hero'),wide=()=>innerWidth>=1180;
let cur=null,touched=false,near=null;
const last=()=>D[D.length-1],at=k=>D.filter(d=>d.p===k).sort((a,b)=>b.n-a.n),url=d=>'lessons/L'+String(d.n).padStart(2,'0')+'.html',many=(n,w)=>n+' '+w+(n===1?'':'s');
const esc=s=>s.replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const row=d=>`<li><a href="${url(d)}"><span>${esc(d.t)}</span><i>${d.r} min</i></a></li>`;
// the row of buttons: the chosen one in the middle, never past either end (an iPhone's smooth scroll can stop beyond the end)
const slide=smooth=>{const r=$('#bar'),b=r.querySelector('.on');if(!b||!r.clientWidth)return;const end=Math.max(0,r.lastElementChild.offsetLeft+r.lastElementChild.offsetWidth+20-r.clientWidth),x=Math.round(Math.min(end,Math.max(0,b.offsetLeft+b.offsetWidth/2-r.clientWidth/2)));
 if(smooth&&!still){r.scrollTo({left:x,behavior:'smooth'});clearTimeout(slide.t);slide.t=setTimeout(()=>{if(r.scrollLeft>end)r.scrollLeft=end},700)}else r.scrollLeft=x};
const mark=k=>{$$('#plate .sel').forEach(x=>x.classList.remove('sel'));if(k)$$(`#plate [data-p="${k}"]`).forEach(x=>x.classList.add('sel'));$$('#bar button').forEach(b=>{const on=b.dataset.p===k;b.classList.toggle('on',on)});if(k)slide(touched)};
const centre=(k,smooth)=>scr.scrollTo({left:pl(k).x*plate.clientWidth/PW-scr.clientWidth/2,behavior:smooth&&!still?'smooth':'auto'});
const arrows='<span><button data-s="-1" aria-label="Previous place">←</button><button data-s="1" aria-label="Next place">→</button></span>';
// wide screens: a chosen place is magnified; the title and sky step back
const TALL=['distillation','gas','relief','reactors','heat'];
let mv=0;const zoom=k=>{if(wide()&&!still&&k!==near){hero.classList.add('moving');clearTimeout(mv);mv=setTimeout(()=>hero.classList.remove('moving'),920)}near=k;hero.classList.toggle('zoom',!!k);$('#whole').hidden=!k;if(!k){plate.style.transform='';return}
 const W=scr.clientWidth,s=TALL.includes(k)?1.7:2.05,x=Math.min(0,Math.max(W-W*s,W/2-pl(k).x/PW*W*s));plate.style.transform=`translateX(${x}px) scale(${s})`};
const caption=(cls,html)=>{const c=$('#cap');if(c.className===cls&&c.innerHTML===html)return;c.className=cls;c.innerHTML=html;if(!still&&touched)[...c.children].forEach((x,i)=>x.animate([{opacity:0,transform:'translateY(10px)'},{opacity:1,transform:'none'}],{duration:420,delay:i*60,easing:'cubic-bezier(.16,.74,.16,1)',fill:'backwards'}))};
const latest=()=>{const d=last();cur=d.p;zoom(null);mark(cur);caption('cap',`<div class="c"><p class="e">Latest lesson, in ${pl(d.p).n.toLowerCase()}</p><h2>${esc(d.t)}</h2><p class="s">${esc(d.s)}</p></div><div class="d"><a class="go" href="${url(d)}">Read, ${d.r} min</a>${d.a?`<a class="lk" href="${url(d)}">Listen</a>`:''}${arrows}</div>`)};
const place=(k,move)=>{touched=true;cur=k;if(wide())zoom(k);mark(k);const p=pl(k),L=at(k);caption('cap pl',`<div class="c"><p class="e">${L.length?many(L.length,'lesson'):'Still in pencil'}</p><h2>${p.n}</h2><p class="s">${p.s}</p></div><div class="c"><ol>${L.slice(0,3).map(row).join('')||'<li>No lesson here yet. It gets inked in with its first one.</li>'}</ol>${L.length>3?`<button class="lk" data-all="${k}">All ${L.length} lessons here</button>`:''}</div><div class="d">${arrows}</div>`);if(move&&pan())centre(k,true)};
plate.addEventListener('click',e=>{const g=e.target.closest('.unit,.lab');if(g)near===g.dataset.p?latest():place(g.dataset.p);else if(near)latest()});
$('#whole').onclick=latest;addEventListener('keydown',e=>{if(e.key==='Escape'&&near)latest()});addEventListener('resize',()=>zoom(wide()?near:null));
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
let run=0;const draw=async()=>{const id=++run,ms=pan()?620:330,seen=new Set(),S=D.filter(d=>!seen.has(d.p)&&seen.add(d.p)),wait=t=>new Promise(r=>setTimeout(r,t));
 $$('.ghost').forEach(x=>x.remove());zoom(null);blank();mark(0);touched=false;pw.classList.remove('replay','seen-before','first');void pw.offsetWidth;pw.classList.add('replay');await wait(700);
 for(const d of S){if(id!==run)return;ink(d.p);$('#cnt').textContent=`${d.d}: ${pl(d.p).n.toLowerCase()}`;if(pan())centre(d.p,true);await wait(ms)}
 if(id!==run)return;tally();if(!touched){latest();if(pan())centre(cur,true)}};
$('#rp').onclick=()=>{scrollTo({top:0,behavior:still?'auto':'smooth'});draw()};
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
// ---- one scene: where the sun or the moon stands now, and the moon's real phase
const dark=()=>{const t=document.documentElement.dataset.theme;return t?t==='dark':matchMedia('(prefers-color-scheme:dark)').matches};
const orb=()=>{const n=new Date(),h=n.getHours()+n.getMinutes()/60,d=dark();let t=d?((h+6)%24)/12:(h-6)/12;if(t<0||t>1)t=.66;t=Math.min(.93,Math.max(.07,t));
 $('#orb').style.left=(innerWidth<761?20+60*t:10+80*t)+'%';const S=$('.mast .sub'),f=S.offsetTop+S.offsetHeight;$('#orb').style.top=f+4+(1-Math.sin(Math.PI*t))*$('#orb').offsetHeight*.62+'px';
 const p=(((n-Date.UTC(2000,0,6,18,14))/864e5)%29.530588)/29.530588,rx=Math.abs(Math.cos(2*Math.PI*p))*50,w=p<.5;
 $('#moon').setAttribute('d',d?`M0 -50A50 50 0 0 ${w?0:1} 0 50A${rx} 50 0 0 ${w?(p<.25?0:1):(p>.75?1:0)} 0 -50Z`:'')};
orb();new MutationObserver(orb).observe(document.documentElement,{attributes:true,attributeFilter:['data-theme']});matchMedia('(prefers-color-scheme:dark)').addEventListener('change',orb);setInterval(orb,3e5);

// ---- the line: one pipe from the plant through every section, filled down to where you are reading
const line=$('#line');let T=null,len=0,ticking=false;
const bend=(P,r)=>P.map((p,i)=>{if(!i)return`M${p[0]} ${p[1]}`;const n=P[i+1];if(!n)return`L${p[0]} ${p[1]}`;const a=P[i-1],k=(u,v)=>{const l=Math.hypot(u[0]-v[0],u[1]-v[1])||1,q=Math.min(r,l/2);return[v[0]+(u[0]-v[0])*q/l,v[1]+(u[1]-v[1])*q/l]},s=k(a,p),e=k(n,p);return`L${s[0]} ${s[1]}Q${p[0]} ${p[1]} ${e[0]} ${e[1]}`}).join('');
const build=()=>{const R=pw.getBoundingClientRect(),W=R.width,top=e=>e.getBoundingClientRect().top-R.top,small=W<761,call=$('.call'),foot=$('#foot');if(!W||call.hidden){line.innerHTML='';T=null;return}
 const c0=W>1200?(W-1200)/2+20:20,X=small?10:Math.max(c0/2,c0-44),XR=W-X,w=small?7:11,bar=$('#bar'),y0=bar.offsetHeight?top(bar)+bar.offsetHeight+9:top(hero)+hero.offsetHeight+12,ct=top(call),cb=ct+call.offsetHeight,l=$('#lens').getBoundingClientRect(),r=l.width/2+(small?5:7),cx=l.left-R.left+l.width/2,cy=l.top-R.top+l.height/2,
  one=Math.abs(cx-W/2)<6,nt=top($('.new')),tw=small?104:150,th=small?34:46,ty=top(foot)+foot.offsetHeight-62;
 const A=[[X,y0],[X,ct],[cx,ct],[cx,cy-r]],B=one?[[cx-r,cy],[X,cy],[X,ty],[W/2-tw/2,ty]]:[[cx,cy+r],[cx,cb],[X,cb],[X,nt],[XR,nt],[XR,ty],[W/2+tw/2,ty]];
 const run=P=>P.slice(1).reduce((s,p,i)=>s+Math.abs(p[0]-P[i][0])+Math.abs(p[1]-P[i][1]),0),la=run(A),lb=run(B),ring=one?90:140;
 T={la,lb,ring,all:la+ring+lb,A,B,cy,r,off:R.top+scrollY};
 const three=(d,L,c)=>`<path class="po" d="${d}" stroke-width="${w}"/><path class="pi" d="${d}" stroke-width="${w-3.4}"/><path class="run" data-r="${c}" d="${d}" stroke-width="${w-3.4}" pathLength="${L}" stroke-dasharray="${L} ${L+9}" stroke-dashoffset="${L}"/>`;
 const fl=(x,y,v)=>v?`<rect class="fl" x="${x-w*.95}" y="${y-2}" width="${w*1.9}" height="4"/>`:`<rect class="fl" x="${x-2}" y="${y-w*.95}" width="4" height="${w*1.9}"/>`;
 const valve=(x,y,at)=>`<g class="v" data-at="${at}" transform="translate(${x} ${y}) scale(${small?.62:1})">${small?'':'<path class="hw" d="M-17 -8V8"/><path class="hw0" stroke="var(--ink)" stroke-width="1.8" d="M0 0H-17"/>'}<path class="vb" d="M-9 -13L9 13H-9L9 -13Z"/></g>`;
 const v1=(y0+ct)/2,i2=one?1:2,v2=(B[i2][1]+B[i2+1][1])/2,cum=run(B.slice(0,i2+1));
 line.innerHTML=three(bend(A,small?10:18),la,'a')+three(bend(B,small?10:18),lb,'b')+`<circle class="po" cx="${cx}" cy="${cy}" r="${r}" stroke-width="${w}"/><circle class="pi" cx="${cx}" cy="${cy}" r="${r}" stroke-width="${w-3.4}"/><circle class="run" data-r="c" cx="${cx}" cy="${cy}" r="${r}" stroke-width="${w-3.4}" pathLength="100" stroke-dasharray="100 109" stroke-dashoffset="100" transform="rotate(-90 ${cx} ${cy})"/>`
  +fl(X,y0+3,1)+fl(cx,cy-r-w*.7,1)+(one?fl(cx-r-w*.7,cy,0):fl(cx,cy+r+w*.7,1))+valve(X,v1,v1-y0)+valve(X,v2,la+ring+cum+Math.abs(v2-B[i2][1]))
  +`<clipPath id="tkc"><rect x="${W/2-tw/2}" y="${ty-th/2}" width="${tw}" height="${th}" rx="${th*.42}"/></clipPath><path class="fl" d="M${W/2-tw*.3} ${ty+th/2-4}h14l4 20h-22zM${W/2+tw*.3} ${ty+th/2-4}h-14l-4 20h22z"/><rect class="tk" x="${W/2-tw/2}" y="${ty-th/2}" width="${tw}" height="${th}" rx="${th*.42}"/><g clip-path="url(#tkc)"><rect class="lv" x="${W/2-tw/2}" y="${ty-th*.28}" width="${tw}" height="${th}" style="transition:transform 1.8s cubic-bezier(.3,.05,.12,1)"/></g><rect class="tk" style="fill:none" x="${W/2-tw/2}" y="${ty-th/2}" width="${tw}" height="${th}" rx="${th*.42}"/><path class="po" stroke-width="1.6" d="M${W/2-tw*.8} ${ty+th/2+16}H${W/2+tw*.8}"/>`;
 T.a=line.querySelector('[data-r=a]');T.b=line.querySelector('[data-r=b]');T.c=line.querySelector('[data-r=c]');T.v=[...line.querySelectorAll('.v')];T.lv=line.querySelector('.lv');T.th=th;paint();go()};
const goal=()=>{if(innerHeight+scrollY>=document.documentElement.scrollHeight-4)return T.all;const Y=scrollY-T.off+innerHeight*.64;let s=0;
 const walk=P=>{for(let i=1;i<P.length;i++){const a=P[i-1],b=P[i],v=b[1]-a[1];if(!v){if(Y<a[1])return false;s+=Math.abs(b[0]-a[0])}else if(v>0){if(Y<b[1]){s+=Math.max(0,Y-a[1]);return false}s+=v}else s-=v}return true};
 if(!walk(T.A))return s;const f=Math.min(1,Math.max(0,(Y-T.cy+T.r)/(T.r)));if(f<1)return s+f*T.ring;s+=T.ring;walk(T.B);return s};
const paint=()=>{const c=(v,m)=>Math.min(m,Math.max(0,v));T.a.style.strokeDashoffset=T.la-c(len,T.la);T.c.style.strokeDashoffset=100-c((len-T.la)/T.ring*100,100);T.b.style.strokeDashoffset=T.lb-c(len-T.la-T.ring,T.lb);
 T.v.forEach(v=>v.classList.toggle('on',len>=+v.dataset.at));T.lv.style.transform=`translateY(${len>=T.all-3?0:T.th*.8}px)`};
const step=()=>{if(!T){ticking=false;return}const g=goal(),d=g-len;len=still||Math.abs(d)<.6?g:len+Math.sign(d)*Math.min(Math.abs(d)*.11+.4,Math.abs(d));paint();if(Math.abs(g-len)>.5)requestAnimationFrame(step);else ticking=false};
const go=()=>{if(!ticking){ticking=true;requestAnimationFrame(step)}};
pw.classList.add('lined');

// ---- scrolling: older browsers get the setting title from here (newer ones do it in CSS)
const css=CSS.supports('animation-timeline: scroll()');
addEventListener('scroll',()=>{go();if(!css&&!still&&scrollY<1200){$('.mast').style.transform=`translateY(${scrollY*.46}px)`;$('#orb').style.transform=`translateY(${scrollY*.3}px)`}},{passive:true});
scr.addEventListener('scroll',()=>{if(!still)$('.sky').style.translate=(-scr.scrollLeft*.05)+'px 0'},{passive:true});
if(document.fonts)document.fonts.ready.then(()=>slide());addEventListener('load',()=>slide());addEventListener('pageshow',()=>slide());
let q=0;new ResizeObserver(()=>{cancelAnimationFrame(q);q=requestAnimationFrame(build)}).observe(pw);addEventListener('resize',()=>{cancelAnimationFrame(q);q=requestAnimationFrame(()=>{orb();build()})});
// parts of the plant that are off screen stand still
const off=new IntersectionObserver(E=>E.forEach(e=>e.target.classList.toggle('far',!e.isIntersecting)),{rootMargin:'60px'});$$('#plate .life .unit').forEach(x=>off.observe(x));
new IntersectionObserver(e=>hero.classList.toggle('rest',!e[0].isIntersecting)).observe(hero);

const fill=()=>{const has=new Set(D.map(d=>d.p));P.forEach(p=>{if(!has.has(p.k))$$(`#plate [data-p="${p.k}"]`).forEach(x=>x.classList.add('raw'))});tally();$('#rec').innerHTML=D.slice(-5).reverse().map(row).join('');clear();latest();centre(cur)};
if(C.length)ask();else $('.call').hidden=true;fill();
if(still)pw.classList.remove('first');else{
 let before=false;try{before=!!sessionStorage.getItem('ej-plant');sessionStorage.setItem('ej-plant','1')}catch(_){}
 if(before)pw.classList.remove('first');
 else{const g=$('#plate .still').cloneNode(true);g.setAttribute('class','ghost');g.setAttribute('aria-hidden','true');g.querySelectorAll('.unit,.lab').forEach(x=>{x.classList.remove('sel');x.classList.add('raw')});plate.append(g);
  const end=()=>{g.remove();pw.classList.remove('first');pw.classList.add('seen-before')};$('.nib').addEventListener('animationend',()=>setTimeout(end,700),{once:true})}
 const seen=new IntersectionObserver(E=>E.forEach(e=>{if(e.isIntersecting){e.target.classList.add('seen');seen.unobserve(e.target)}}),{rootMargin:'0px 0px -7% 0px'});
 const rv=['.call h2','#cq','#co','.kh','#chips','#cols','.new > div'].flatMap($$);rv.forEach((x,i)=>{x.classList.add('rv');x.style.setProperty('--d',(x.matches('#cq,#chips,.new > div + div')?.09:x.matches('#co,#cols')?.18:0)+'s')});
 pw.classList.add('mo');rv.concat($('#lens')).forEach(x=>seen.observe(x));
}
build();
})();
