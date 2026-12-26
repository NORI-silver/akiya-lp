// /homes/ のさがす画面と、物件ごとのくわしい表示。言葉はページの #tx から読む（3つの言語で同じファイル）。
// 条件と開いている物件はURLに残す（共有できる）。保存した物件はこの端末だけに置く
(async()=>{
const $=i=>document.getElementById(i),T=JSON.parse($('tx').textContent);
const [NO,KIND,CITY,PRICE,YEAR,FLOOR,LOT,LAYOUT,RENT,PARK,URL,X,PIC]=Array(13).keys();
const f=(s,o)=>s.replace(/\{(\w+)\}/g,(_,k)=>o[k]),num=n=>n.toLocaleString('en-US'),yen=n=>'¥'+num(n),sep=T.lang==='en'?', ':'、';
const key=h=>`${D.cities[h[CITY]][5]}-${h[NO]}-${'brl'[h[KIND]]}`;
const STEP=24;let D,shown=STEP,saved=new Set(),pushed=false,opener;
try{saved=new Set(JSON.parse(localStorage.getItem('akiya-homes')||'[]'))}catch{}
// ---- 条件。NUM は選ぶ箱、FLAG はチェック。物件の情報が無いときは、その条件に合わないものとして扱う
const PR=[[1e6,3e6,5e6,1e7,2e7,3e7],[3e4,5e4,8e4,1e5],[1e6,3e6,5e6,1e7,2e7]],NUM={
  min:{o:()=>PR[S.type],t:(h,v)=>h[PRICE]!=null&&h[PRICE]>=v,l:v=>f(T.more,{p:yen(v)+(S.type===1?T.month:'')})},
  max:{o:()=>PR[S.type],t:(h,v)=>h[PRICE]!=null&&h[PRICE]<=v,l:v=>f(T.less,{p:yen(v)+(S.type===1?T.month:'')})},
  rooms:{o:()=>[2,3,4,5,6,8],t:(h,v)=>parseInt(h[LAYOUT])>=v,l:v=>f(T.roomsL,{n:v}),house:1},
  year:{o:()=>[1982,1990,2000,2010],t:(h,v)=>h[YEAR]>=v,l:v=>f(T.yearL,{n:v}),house:1},
  floor:{o:()=>[50,80,100,150,200],t:(h,v)=>h[FLOOR]>=v,l:v=>f(T.floorL,{p:m2(v)}),house:1},
  lot:{o:()=>[100,200,300,500,1000],t:(h,v)=>h[LOT]>=v,l:v=>f(T.lotL,{p:m2(v)})},
  walk:{o:()=>[10,20,30],t:(h,v)=>h[X].st?.[1]==='w'&&h[X].st[2]<=v,l:v=>f(T.walkL,{n:v})}};
const FLAG={photo:h=>h[PIC].length>0,park:h=>h[PARK]===1||!!h[X].pn,wat:h=>!!h[X].wt&&h[X].wt!=='l',flush:h=>h[X].tl==='f',sew:h=>h[X].sw==='p'||h[X].sw==='t',rep:h=>h[X].rp===0||h[X].rp===1,nego:h=>!!h[X].ng,added:h=>isNew(h),nohaz:h=>!h[X].ls&&!h[X].fd,nolim:h=>!h[X].zn&&!h[X].nr&&!h[X].nh,nofarm:h=>!h[X].fm},HOUSE=['flush','sew','rep','park'];
const S={type:0,pref:new Set,city:new Set,q:'',sort:'low',saved:false,fl:new Set,min:0,max:0,rooms:0,year:0,floor:0,lot:0,walk:0};
const isNew=h=>!!h[X].d&&new Date(D.checked)-new Date(h[X].d)<14*864e5;
const inArea=h=>{const c=D.cities[h[CITY]];if(!S.pref.size)return true;if(!S.pref.has(c[0]))return false;const t=towns[c[0]].filter(i=>S.city.has(D.cities[i][5]));return !t.length||t.includes(h[CITY])};
const norm=s=>s.normalize('NFKC').toLowerCase();
const word=h=>{const w=norm(S.q).split(/\s+/).filter(Boolean);return w.every(x=>text(h).includes(x))};
const texts=new Map,text=h=>{let t=texts.get(h);if(!t){const c=D.cities[h[CITY]];texts.set(h,t=norm([T.pref[c[0]],D.pref[c[0]],c[1],c[2],h[X].a,h[NO],h[X].st?.[0]].filter(Boolean).join(' ')))}return t};
// skip に書いた条件だけを外して調べる（選んだら何件になるかを出すため）
const off=k=>S.type===2&&(NUM[k]?.house||HOUSE.includes(k));
const ok=(h,skip)=>h[KIND]===S.type&&(skip==='area'||inArea(h))&&(!S.q||word(h))&&Object.keys(NUM).every(k=>k===skip||!S[k]||off(k)||NUM[k].t(h,S[k]))&&[...S.fl].every(k=>k===skip||off(k)||FLAG[k](h));
const count=(skip,t)=>D.homes.reduce((n,h)=>n+(ok(h,skip)&&(!t||t(h))?1:0),0);
const el=(t,c,x)=>{const e=document.createElement(t);if(c)e.className=c;if(x!=null)e.append(x);return e};
const ja=x=>{const e=el('span','',x);e.lang='ja';return e};
const m2=n=>num(Math.round(n))+' m²'+(T.sqft?` (${num(Math.round(n*10.7639))} sq ft)`:T.tsubo?`（${num(Math.round(n*.3025*10)/10)} 坪）`:'');
const place=h=>{const c=D.cities[h[CITY]];return T.lang==='en'?`${c[1]}, ${T.pref[c[0]]}`:`${T.pref[c[0]]} ${c[2]}`};
function price(h){const r=h[PRICE]==null&&h[RENT],p=el('div','pr',r?yen(r):h[PRICE]==null?T.ask:yen(h[PRICE]));if(r||h[KIND]===1&&h[PRICE]!=null)p.append(el('small','',T.month));return p}
function where(h){const c=D.cities[h[CITY]],a=h[X].a,p=el('p','pl',place(h)+' ');if(T.lang==='en')p.append(ja(c[2]+(a?' '+a:'')));else if(a)p.append(ja(a));return p}
function saver(h){const b=el('button','sv'),x=place(h)+' '+h[NO];b.type='button';b.dataset.k=key(h);
  const set=()=>{const on=saved.has(key(h));b.textContent=on?T.saved:T.save;b.setAttribute('aria-pressed',on);b.setAttribute('aria-label',f(on?T.unsaveOne:T.saveOne,{x}))};
  set();b.addEventListener('sync',set);b.onclick=()=>{const k=key(h);saved.has(k)?saved.delete(k):saved.add(k);try{localStorage.setItem('akiya-homes',JSON.stringify([...saved]))}catch{}
    document.querySelectorAll('.sv').forEach(e=>e.dataset.k===k&&e.dispatchEvent(new Event('sync')));tools();if(S.saved&&!$('dt').open)draw()};return b}
function rows(list){const dl=el('dl');for(const [k,v] of list)if(v!=null)dl.append(el('dt','',k),el('dd','',v));return dl}
function img(h,i,c){const m=el('img',c);m.loading='lazy';m.decoding='async';m.alt=f(T.alt,{x:place(h)+' '+h[NO],i:i+1,n:h[PIC].length});m.src=`/photos/${h[PIC][i]}.webp`;return m}
function card(h){
  const li=el('li'),ac=el('div','ac'),o=el('button','op',T.open);o.type='button';o.setAttribute('aria-label',`${T.open}${T.lang==='en'?': ':'：'}${place(h)} ${h[NO]}`);
  o.onclick=()=>openHome(h,o);ac.append(o,saver(h));const p=h[PIC],b=el('div','phb');
  if(p.length){const g=img(h,0,'ph');g.onclick=()=>openHome(h,o);b.append(g);if(p.length>1)b.append(el('span','pn',f(T.photos,{n:p.length})))}else b.append(el('div','ph',T.noPhoto));
  if(isNew(h))b.append(el('span','nw',T.isNew));
  li.append(b,price(h),where(h),rows([[T.orRent,h[RENT]&&h[PRICE]!=null?yen(h[RENT])+T.month:null],[T.layout,h[LAYOUT]],[T.built,h[YEAR]&&String(h[YEAR])],[T.floor,h[FLOOR]&&m2(h[FLOOR])],[T.lot,h[LOT]&&m2(h[LOT])],[T.near,station(h)]]),ac);return li}
const station=h=>{const x=h[X];if(!x.st)return null;const [a,b]=f(T.st[x.st[1]],{s:'\n',n:x.st[2]}).split('\n'),s=el('span');s.append(a,ja(x.st[0]),b);return s};
function openHome(h,o){opener=o;const q=new URLSearchParams(location.search);q.set('home',key(h));history.pushState(null,'','?'+q);pushed=true;show(h)}
// くわしい表示。ページに書かれていないことは、日本語の問い合わせ文に質問として入れる
function show(h){
  const x=h[X],c=D.cities[h[CITY]],land=h[KIND]===2,d=$('dt'),box=el('div','in'),ac=el('div','ac'),z=el('button','',T.close),miss=[],ask=[];
  const need=(ok,k,q)=>{if(!ok){miss.push(k);ask.push(q)}};
  need(h[PRICE]!=null||h[RENT],T.price,'価格');need(h[LOT],T.lot,'土地の面積');
  if(!land){need(h[LAYOUT],T.layout,'間取り');need(h[FLOOR],T.floor,'建物の面積');need(h[YEAR],T.built,'建てられた年');need(x.sw,T.sewage,'下水道・浄化槽の有無');need(x.rp!=null,T.repair,'修理が必要なところ');need(h[PARK]!=null||x.pn,T.park,'駐車場の有無')}
  z.type='button';z.onclick=()=>d.close();ac.append(saver(h),z);
  const t=el('h2','',place(h));t.id='dtt';const w=where(h);w.firstChild.remove();
  const pr=price(h);if(x.ng)pr.append(el('small','',` ${T.lang==='en'?'(':'（'}${T.nego}${T.lang==='en'?')':'）'}`));
  const g=el('div','gal');h[PIC].forEach((_,i)=>g.append(img(h,i)));
  box.append(ac,t,w,pr,...h[PIC].length?[g]:[],el('h3','',T.facts),rows([[T.type,T.kind[h[KIND]]],[T.orRent,h[RENT]&&h[PRICE]!=null?yen(h[RENT])+T.month:null],[T.layout,h[LAYOUT]],[T.built,h[YEAR]&&String(h[YEAR])],[T.floor,h[FLOOR]&&m2(h[FLOOR])],[T.lot,h[LOT]&&m2(h[LOT])],
    [T.frame,[x.w&&T.w[x.w],x.fl&&(x.fl===1?T.fl1:f(T.fl,{n:x.fl}))].filter(Boolean).join(sep)||null],[T.station,station(h)],
    [T.park,x.pn?(x.pn===1?T.pn1:f(T.pn,{n:x.pn})):h[PARK]!=null?T.pk[h[PARK]]:null],[T.water,x.wt&&T.wt[x.wt]],[T.sewage,x.sw&&T.sw[x.sw]],[T.toilet,x.tl&&T.tl[x.tl]],[T.gas,x.gs&&T.gs[x.gs]],[T.repair,x.rp!=null?T.rp[x.rp]:null],[T.empty,x.vs&&String(x.vs)],[T.pets,x.pt!=null?T.pt[x.pt]:null],[T.no,ja(h[NO])]]));
  if(miss.length)box.append(el('p','n',f(T.missing,{x:miss.join(sep)})));
  const warn=[!land&&h[YEAR]&&h[YEAR]<1982&&'old82',x.nh&&'nh',x.nr&&'nr',x.zn&&'zn',x.ls&&'ls',x.fd&&'fd',x.fm&&'fm',(x.tl==='p'||x.sw==='n')&&'pit',x.rp===2&&'rp2'].filter(Boolean);
  if(warn.length){const u=el('ul');warn.forEach(k=>u.append(el('li','',T[k])));box.append(el('h3','',T.warn),u)}
  const a=el('a','',c[4]);a.href='tel:+81'+c[4].replace(/\D/g,'').slice(1);
  const tel=el('span');tel.append(a,` (${T.from} +81-${c[4].slice(1)})`);
  const m=el('textarea');m.lang='ja';m.setAttribute('aria-label',T.msg);
  m.value=`${c[3]} 御中\n\nはじめまして。空き家バンクの${land?'土地':'物件'}について問い合わせます。\n\n物件番号：${h[NO]}${x.a?`（${x.a}）`:''}\n\n1. この物件は、いまも募集中ですか。\n2. 見学できますか。申し込みの方法を教えてください。\n3. 海外に住む外国人でも${h[KIND]===1?'借りられますか':h[RENT]?'購入や賃借ができますか':'購入できますか'}。条件があれば教えてください。${ask.length?`\n4. 次のことを教えてください：${ask.join('、')}`:''}\n\nどうぞよろしくお願いいたします。\n\n氏名：\nメール：`;
  const cp=el('button','',T.copy);cp.type='button';cp.dataset.ev='inquiry_copy';cp.onclick=async()=>{try{await navigator.clipboard.writeText(m.value)}catch{m.select();document.execCommand('copy')}cp.textContent=T.copied;setTimeout(()=>cp.textContent=T.copy,2500)};
  const s=el('a','',f(T.src,{c:T.lang==='en'?c[1]:c[2]}));s.href=D.urls[h[URL]];s.rel='noopener';s.dataset.ev='official_site';const n=el('p','n');n.append(s,sep+f(T.chk,{d:date}));if(h[PIC].length)n.append(el('br'),f(T.photo,{c:T.lang==='en'?c[1]:c[2]}));
  const of=el('p');of.append(ja(c[3]),el('br'),T.tel+' ',tel);
  if(c[6]){const ma=el('a','',c[6]);ma.href='mailto:'+c[6];of.append(el('br'),T.mail+' ',ma)}
  const send=el('div','send');send.append(cp);
  if(c[6]){const b=el('a','ch',T.mailBtn);b.href='mailto:'+c[6];b.onclick=()=>{b.href='mailto:'+c[6]+'?subject='+encodeURIComponent(`空き家バンクの${land?'土地':'物件'}について（物件番号：${h[NO]}）`)+'&body='+encodeURIComponent(m.value)};send.append(b)}
  if(c[7]){const b=el('a','ch',T.formBtn);b.href=c[7];b.target='_blank';b.rel='noopener';b.dataset.ev='official_form';send.append(b)}
  box.append(el('h3','',T.how),el('p','',T.how1),of,el('p','',T.msg),m,send,n);
  d.replaceChildren(box);if(!d.open)d.showModal();d.scrollTop=0}
const val=(h,i,d)=>h[i]==null?d:h[i],by=(g)=>(a,b)=>g(a)-g(b)||0,SORT={low:by(h=>val(h,PRICE,Infinity)),high:by(h=>-val(h,PRICE,-1)),new:by(h=>-val(h,YEAR,0)),big:by(h=>-val(h,FLOOR,0)),lot:by(h=>-val(h,LOT,0)),near:by(h=>h[X].st?.[1]==='w'?h[X].st[2]:h[X].st?999:1e4),added:by(h=>-(h[X].d?+new Date(h[X].d):0))};
const chip=(x,n,on,fn,c)=>{const b=el('button','ch'+(c?' '+c:''),x);b.type='button';if(n!=null)b.append(el('small','',num(n)));b.setAttribute('aria-pressed',on);b.disabled=n===0&&!on;b.onclick=fn;return b};
const flip=(s,k)=>s.has(k)?s.delete(k):s.add(k);
// 押したボタンを作り直しても、キーボードの位置を失わないようにする
function fill(e,kids){const i=[...e.querySelectorAll('button')].indexOf(document.activeElement);e.replaceChildren(...kids);if(i>=0)(e.querySelectorAll('button')[i]||e.querySelector('button')||$('cnt')).focus({preventScroll:true})}
const area=p=>{if(S.pref.has(p)){S.pref.delete(p);towns[p].forEach(i=>S.city.delete(D.cities[i][5]))}else S.pref.add(p);change()};
function change(){S.saved=false;draw()}
function reset(o={}){Object.assign(S,{q:'',saved:false,min:0,max:0,rooms:0,year:0,floor:0,lot:0,walk:0});S.pref.clear();S.city.clear();S.fl.clear();for(const [k,v] of Object.entries(o))k==='fl'?v.forEach(x=>S.fl.add(x)):S[k]=v}
const QUICK=[{type:0,max:1e6},{type:0,max:5e6,fl:['park']},{type:0,year:1982},{type:0,walk:20},{type:0,lot:1000},{type:1,max:5e4},{type:2,max:1e6}];
const qname=q=>{const t=S.type;S.type=q.type;const x=[T.kind[q.type],...Object.keys(NUM).filter(k=>q[k]).map(k=>NUM[k].l(q[k])),...(q.fl||[]).map(k=>T.fg[k])].join(sep);S.type=t;return x};
const qtest=q=>h=>h[KIND]===q.type&&Object.keys(NUM).every(k=>!q[k]||NUM[k].t(h,q[k]))&&(q.fl||[]).every(k=>FLAG[k](h));
function panel(){
  fill($('kind'),T.kind.map((x,i)=>{const t=S.type;S.type=i;const n=count();S.type=t;const b=chip(x,n,i===t&&!S.saved,()=>{if(S.type!==i){S.type=i;S.min=S.max=0}change()},'kd');b.disabled=false;return b}));
  const n={},m={};D.homes.forEach(h=>{if(ok(h,'area')){const c=D.cities[h[CITY]];n[c[0]]=(n[c[0]]||0)+1;m[h[CITY]]=(m[h[CITY]]||0)+1}});
  fill($('regs'),T.regs.map(([x,a,b])=>{const ps=Object.keys(towns).map(Number).filter(p=>p>=a&&p<=b);if(!ps.length)return '';const d=el('div','rg');d.append(el('b','',x),...ps.map(p=>chip(T.pref[p],n[p]||0,S.pref.has(p),()=>area(p))));return d}));
  document.querySelectorAll('.jp [data-p]').forEach(e=>{const p=+e.dataset.p;e.classList.toggle('has',!!towns[p]);e.classList.toggle('no',!n[p]);e.classList.toggle('on',S.pref.has(p));e.onclick=()=>towns[p]&&(n[p]||S.pref.has(p))&&area(p)});
  const sel=[...S.pref].filter(p=>towns[p]).sort((a,b)=>a-b);$('towns').hidden=!sel.length;
  fill($('towns'),sel.map(p=>{const d=el('div','rg'),cs=towns[p];d.append(el('b','',f(T.townsIn,{p:T.pref[p]})),...cs.map(i=>{const c=D.cities[i],k=c[5],x=el('span','',T.lang==='en'?c[1]:c[2]);if(T.lang!=='en')x.lang='ja';return chip(x,m[i]||0,S.city.has(k),()=>{flip(S.city,k);change()})}));return d}));
  for(const k in NUM){const e=$(k),N=NUM[k],v=S[k],w=e.closest('label');w.hidden=off(k);if(w.hidden)continue;const c=new Map(N.o().map(o=>[o,0]));D.homes.forEach(h=>{if(ok(h,k))c.forEach((n,o)=>N.t(h,o)&&c.set(o,n+1))});
    if(v&&!c.has(v))c.set(v,count(k,h=>N.t(h,v)));
    e.replaceChildren(new Option(T.any,''),...[...c].sort((a,b)=>a[0]-b[0]).map(([o,n])=>{const x=new Option(`${N.l(o)} (${num(n)})`,o);x.disabled=!n&&o!==v;return x}));e.value=v||''}
  document.querySelectorAll('#cond [data-f]').forEach(e=>{const k=e.dataset.f,w=e.closest('label');w.hidden=off(k)||k==='added'&&!D.homes.some(isNew);if(w.hidden)return;const n=count(k,FLAG[k]);e.checked=S.fl.has(k);e.disabled=!n&&!e.checked;w.querySelector('small').textContent=num(n)});
  if(document.activeElement!==$('q'))$('q').value=S.q}
const used=()=>[...[...S.pref].filter(p=>towns[p]&&!towns[p].some(i=>S.city.has(D.cities[i][5]))).map(p=>[T.pref[p],()=>area(p)]),...D.cities.filter(c=>S.city.has(c[5])).map(c=>[T.lang==='en'?c[1]:c[2],()=>{S.city.delete(c[5]);change()}]),...S.q?[[`“${S.q}”`,()=>{S.q='';$('q').value='';change()}]]:[],...Object.keys(NUM).filter(k=>S[k]&&!off(k)).map(k=>[NUM[k].l(S[k]),()=>{S[k]=0;change()}]),...[...S.fl].filter(k=>!off(k)).map(k=>[T.fg[k],()=>{S.fl.delete(k);change()}])];
function tools(){const n=D.homes.filter(h=>saved.has(key(h))).length;$('saved').setAttribute('aria-pressed',S.saved);$('saved').textContent=f(T.savedN,{n});$('comp').hidden=n<2;$('comp').textContent=f(T.comp,{n})}
function draw(keep){
  if(!keep){shown=STEP;panel();const u=used();fill($('tags'),S.saved?[]:u.map(([x,fn])=>{const b=el('button','tg',x);b.type='button';b.append(el('i','','×'));b.setAttribute('aria-label',f(T.remove,{x}));b.onclick=fn;return b}).concat(u.length?[(()=>{const b=el('button','tg cl',T.clear);b.type='button';b.onclick=()=>{reset();draw()};return b})()]:[]));$('added').hidden=$('added').disabled=!D.homes.some(isNew);$('sort').value=S.sort}
  tools();
  const r=D.homes.filter(h=>S.saved?saved.has(key(h)):ok(h)).sort(SORT[S.sort]);
  const from=keep?$('list').children.length:0,items=r.slice(from,shown).map(card);keep?$('list').append(...items):$('list').replaceChildren(...items);
  if(keep&&items[0])items[0].querySelector('.op').focus({preventScroll:true});
  $('cnt').textContent=r.length>1?f(T.found,{n:num(r.length),m:num(Math.min(shown,r.length))}):r.length?T.found1:S.saved?T.noneSaved:T.none;
  $('barn').textContent=r.length===1?T.found1:f(T.barN,{n:num(r.length)});$('more').hidden=r.length<=shown;
  const q=new URLSearchParams(),home=new URLSearchParams(location.search).get('home');if(S.type)q.set('type',S.type);if(S.pref.size)q.set('pref',[...S.pref].join('.'));if(S.city.size)q.set('city',[...S.city].join('.'));if(S.q)q.set('q',S.q);for(const k in NUM)if(S[k])q.set(k,S[k]);if(S.fl.size)q.set('with',[...S.fl].join('.'));if(S.sort!=='low')q.set('sort',S.sort);if(S.saved)q.set('saved',1);if(home)q.set('home',home);
  history.replaceState(null,'',location.pathname+(q.size?'?'+q:'')+location.hash);
  document.querySelectorAll('.lg a').forEach(a=>a.search=location.search)}
// 保存した物件を横に並べてくらべる
function compare(){
  const d=$('cp'),L=D.homes.filter(h=>saved.has(key(h))),x=el('div','in'),ac=el('div','ac'),z=el('button','',T.close),t=el('table'),w=el('div','cw');
  const h2=el('h2','',T.compT);h2.id='cpt';z.type='button';z.onclick=()=>d.close();ac.append(h2,z);
  const R=[['',h=>h[PIC].length?img(h,0,'ph'):el('div','ph',T.noPhoto)],[T.price,price],[T.area,where],[T.type,h=>T.kind[h[KIND]]],[T.layout,h=>h[LAYOUT]],[T.built,h=>h[YEAR]],[T.floor,h=>h[FLOOR]&&m2(h[FLOOR])],[T.lot,h=>h[LOT]&&m2(h[LOT])],[T.near,station],[T.park,h=>h[X].pn?(h[X].pn===1?T.pn1:f(T.pn,{n:h[X].pn})):h[PARK]!=null?T.pk[h[PARK]]:null],[T.water,h=>T.wt[h[X].wt]],[T.sewage,h=>T.sw[h[X].sw]],[T.toilet,h=>T.tl[h[X].tl]],[T.repair,h=>T.rp[h[X].rp]],
    ['',h=>{const a=el('div','ac2'),o=el('button','op',T.open);o.type='button';o.onclick=()=>{d.close();openHome(h,$('comp'))};const r=el('button','',T.drop);r.type='button';r.onclick=()=>{saved.delete(key(h));try{localStorage.setItem('akiya-homes',JSON.stringify([...saved]))}catch{}document.querySelectorAll('.sv').forEach(e=>e.dispatchEvent(new Event('sync')));tools();if(S.saved)draw();saved.size&&L.length>1?compare():d.close()};a.append(o,r);return a}]];
  for(const [k,g] of R){const v=L.map(g);if(k&&v.every(y=>y==null||y===''))continue;const tr=el('tr'),th=el('th','',k);th.scope='row';tr.append(th,...v.map(y=>el('td','',y==null||y===''?T.notGiven:y)));t.append(tr)}
  w.append(t);w.tabIndex=0;w.setAttribute('role','region');w.setAttribute('aria-labelledby','cpt');x.append(ac,w);d.replaceChildren(x);if(!d.open)d.showModal();z.focus()}
try{const r=await fetch('/assets/homes.json');if(!r.ok)throw 0;D=await r.json()}catch{$('cnt').textContent=T.fail;return}
const towns={};D.cities.forEach((c,i)=>(towns[c[0]]??=[]).push(i));
{const q=new URLSearchParams(location.search),n=k=>Math.max(0,+q.get(k)||0),list=k=>(q.get(k)||'').split('.').filter(Boolean);
S.type=[0,1,2].includes(n('type'))?n('type'):0;list('pref').map(Number).forEach(p=>towns[p]&&S.pref.add(p));list('city').forEach(k=>{const c=D.cities.find(c=>c[5]===k);if(c){S.city.add(k);S.pref.add(c[0])}});
for(const k in NUM)S[k]=n(k);list('with').forEach(k=>FLAG[k]&&S.fl.add(k));if(SORT[q.get('sort')])S.sort=q.get('sort');S.q=(q.get('q')||'').slice(0,60);S.saved=q.has('saved');
if(q.has('y82'))S.year=S.year||1982;if(q.has('park'))S.fl.add('park')}   // 前のURLも開ける
const date=new Date(D.checked+'T00:00:00Z').toLocaleDateString(T.lang==='en'?'en-US':T.lang,{year:'numeric',month:'long',day:'numeric',timeZone:'UTC'});
const note=x=>{const w=el('p','',x);w.style.fontWeight='700';$('find').before(w);w.scrollIntoView({block:'center'})};
const days=Math.floor((Date.now()-new Date(D.checked+'T00:00:00+09:00'))/864e5);if(days>30)note(f(T.old,{n:days}));
for(const k in NUM)$(k).addEventListener('change',e=>{S[k]=+e.target.value;if(k==='min'&&S.max&&S.max<S.min)S.max=0;if(k==='max'&&S.min&&S.min>S.max&&S.max)S.min=0;change()});
document.querySelectorAll('#cond [data-f]').forEach(e=>e.addEventListener('change',()=>{flip(S.fl,e.dataset.f);change()}));
$('sort').addEventListener('change',e=>{S.sort=e.target.value;draw()});
let typing;$('q').addEventListener('input',e=>{clearTimeout(typing);typing=setTimeout(()=>{S.q=e.target.value.trim().slice(0,60);change()},250)});
$('saved').onclick=()=>{S.saved=!S.saved;draw()};$('comp').onclick=compare;
$('more').onclick=()=>{shown+=STEP;draw(true)};
const toRes=()=>{$('res').scrollIntoView({behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth'});$('cnt').focus({preventScroll:true})};
$('quick').append(...QUICK.map(q=>[q,D.homes.filter(qtest(q)).length]).filter(([,n])=>n).map(([q,n])=>{const b=chip(qname(q),n,false,()=>{reset(q);draw();toRes()});b.removeAttribute('aria-pressed');return b}));
const wide=matchMedia('(min-width:900px)'),fit=()=>{$('cond').open=wide.matches};fit();wide.addEventListener('change',fit);
// スマホ：条件を選んでいる間、下に件数を出す
$('bargo').onclick=toRes;new IntersectionObserver(([e])=>{$('bar').hidden=e.isIntersecting||e.boundingClientRect.top<0},{rootMargin:'0px 0px -90px 0px'}).observe($('rtop'));
const noHome=()=>{const q=new URLSearchParams(location.search);q.delete('home');history.replaceState(null,'',location.pathname+(q.size?'?'+q:''))};
$('dt').addEventListener('click',e=>{if(e.target===$('dt'))$('dt').close()});
$('dt').addEventListener('close',()=>{if(new URLSearchParams(location.search).has('home'))pushed?history.back():noHome();pushed=false;opener?.focus({preventScroll:true})});
const sync=()=>{const k=new URLSearchParams(location.search).get('home');if(!k)return $('dt').open&&$('dt').close();const h=D.homes.find(h=>key(h)===k);h?show(h):(note(T.gone),noHome())};
$('cp').addEventListener('click',e=>{if(e.target===$('cp'))$('cp').close()});
addEventListener('popstate',sync);draw();sync()})();
