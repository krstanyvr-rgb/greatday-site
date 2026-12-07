if('scrollRestoration' in history&&!location.hash)history.scrollRestoration='manual';
{
const top=document.getElementById('top');
if(top&&!document.body.classList.contains('home'))top.classList.add('solid');

// finish pickers recolour the illustration
document.querySelectorAll('.picks').forEach(row=>{
  const art=document.getElementById(row.dataset.for);
  row.querySelectorAll('.set').forEach(set=>{
    const btns=[...set.querySelectorAll('.sw')];
    const all=btns.map(b=>b.dataset.cls).filter(Boolean);
    const apply=b=>{
      btns.forEach(x=>x.setAttribute('aria-pressed',x===b));
      (b.dataset.vars||'').split(';').filter(Boolean).forEach(p=>{const [k,v]=p.split('=');art.style.setProperty(k,v)});
      all.forEach(c=>art.classList.remove(c));
      if(b.dataset.cls)art.classList.add(b.dataset.cls);
    };
    btns.forEach(b=>b.addEventListener('click',()=>apply(b)));
    apply(btns[0]);
  });
});

// quote form
const form=document.getElementById('form');
if(form){
  const err=document.getElementById('err'),big=document.getElementById('big'),ph=document.getElementById('ph'),photos=document.getElementById('photos');
  const nx=document.getElementById('next');
  if(nx&&/^https?:/.test(location.href)&&!location.hostname.endsWith('claude.ai')&&!location.hostname.endsWith('claudeusercontent.com'))nx.value=new URL('../thanks/',location.href).href;
  const pre=()=>{const h=location.hash.slice(1);if(h)form.querySelectorAll('input[data-k]').forEach(i=>{if(i.dataset.k===h)i.checked=true})};
  pre();addEventListener('hashchange',pre);
  photos.addEventListener('change',()=>{const n=photos.files.length;ph.textContent=n?`${n} photo${n>1?'s':''} added`:'Add photos of the space'});
  form.addEventListener('submit',e=>{
    const f=new FormData(form);let size=0;for(const x of photos.files)size+=x.size;
    const bad=!String(f.get('Name')).trim()||!String(f.get('Contact')).trim();
    err.style.display=bad?'block':'none';big.style.display=size>10e6?'block':'none';
    if(bad||size>10e6){e.preventDefault();return}
    form.querySelector('button[type=submit]').textContent='Sending...';
  });
}

// price calculator
let inView=false;
const fmt=v=>'$'+Math.round(v).toLocaleString('en-CA');
const MIN=129;
const sfx=u=>u==='per foot'?' ft':u==='per sq ft'?' sq ft':'';
const ests=[...document.querySelectorAll('.est')];
const bar=document.getElementById('ebar');
const save=d=>{try{localStorage.setItem('gdEst',JSON.stringify(d))}catch(e){}};
const load=()=>{try{return JSON.parse(localStorage.getItem('gdEst')||'null')}catch(e){return null}};
ests.forEach(est=>{
  const rows=[...est.querySelectorAll('.er')],tot=est.querySelector('.tot'),list=est.querySelector('.tlist'),note=est.querySelector('.tnote');
  const tabs=[...est.querySelectorAll('.etabs button')];
  tabs.forEach(t=>t.addEventListener('click',()=>{tabs.forEach(x=>x.setAttribute('aria-selected',x===t));est.querySelectorAll('.eg').forEach(g=>g.hidden=g.dataset.k!==t.dataset.k)}));
  const prev=load();
  if(prev&&prev.q)rows.forEach(r=>{const v=prev.q[r.dataset.name];if(v)r.querySelector('input').value=v});
  const calc=()=>{
    let sum=0;const items=[],q={};
    rows.forEach(r=>{const i=r.querySelector('input');let v=Math.max(0,parseFloat(i.value)||0);if(String(v)!==i.value&&i!==document.activeElement)i.value=v;const p=+r.dataset.p;r.classList.toggle('has',v>0);if(v>0){sum+=v*p;q[r.dataset.name]=v;items.push({n:r.dataset.name,v,u:r.dataset.unit,t:v*p})}});
    tabs.forEach(t=>{const c=est.querySelectorAll(`.eg[data-k="${t.dataset.k}"] .er.has`).length;const b=t.querySelector('i');b.textContent=c;b.classList.toggle('on',c>0)});
    const shown=sum>0?Math.max(sum,MIN):0;
    tot.textContent=fmt(shown);
    note.textContent=sum>0?(sum<MIN?'Smallest job is '+fmt(MIN)+'.':'Final price in writing after photos.'):'Add what you need. Smallest job '+fmt(MIN)+'.';
    list.innerHTML='';items.forEach(it=>{const li=document.createElement('li');const a=document.createElement('span');a.textContent=`${it.n} x ${it.v}${sfx(it.u)}`;const b=document.createElement('span');b.textContent=fmt(it.t);li.append(a,b);list.append(li)});
    save({q,items,total:shown});
    if(bar){bar.querySelector('.tot').textContent=fmt(shown);bar.dataset.has=shown>0?'1':''}
    vis();
  };
  rows.forEach(r=>{const i=r.querySelector('input'),st=+r.dataset.step;
    r.querySelector('.pl').addEventListener('click',()=>{i.value=(parseFloat(i.value)||0)+st;calc()});
    r.querySelector('.m').addEventListener('click',()=>{i.value=Math.max(0,(parseFloat(i.value)||0)-st);calc()});
    i.addEventListener('input',calc);i.addEventListener('blur',calc);});
  calc();
});
// sticky bar shows when there is a total and the calculator summary is off screen
function vis(){if(!bar)return;const hero=document.querySelector('.hero');const past=!hero||scrollY>hero.offsetHeight*.7;const show=bar.dataset.has&&!inView&&past;bar.hidden=false;bar.classList.toggle('off',!show)}
if(bar&&ests.length){addEventListener('scroll',vis,{passive:true});const io=new IntersectionObserver(es=>{inView=es.some(e=>e.isIntersecting);vis()},{threshold:.15});ests.forEach(e=>io.observe(e.querySelector('.et')));}
// quote page summary
const sumBox=document.getElementById('sum');
if(sumBox){const d=load(),f=document.getElementById('estf');
  const paint=d=>{if(!d||!d.total){sumBox.hidden=true;if(f)f.value='';return}sumBox.hidden=false;sumBox.querySelector('.tot').textContent=fmt(d.total);const ul=sumBox.querySelector('.tlist');ul.innerHTML='';d.items.forEach(it=>{const li=document.createElement('li');const a=document.createElement('span');a.textContent=`${it.n} x ${it.v}${sfx(it.u)}`;const b=document.createElement('span');b.textContent=fmt(it.t);li.append(a,b);ul.append(li)});if(f)f.value=fmt(d.total)+' target. '+d.items.map(it=>`${it.n} x ${it.v}${sfx(it.u)}`).join(', ')};
  paint(d);document.getElementById('clr').addEventListener('click',()=>{try{localStorage.removeItem('gdEst')}catch(e){}paint(null)});}

// house
const hw=document.getElementById('hwrap');
if(hw){const D=JSON.parse(document.getElementById('hdata').textContent),svg=hw.querySelector('svg.house'),panel=document.getElementById('hpanel');
  const P=s=>{const sp=document.createElement('span');sp.textContent=s;return sp};
  const full=svg.getAttribute('viewBox').split(' ').map(Number),reset=hw.querySelector('.hreset');let cur=full.slice(),anim=0;
  const zoom=to=>{const from=cur.slice(),t0=performance.now();cancelAnimationFrame(anim);const step=t=>{let p=Math.min(1,(t-t0)/650);p=1-Math.pow(1-p,3);cur=from.map((v,i)=>v+(to[i]-v)*p);svg.setAttribute('viewBox',cur.map(v=>v.toFixed(1)).join(' '));if(p<1)anim=requestAnimationFrame(step)};anim=requestAnimationFrame(step)};
  const mob=()=>matchMedia('(max-width:900px)').matches;
  reset.addEventListener('click',()=>{zoom(full);reset.hidden=true});
  const sel=(k,user)=>{const d=D[k];if(!d)return;if(user&&mob()){zoom(d.z.split(' ').map(Number));reset.hidden=false}svg.classList.add('sel');svg.querySelectorAll('.item').forEach(g=>g.classList.toggle('on',g.dataset.k===k));
    hw.querySelectorAll('.hl,.hchips button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.k===k));
    panel.innerHTML='';const a=document.createElement('div');a.className='pt';const h=document.createElement('h3');h.textContent=d.n;const s=document.createElement('p');s.className='say';s.textContent=d.s;a.append(h,s);
    const f=document.createElement('p');f.className='from';f.textContent=d.f;
    const pb=document.createElement('div');pb.className='pb';const b1=document.createElement('a');b1.className='btn';b1.href=d.u;b1.textContent='See prices';const b2=document.createElement('a');b2.className='btn line';b2.href='quote/index.html#'+k;b2.textContent='Get a quote';pb.append(b1,b2);
    panel.append(a,f,pb);panel.classList.remove('swap');void panel.offsetWidth;panel.classList.add('swap');
    if(user){const row=hw.querySelector('.hchips'),chip=row&&row.querySelector(`button[data-k="${k}"]`);if(chip&&row.scrollWidth>row.clientWidth)row.scrollTo({left:chip.offsetLeft-(row.clientWidth-chip.offsetWidth)/2,behavior:'smooth'})}};
  svg.querySelectorAll('.item').forEach(g=>g.addEventListener('click',()=>sel(g.dataset.k,true)));
  hw.querySelectorAll('.hl,.hchips button').forEach(b=>b.addEventListener('click',()=>sel(b.dataset.k,true)));
  hw.querySelectorAll('.hl').forEach((b,i)=>b.style.setProperty('--d',(.6+i*.05).toFixed(2)));
  sel('decks');
}
// live map
const lm=document.querySelector('.map.live');
if(lm){const io2=new IntersectionObserver(es=>{es.forEach(e=>{if(e.isIntersecting){lm.classList.add('in');io2.disconnect()}})},{threshold:.3});io2.observe(lm)}
// rotating hero word, letters get lowered in like a crane drop and the old word falls away
const rot=document.getElementById('rot');
if(rot){const W=['Carpentry','Decks','Shelving','Fences','Cabinets','Trim','Stairs','Flooring','Doors','Pergolas','Framing','Repairs'];let i=0;
  const build=(w,cls)=>{rot.setAttribute('aria-label',w);const rw=document.createElement('span');rw.className='rw';rw.setAttribute('aria-hidden','true');[...w].forEach((ch,n)=>{const s=document.createElement('span');s.className='l '+cls;s.style.setProperty('--i',n);s.textContent=ch;rw.append(s)});rot.replaceChildren(rw);return rw};
  build(W[0],'in');
  if(!matchMedia('(prefers-reduced-motion: reduce)').matches){
    const tick=()=>{const ls=rot.querySelectorAll('.l');ls.forEach(l=>{l.classList.remove('in');l.classList.add('out')});
      setTimeout(()=>{i=(i+1)%W.length;rot.style.width=rot.getBoundingClientRect().width+'px';const rw=build(W[i],'in');void rot.offsetWidth;rot.style.width=rw.getBoundingClientRect().width+'px';
        setTimeout(()=>{rot.style.width=''},560);setTimeout(tick,2600)},380+ls.length*28)};
    setTimeout(tick,3200)}
}
}
