// /homes/ のさがす画面と、物件ごとのくわしい画面。言葉とアイコンはページの #tx から読む（3つの言語で同じファイル）。
// 条件と開いている物件はURLに残す（共有できる）。保存した物件はこの端末だけに置く
(async()=>{
const $=i=>document.getElementById(i),$$=(q,e=document)=>[...e.querySelectorAll(q)],T=JSON.parse($('tx').textContent);
const [NO,KIND,CITY,PRICE,YEAR,FLOOR,LOT,LAYOUT,RENT,PARK,URL,X,PIC,LOC]=Array(14).keys();
const f=(s,o)=>s.replace(/\{(\w+)\}/g,(_,k)=>o[k]),num=n=>n.toLocaleString('en-US'),yen=n=>'¥'+num(n),en=T.lang==='en',sep=en?', ':'、';
const key=h=>`${D.cities[h[CITY]][5]}-${h[NO]}-${'brl'[h[KIND]]}`,still=matchMedia('(prefers-reduced-motion:reduce)').matches;
const STEP=24,STORE='akiya-homes';let D,shown=STEP,saved=new Set(),pushed=false,opener,result=[],query=location.search;
try{saved=new Set(JSON.parse(localStorage.getItem(STORE)||'[]'))}catch{}
const keep=()=>{try{localStorage.setItem(STORE,JSON.stringify([...saved]))}catch{}};
// ---- URL
const param=()=>new URLSearchParams(query);
function go(q,push){query=q.size?'?'+q:'';history[push?'pushState':'replaceState'](null,'',location.pathname+query+location.hash)}
// ---- 条件。NUM は数の条件、FLAG は「ある・なし」。物件の情報が無いときは、その条件に合わないものとして扱う
const PR=[[1e6,3e6,5e6,1e7,2e7,3e7],[3e4,5e4,8e4,1e5],[1e6,3e6,5e6,1e7,2e7]],NUM={
  min:{o:()=>PR[S.type],t:(h,v)=>h[PRICE]!=null&&h[PRICE]>=v,l:v=>f(T.more,{p:yen(v)+(S.type===1?T.month:'')})},
  max:{o:()=>PR[S.type],t:(h,v)=>h[PRICE]!=null&&h[PRICE]<=v,l:v=>f(T.less,{p:yen(v)+(S.type===1?T.month:'')})},
  rooms:{o:()=>[2,3,4,5,6,8],t:(h,v)=>parseInt(h[LAYOUT])>=v,l:v=>f(T.roomsL,{n:v}),house:1},
  year:{o:()=>[1982,1990,2000,2010],t:(h,v)=>h[YEAR]>=v,l:v=>f(T.yearL,{n:v}),house:1},
  floor:{o:()=>[50,80,100,150,200],t:(h,v)=>h[FLOOR]>=v,l:v=>f(T.floorL,{p:m2(v)}),house:1},
  lot:{o:()=>[100,200,300,500,1000],t:(h,v)=>h[LOT]>=v,l:v=>f(T.lotL,{p:m2(v)})},
  walk:{o:()=>[10,20,30],t:(h,v)=>h[X].st?.[1]==='w'&&h[X].st[2]<=v,l:v=>f(T.walkL,{n:v})}};
const FLAG={photo:h=>h[PIC].length>0,park:h=>h[PARK]===1||!!h[X].pn,wat:h=>!!h[X].wt&&h[X].wt!=='l',flush:h=>h[X].tl==='f',sew:h=>h[X].sw==='p'||h[X].sw==='t',rep:h=>h[X].rp===0||h[X].rp===1,nego:h=>!!h[X].ng,added:h=>isNew(h),nohaz:h=>!h[X].ls&&!h[X].fd,nolim:h=>!h[X].zn&&!h[X].nr&&!h[X].nh,nofarm:h=>!h[X].fm},HOUSE=['flush','sew','rep','park'];
const S={type:0,pref:new Set,city:new Set,q:'',sort:'pics',saved:false,box:null,fl:new Set,min:0,max:0,rooms:0,year:0,floor:0,lot:0,walk:0};
const isNew=h=>!!h[X].d&&new Date(D.checked)-new Date(h[X].d)<14*864e5;
const inArea=h=>{const c=D.cities[h[CITY]];if(!S.pref.size)return true;if(!S.pref.has(c[0]))return false;const t=towns[c[0]].filter(i=>S.city.has(D.cities[i][5]));return !t.length||t.includes(h[CITY])};
const inBox=h=>!S.box||!!h[LOC]&&h[LOC][0]>=S.box[0]&&h[LOC][1]>=S.box[1]&&h[LOC][0]<=S.box[2]&&h[LOC][1]<=S.box[3];
const norm=s=>s.normalize('NFKC').toLowerCase();
const word=h=>{const w=norm(S.q).split(/\s+/).filter(Boolean);return w.every(x=>text(h).includes(x))};
const texts=new Map,text=h=>{let t=texts.get(h);if(!t){const c=D.cities[h[CITY]];texts.set(h,t=norm([T.pref[c[0]],D.pref[c[0]],c[1],c[2],h[X].a,h[NO],h[X].st?.[0]].filter(Boolean).join(' ')))}return t};
// skip に書いた条件だけを外して調べる（選んだら何件になるかを出すため）。price は最低と最高の両方
const off=k=>S.type===2&&(NUM[k]?.house||HOUSE.includes(k));
const ok=(h,skip)=>h[KIND]===S.type&&(skip==='area'||inArea(h)&&inBox(h))&&(!S.q||word(h))&&Object.keys(NUM).every(k=>k===skip||skip==='price'&&(k==='min'||k==='max')||!S[k]||off(k)||NUM[k].t(h,S[k]))&&[...S.fl].every(k=>k===skip||off(k)||FLAG[k](h));
const count=(skip,t)=>D.homes.reduce((n,h)=>n+(ok(h,skip)&&(!t||t(h))?1:0),0);
// ---- 部品
const el=(t,c,x)=>{const e=document.createElement(t);if(c)e.className=c;if(x!=null)e.append(x);return e};
const btn=(c,x,fn)=>{const b=el('button',c,x);b.type='button';if(fn)b.onclick=fn;return b};
const ja=x=>{const e=el('span','',x);e.lang='ja';return e};
const NS='http://www.w3.org/2000/svg',ic=k=>{const s=document.createElementNS(NS,'svg'),p=document.createElementNS(NS,'path');s.setAttribute('class','i');s.setAttribute('viewBox','0 0 24 24');s.setAttribute('aria-hidden','true');p.setAttribute('d',T.ic[k]);s.append(p);return s};
const icb=(c,k,label,fn)=>{const b=btn(c,ic(k),fn);b.setAttribute('aria-label',label);return b};
const m2=n=>num(Math.round(n))+' m²'+(T.sqft?` (${num(Math.round(n*10.7639))} sq ft)`:T.tsubo?`（${num(Math.round(n*.3025*10)/10)} 坪）`:'');
const place=h=>{const c=D.cities[h[CITY]];return T.lang==='en'?`${c[1]}, ${T.pref[c[0]]}`:`${T.pref[c[0]]} ${c[2]}`};
const area2=n=>num(Math.round(n))+' m²';
// 地図とスライダーに出す短い値段
const short=n=>en?n>=1e6?'¥'+num(+(n/1e6).toFixed(n<1e7?2:1))+T.small[1]:n>=1e4?'¥'+num(Math.round(n/1e3))+T.small[0]:yen(n):n>=1e4?'¥'+num(+(n/1e4).toFixed(1))+T.small[0]:yen(n);
function price(h){const r=h[PRICE]==null&&h[RENT],p=el('div','pr',r?yen(r):h[PRICE]==null?T.ask:yen(h[PRICE]));if(r||h[KIND]===1&&h[PRICE]!=null)p.append(el('small','',T.month));return p}
function where(h){const c=D.cities[h[CITY]],a=h[X].a,p=el('p','pl',place(h)+' ');if(T.lang==='en')p.append(ja(c[2]+(a?' '+a:'')));else if(a)p.append(ja(a));return p}
const cost=h=>h[PRICE]??h[RENT];
const facts=h=>[h[LAYOUT],h[FLOOR]&&area2(h[FLOOR]),h[LOT]&&(h[KIND]===2?area2(h[LOT]):f(T.plot,{p:area2(h[LOT])})),h[YEAR]&&f(T.builtS,{n:h[YEAR]})].filter(Boolean);
function saver(h){const b=btn('sv'),x=place(h)+' '+h[NO],t=el('span');b.dataset.k=key(h);b.append(ic('heart'),t);
  const set=()=>{const on=saved.has(key(h));t.textContent=on?T.saved:T.save;b.setAttribute('aria-pressed',on);b.setAttribute('aria-label',f(on?T.unsaveOne:T.saveOne,{x}))};
  set();b.addEventListener('sync',set);b.onclick=()=>{const k=key(h);saved.has(k)?saved.delete(k):saved.add(k);keep();
    $$('.sv').forEach(e=>e.dataset.k===k&&e.dispatchEvent(new Event('sync')));S.saved&&!$('dt').open?draw():tools()};return b}
function rows(list){const dl=el('dl');for(const [k,v] of list)if(v!=null)dl.append(el('dt','',k),el('dd','',v));return dl}
const load=(m,id)=>{m.src=`/photos/${id}.webp`};
function img(h,i,c,wait){const m=el('img',c);m.loading='lazy';m.decoding='async';m.alt=f(T.alt,{x:place(h)+' '+h[NO],i:i+1,n:h[PIC].length});if(wait)m.dataset.id=h[PIC][i];else load(m,h[PIC][i]);return m}
// 横にめくれる写真。2枚目からは、さわったときに読み込む
function slides(h,open){
  const b=el('div','phb'),n=h[PIC].length;
  if(!n){const p=el('div','np',ic('house'));p.append(T.noPhoto);p.onclick=open;b.append(p)}
  else{const s=el('div','sw');h[PIC].forEach((_,i)=>s.append(img(h,i,'',i>0)));s.onclick=open;b.append(s);
    if(n>1){const d=el('div','dots'),at=()=>Math.round(s.scrollLeft/(s.clientWidth||1)),wake=()=>{const i=at();[...s.children].forEach((m,j)=>{if(m.dataset.id&&j<=i+1){load(m,m.dataset.id);delete m.dataset.id}})};
      for(let i=0;i<n;i++)d.append(el('i',i?'':'on'));
      const move=v=>()=>{wake();s.scrollTo({left:(at()+v)*s.clientWidth,behavior:still?'auto':'smooth'})},l=icb('ar l','back',T.prev,move(-1)),r=icb('ar r','next',T.next,move(1));l.disabled=true;
      s.addEventListener('scroll',()=>{wake();const i=at();[...d.children].forEach((x,j)=>x.classList.toggle('on',i===j));l.disabled=!i;r.disabled=i===n-1},{passive:true});
      for(const e of ['pointerenter','touchstart','focusin'])b.addEventListener(e,wake,{passive:true});b.append(l,r,d)}}
  if(isNew(h))b.append(el('span','nw',T.isNew));b.append(saver(h));return b}
function card(h,tag='li'){
  const li=el(tag),w=el('div','cd'),a=el('a','op'),open=e=>{if(e.metaKey||e.ctrlKey||e.shiftKey)return;e.preventDefault();openHome(h,a)},x=facts(h),st=station(h),add=(v,j)=>{const s=el('span','',v);if(j)s.lang='ja';a.append(s)};
  a.href='?home='+encodeURIComponent(key(h));a.onclick=open;a.append(el('b','',place(h)));
  if(x.length)add(x.slice(0,3).join(' · '));
  if(st)add(st);else if(x[3])add(x[3]);else if(h[X].a)add(h[X].a,1);else add(`${T.no} ${h[NO]}`);
  a.append(price(h));w.append(slides(h,open),a);li.append(w);
  li.onmouseenter=()=>light(h);li.onmouseleave=()=>light(null);return li}
const station=h=>{const x=h[X];if(!x.st)return null;const [a,b]=f(T.st[x.st[1]],{s:'\n',n:x.st[2]}).split('\n'),s=el('span');s.append(a,ja(x.st[0]),b);return s};
const KIC=['house','key','land'];
function openHome(h,o){opener=o;const q=param();q.set('home',key(h));go(q,true);pushed=true;show(h)}
const toast=x=>{const t=$('toast');($('dt').open?$('dt'):$('find')).append(t);t.textContent=x;t.style.opacity=1;clearTimeout(toast.t);toast.t=setTimeout(()=>t.style.opacity=0,2200)};
const copyText=async(x,area)=>{try{await navigator.clipboard.writeText(x)}catch{const t=area||document.body.appendChild(el('textarea','',x));t.select();document.execCommand('copy');area||t.remove()}};
// ---- くわしい画面。ページに書かれていないことは、日本語の問い合わせ文に質問として入れる
let small;
function show(h){
  const x=h[X],c=D.cities[h[CITY]],land=h[KIND]===2,d=$('dt'),box=el('div','in'),miss=[],ask=[],town=en?c[1]:c[2];
  const need=(ok,k,q)=>{if(!ok){miss.push(k);ask.push(q)}};
  need(cost(h)!=null,T.price,'価格');need(h[LOT],T.lot,'土地の面積');
  if(!land){need(h[LAYOUT],T.layout,'間取り');need(h[FLOOR],T.floor,'建物の面積');need(h[YEAR],T.built,'建てられた年');need(x.sw,T.sewage,'下水道・浄化槽の有無');need(x.rp!=null,T.repair,'修理が必要なところ');need(h[PARK]!=null||x.pn,T.park,'駐車場の有無')}
  const tb=el('div','tb'),tr=el('div'),sh=btn('tl',ic('share'),async()=>{const u=new window.URL(location.href);u.search='?home='+encodeURIComponent(key(h));u.hash='';await copyText(u.href);toast(T.linked)});
  sh.append(el('span','',T.share));sh.setAttribute('aria-label',T.share);tr.append(icb('rd','back',T.back,()=>d.close()),sh,saver(h));tb.append(tr);
  const t=el('h2','',place(h));t.id='dtt';const w=where(h);w.firstChild.remove();if(!w.childNodes.length)w.append(`${T.no} `,ja(h[NO]));
  const cost2=()=>{const p=price(h);if(x.ng)p.append(el('small','',en?` (${T.nego})`:`（${T.nego}）`));return p};
  const sec=(title,...kids)=>{const s=el('section');if(title)s.append(el('h3','',title));s.append(...kids);return s};
  // 写真
  const n=h[PIC].length,gw=el('div','gwrap'),g=el('div','gal g'+n);
  if(n){h[PIC].forEach((_,i)=>{const m=img(h,i);m.onclick=()=>photos(h,i);g.append(m)});gw.append(g);
    if(n>1){const all=btn('all',ic('grid'),()=>photos(h,0)),cn=el('span','cnt2',`1 / ${n}`);all.append(T.allPhotos);g.append(all);gw.append(cn);g.addEventListener('scroll',()=>{cn.textContent=`${Math.round(g.scrollLeft/g.clientWidth)+1} / ${n}`},{passive:true})}}
  else{const p=el('div','np',ic('house'));p.append(T.noPhoto);p.style.cursor='default';g.className='gal g0';g.append(p);gw.append(g)}
  // 見出しと、よいところ（町のページに書かれていることだけ）
  const t1=el('h3','t1',f(T.inP,{k:T.kind[h[KIND]],p:place(h)})),fa=facts(h),st=station(h),good=[[st&&x.st[1]==='w'&&x.st[2]<=20,'train',()=>station(h)],[isNew(h),'new',()=>T.fg.added],[!land&&h[YEAR]>=1982,'shield',()=>f(T.yearL,{n:1982})],[FLAG.nego(h),'chat',()=>T.fg.nego],[!land&&FLAG.park(h),'car',()=>T.fg.park],[!land&&FLAG.sew(h),'pipe',()=>T.fg.sew],[h[LOT]>=1000,'area',()=>f(T.lotL,{p:m2(1000)})]].filter(r=>r[0]).slice(0,3);
  const L=el('div'),head=el('section');head.append(t1);if(fa.length)head.append(el('p','',fa.join(' · ')));L.append(head);
  if(good.length){const u=el('ul','hi');good.forEach(([,k,v])=>{const li=el('li','',ic(k));li.append(el('span','',v()));u.append(li)});L.append(sec('',u))}
  // 町が公表していること
  const am=el('dl','am');[['price',T.orRent,h[RENT]&&h[PRICE]!=null?yen(h[RENT])+T.month:null],['rooms',T.layout,h[LAYOUT]],['date',T.built,h[YEAR]&&String(h[YEAR])],['floor',T.floor,h[FLOOR]&&m2(h[FLOOR])],['area',T.lot,h[LOT]&&m2(h[LOT])],
    ['frame',T.frame,[x.w&&T.w[x.w],x.fl&&(x.fl===1?T.fl1:f(T.fl,{n:x.fl}))].filter(Boolean).join(sep)||null],['train',T.station,st],
    ['car',T.park,x.pn?(x.pn===1?T.pn1:f(T.pn,{n:x.pn})):h[PARK]!=null?T.pk[h[PARK]]:null],['water',T.water,x.wt&&T.wt[x.wt]],['pipe',T.sewage,x.sw&&T.sw[x.sw]],['toilet',T.toilet,x.tl&&T.tl[x.tl]],['flame',T.gas,x.gs&&T.gs[x.gs]],['wrench',T.repair,x.rp!=null?T.rp[x.rp]:null],['key',T.empty,x.vs&&String(x.vs)],['paw',T.pets,x.pt!=null?T.pt[x.pt]:null],['tag',T.no,ja(h[NO])]].forEach(([k,a,v])=>{if(v==null||v===0)return;const r=el('div','',ic(k));r.append(el('dt','',a),el('dd','',v));am.append(r)});
  L.append(sec(T.facts,am,...miss.length?[el('p','n',f(T.missing,{x:miss.join(sep)}))]:[]));
  const warn=[!land&&h[YEAR]&&h[YEAR]<1982&&'old82',x.nh&&'nh',x.nr&&'nr',x.zn&&'zn',x.ls&&'ls',x.fd&&'fd',x.fm&&'fm',(x.tl==='p'||x.sw==='n')&&'pit',x.rp===2&&'rp2'].filter(Boolean);
  if(warn.length){const u=el('ul','wn');warn.forEach(k=>{const li=el('li','',ic('warn'));li.append(el('span','',T[k]));u.append(li)});L.append(sec(T.warn,u))}
  const mini=h[LOC]&&el('div','mini');if(mini)L.append(sec(T.whereH,mini,el('p','n',h[LOC][2]?T.near2:T.near1)));
  // 問い合わせ
  const a=el('a','',c[4]);a.href='tel:+81'+c[4].replace(/\D/g,'').slice(1);
  const tel=el('span');tel.append(a,` (${T.from} +81-${c[4].slice(1)})`);
  const m=el('textarea');m.lang='ja';m.setAttribute('aria-label',T.msg);
  m.value=`${c[3]} 御中\n\nはじめまして。空き家バンクの${land?'土地':'物件'}について問い合わせます。\n\n物件番号：${h[NO]}${x.a?`（${x.a}）`:''}\n\n1. この物件は、いまも募集中ですか。\n2. 見学できますか。申し込みの方法を教えてください。\n3. 海外に住む外国人でも${h[KIND]===1?'借りられますか':h[RENT]?'購入や賃借ができますか':'購入できますか'}。条件があれば教えてください。${ask.length?`\n4. 次のことを教えてください：${ask.join('、')}`:''}\n\nどうぞよろしくお願いいたします。\n\n氏名：\nメール：`;
  const cp=btn('pri',T.copy);cp.dataset.ev='inquiry_copy';cp.onclick=async()=>{await copyText(m.value,m);cp.textContent=T.copied;setTimeout(()=>cp.textContent=T.copy,2500)};
  const s=el('a','',f(T.src,{c:town}));s.href=D.urls[h[URL]];s.rel='noopener';s.dataset.ev='official_site';const src=el('p','n');src.append(s,sep+f(T.chk,{d:date}));if(n)src.append(el('br'),f(T.photo,{c:town}));
  const of=el('p');of.append(ja(c[3]),el('br'),T.tel+' ',tel);
  if(c[6]){const ma=el('a','',c[6]);ma.href='mailto:'+c[6];of.append(el('br'),T.mail+' ',ma)}
  const send=el('div','send');send.append(cp);
  if(c[6]){const b=el('a','ch',T.mailBtn);b.href='mailto:'+c[6];b.onclick=()=>{b.href='mailto:'+c[6]+'?subject='+encodeURIComponent(`空き家バンクの${land?'土地':'物件'}について（物件番号：${h[NO]}）`)+'&body='+encodeURIComponent(m.value)};send.append(b)}
  if(c[7]){const b=el('a','ch',T.formBtn);b.href=c[7];b.target='_blank';b.rel='noopener';b.dataset.ev='official_form';send.append(b)}
  const how=sec(T.how,el('p','',T.how1),of,el('p','',T.msg),m,send,src);how.style.scrollMarginTop='70px';L.append(how);
  // 右のカード（PC）と、下の帯（スマホ）
  const toHow=()=>how.scrollIntoView({behavior:still?'auto':'smooth'}),side=el('aside','side'),dl=el('dl');
  [[T.type,T.kind[h[KIND]]],[T.no,ja(h[NO])],[T.lot,h[LOT]?area2(h[LOT]):T.notGiven],land?[T.area,town]:[T.built,h[YEAR]?String(h[YEAR]):T.notGiven]].forEach(([k,v])=>{const r=el('div');r.append(el('dt','',k),el('dd','',v));dl.append(r)});
  side.append(cost2(),dl,btn('pri',T.askTown,toHow),el('p','n',f(T.chk,{d:date})));
  const bb=el('div','bb');bb.append(cost2(),btn('pri',T.askTown,toHow));
  const cols=el('div','cols');cols.append(L,side);box.append(t,w,gw,cols);
  small?.remove();small=null;d.replaceChildren(tb,box,bb);if(!d.open)d.showModal();d.scrollTop=0;
  if(mini){const io=new IntersectionObserver(async([e])=>{if(!e.isIntersecting)return;io.disconnect();try{await mapParts()}catch{mini.remove();return}if(!mini.isConnected)return;
    const far=h[LOC][2];small=base(mini,h[LOC].slice(0,2),far?11:12,{scrollWheelZoom:false,dragging:!matchMedia('(hover:none)').matches});window.L.circle(h[LOC].slice(0,2),{radius:far?3500:900,color:'#0c6144',weight:2,fillOpacity:.2}).addTo(small);names(small,[])},{root:d,rootMargin:'300px'});io.observe(mini)}}
function photos(h,i){const d=$('pv'),w=el('div');h[PIC].forEach((_,j)=>w.append(img(h,j)));d.replaceChildren(icb('rd','close',T.close,()=>d.close()),w);d.showModal();if(i)w.children[i].scrollIntoView();else d.scrollTop=0}
// ---- 地図。形は homes-map.json、動かすのは Leaflet。どちらも地図を出すときに読む
let parts,M,layer,shape,tapped=null,lit=null,auto=false;
const mapParts=()=>parts??=(async()=>{
  const lib=new Promise((y,n)=>{const s=el('script');s.src='/assets/leaflet.js';s.onload=y;s.onerror=n;document.head.append(s)}),r=await fetch('/assets/homes-map.json');if(!r.ok)throw 0;
  const G=await r.json(),[kx,ky,tx,ty]=G.t,arcs=G.a.map(a=>{let x=0,y=0;const o=[];for(let i=0;i<a.length;i+=2)o.push([(y+=a[i+1])*ky+ty,(x+=a[i])*kx+tx]);return o});
  const ring=r=>r.flatMap((i,j)=>{const a=i<0?[...arcs[~i]].reverse():arcs[i];return j?a.slice(1):a}),poly=p=>p.map(q=>q.map(ring));
  // 名前を書く場所：いちばん大きい島の重心
  const mid=p=>{let best=[0,0,0];for(const [r] of p){let a=0,x=0,y=0;for(let i=1;i<r.length;i++){const k=r[i-1][1]*r[i][0]-r[i][1]*r[i-1][0];a+=k;x+=(r[i-1][1]+r[i][1])*k;y+=(r[i-1][0]+r[i][0])*k}if(Math.abs(a)>best[2])best=[y/3/a,x/3/a,Math.abs(a)]}return best};
  const has=new Set(D.cities.map(c=>c[5].slice(0,5)));
  shape={p:G.p.map(([i,p])=>[i,poly(p)]),m:G.m.map(([i,p])=>[i,poly(p),has.has(i)])};
  shape.label=[...shape.p.map(([i,p])=>({at:mid(p),x:T.pref[i-1],lo:0,hi:8,big:1})),...shape.m.filter(([i])=>G.n[i]).map(([i,p,on])=>({at:mid(p),x:G.n[i][en?0:1],lo:on?9:10,hi:99,ja:!en,on}))].sort((a,b)=>(b.on?1:0)-(a.on?1:0)||b.at[2]-a.at[2]);
  await lib})().catch(e=>{parts=null;throw e});
function base(e,at,z,o){const L=window.L,m=L.map(e,{center:at,zoom:z,minZoom:4,maxZoom:14,zoomControl:false,maxBounds:[[20,115],[50,160]],preferCanvas:true,zoomSnap:.5,...o}),c=L.canvas({padding:.3});
  L.control.zoom({position:'topright',zoomInTitle:'+',zoomOutTitle:'−'}).addTo(m);m.attributionControl.setPrefix('<a href="https://leafletjs.com">Leaflet</a>').addAttribution(T.credit);
  const st={renderer:c,interactive:false,smoothFactor:1};
  shape.p.forEach(([,p])=>L.polygon(p,{...st,color:'#fff',weight:0,fillColor:'#f4f6f1',fillOpacity:1}).addTo(m));
  const mu=L.layerGroup(shape.m.map(([,p,on])=>L.polygon(p,{...st,color:'#cdd6d0',weight:1,fillColor:'#dcebe2',fillOpacity:on?1:0})));
  const line=L.layerGroup(shape.p.map(([,p])=>L.polygon(p,{...st,color:'#a9b8af',weight:1.2,fill:false})));
  m.on('zoomend',()=>zoom());const zoom=()=>{const z=m.getZoom()>=7.5;if(z&&!m.hasLayer(mu)){line.remove();mu.addTo(m);line.addTo(m)}else if(!z&&m.hasLayer(mu))mu.remove()};line.addTo(m);m.whenReady(zoom);return m}
// 重ならない所にだけ地名を書く
const hit=(used,b)=>used.some(u=>b[0]<u[2]&&b[2]>u[0]&&b[1]<u[3]&&b[3]>u[1]);
function names(m,used,to){const L=window.L,z=m.getZoom(),v=m.getBounds();to??=L.layerGroup().addTo(m);
  for(const l of shape.label){if(z<l.lo||z>l.hi||!v.contains([l.at[0],l.at[1]]))continue;const p=m.latLngToContainerPoint([l.at[0],l.at[1]]),w=l.x.length*(l.ja||T.lang!=='en'?7.5:4.2)+4,b=[p.x-w,p.y-10,p.x+w,p.y+10];if(hit(used,b))continue;used.push(b);
    const e=el('span','pl2'+(l.big?' big':''),l.x);if(l.ja)e.lang='ja';L.marker([l.at[0],l.at[1]],{icon:L.divIcon({html:e,iconSize:[0,0]}),interactive:false,keyboard:false}).addTo(to)}return to}
// 値段の札。同じ町の物件は1つにまとめ、重なる札は小さい点にする
let pins=[];const seen=new Set;
function groups(){const g=new Map;for(const h of result){if(!h[LOC])continue;const k=h[LOC][0]+','+h[LOC][1];g.has(k)?g.get(k).push(h):g.set(k,[h])}pins=[...g.values()].map(hs=>({hs,at:hs[0][LOC].slice(0,2),low:Math.min(...hs.map(h=>cost(h)??Infinity))}))}
function plot(){
  if(!M)return;const L=window.L,v=M.getBounds().pad(.05),used=[];layer.clearLayers();
  const act=lit||tapped?.h,isOn=p=>!!act&&p.hs.includes(act),vis=pins.filter(p=>isOn(p)||v.contains(p.at)).sort((a,b)=>isOn(b)-isOn(a));
  for(const p of vis){const at=M.latLngToContainerPoint(p.at),x=p.low===Infinity?T.askS:short(p.low),n=p.hs.length,w=(x.length*8.4+22+(n>1?14+String(n).length*8:0))/2+3,b=[at.x-w,at.y-18,at.x+w,at.y+18],on=isOn(p),go=()=>tap(p);
    if(!on&&(hit(used,b))){L.circleMarker(p.at,{radius:5,color:'#fff',weight:1.5,fillColor:'#0c6144',fillOpacity:1,bubblingMouseEvents:false}).on('click',go).addTo(layer);continue}
    used.push(b);const e=el('span','pp'+(on?' on':'')+(seen.has(p.at.join())?' seen':''),x);if(n>1)e.append(el('small','','+'+(n-1)));
    const k=L.marker(p.at,{icon:L.divIcon({html:e,iconSize:[0,0]}),title:place(p.hs[0]),alt:`${place(p.hs[0])} ${x}`,zIndexOffset:on?9999:0,riseOnHover:true}).on('click',go).addTo(layer);k.getElement()?.setAttribute('aria-label',`${place(p.hs[0])}, ${x}${n>1?`, ${f(T.homesN,{n})}`:''}`)}
  names(M,used,layer)}
function light(h){if(!M||lit===h||matchMedia('(hover:none)').matches)return;lit=h;plot()}
function tap(p,i=0){seen.add(p.at.join());tapped={p,h:p.hs[i]};const m=$('mc'),n=p.hs.length,c=card(p.hs[i],'div');c.onmouseenter=c.onmouseleave=null;m.replaceChildren(c,icb('cx','close',T.close,untap));
  if(n>1){const g=el('div','pg');g.append(icb('rd','back',T.prev,()=>tap(p,(i+n-1)%n)),el('span','',`${i+1} / ${n}`),icb('rd','next',T.next,()=>tap(p,(i+1)%n)));m.append(g)}m.hidden=false;plot()}
function untap(){tapped=null;$('mc').hidden=true;plot()}
function fit(){if(!M)return;const a=pins.map(p=>p.at);auto=true;M.stop();if(S.box)M.fitBounds([S.box.slice(0,2),S.box.slice(2)],{animate:false});else a.length?M.fitBounds(a,{padding:[46,46],maxZoom:12,animate:false}):M.setView([37.5,137.5],5,{animate:false});auto=false;$('here').hidden=true}
async function openMap(){if(M||$('mapw').offsetParent===null&&getComputedStyle($('mapw')).display==='none')return;try{await mapParts()}catch{$('mapw').hidden=true;$('tomap').hidden=true;$$('.split').forEach(e=>e.style.gridTemplateColumns='1fr');return}
  if(M)return;M=base($('map'),[37.5,137.5],5,{});layer=window.L.layerGroup().addTo(M);fit();plot();M.on('moveend',plot);M.on('dragend zoomend',()=>{if(!auto)$('here').hidden=false});M.on('click',()=>tapped&&untap());
  new ResizeObserver(()=>M.invalidateSize({pan:false})).observe($('map'))}
$('here').onclick=()=>{const b=M.getBounds();S.box=[b.getSouth(),b.getWest(),b.getNorth(),b.getEast()].map(x=>+x.toFixed(3));S.pref.clear();S.city.clear();change(false)};
$('tomap').onclick=()=>{const on=document.body.classList.toggle('mapon');$('tomap').replaceChildren(ic(on?'list':'map'),el('span','',on?T.listB:T.map));if(on){if(M){M.invalidateSize();fit();plot()}else openMap()}else if(tapped)untap()};
// ---- 条件を選ぶ部品
const val=(h,i,d)=>h[i]==null?d:h[i],by=(g)=>(a,b)=>g(a)-g(b)||0,byPrice=by(h=>val(h,PRICE,Infinity)),SORT={pics:(a,b)=>b[PIC].length-a[PIC].length||byPrice(a,b),low:by(h=>val(h,PRICE,Infinity)),high:by(h=>-val(h,PRICE,-1)),new:by(h=>-val(h,YEAR,0)),big:by(h=>-val(h,FLOOR,0)),lot:by(h=>-val(h,LOT,0)),near:by(h=>h[X].st?.[1]==='w'?h[X].st[2]:h[X].st?999:1e4),added:by(h=>-(h[X].d?+new Date(h[X].d):0))};
const chip=(x,n,on,fn,c)=>{const b=btn(c||'ch',x,fn);if(n!=null)b.append(el('small','',num(n)));b.setAttribute('aria-pressed',on);b.disabled=n===0&&!on;return b};
const flip=(s,k)=>s.has(k)?s.delete(k):s.add(k);
// 押したボタンを作り直しても、キーボードの位置を失わないようにする
function fill(e,kids){const i=$$('button',e).indexOf(document.activeElement);e.replaceChildren(...kids);if(i>=0)($$('button',e)[i]||e.querySelector('button')||$('cnt')).focus({preventScroll:true})}
const area=p=>{S.box=null;if(S.pref.has(p)){S.pref.delete(p);towns[p].forEach(i=>S.city.delete(D.cities[i][5]))}else S.pref.add(p);change()};
let refit=true;
function change(f=true){S.saved=false;refit=f;draw()}
function reset(){Object.assign(S,{q:'',saved:false,box:null,min:0,max:0,rooms:0,year:0,floor:0,lot:0,walk:0});S.pref.clear();S.city.clear();S.fl.clear();$('q').value=''}
const setType=i=>{if(S.type!==i){S.type=i;S.min=S.max=0}change()};
// 価格：棒グラフと2つのつまみ
const LV=[[0,3e5,5e5,1e6,15e5,2e6,3e6,4e6,5e6,6e6,7e6,8e6,1e7,12e6,15e6,2e7,3e7],[0,1e4,2e4,3e4,4e4,5e4,6e4,7e4,8e4,1e5,12e4,15e4],[0,3e5,5e5,1e6,15e5,2e6,3e6,4e6,5e6,6e6,7e6,8e6,1e7,12e6,15e6,2e7,3e7]];
$$('[data-price]').forEach(e=>{const hist=el('div','hist'),r=el('div','rng'),mm=el('div','mm'),lo=el('input'),hi=el('input'),box=x=>{const d=el('div','',el('small','',x)),v=el('span');d.append(v);mm.append(d);return v},a=box(T.minP),b=box(T.maxP);
  for(const [i,x] of [[lo,T.minP],[hi,T.maxP]]){i.type='range';i.min=0;i.step=1;i.setAttribute('aria-label',`${T.price} ${x}`)}r.append(lo,hi);e.append(hist,r,mm);
  const near=v=>{const V=LV[S.type];let k=0;V.forEach((x,i)=>{if(Math.abs(x-v)<Math.abs(V[k]-v))k=i});return k},end=()=>LV[S.type].length;
  const write=()=>{const V=LV[S.type],m=S.type===1?T.month:'';a.textContent=S.min?yen(S.min)+m:T.any;b.textContent=S.max?yen(S.max)+m:T.any;for(const [i,v] of [[lo,S.min],[hi,S.max]])i.setAttribute('aria-valuetext',v?yen(v)+m:T.any);[...hist.children].forEach((x,i)=>x.classList.toggle('on',i>=+lo.value&&i<+hi.value))};
  const set=who=>{let l=+lo.value,k=+hi.value;if(l>=k){if(who===lo)lo.value=l=k-1;else hi.value=k=l+1}const V=LV[S.type];S.min=V[l]||0;S.max=k>=V.length?0:V[k];write()};
  lo.oninput=()=>set(lo);hi.oninput=()=>set(hi);lo.onchange=hi.onchange=()=>change();
  e.addEventListener('sync',()=>{const V=LV[S.type],n=V.map(()=>0);D.homes.forEach(h=>{if(h[PRICE]!=null&&ok(h,'price')){let i=V.length-1;while(i&&h[PRICE]<V[i])i--;n[i]++}});const top=Math.max(1,...n);
    hist.replaceChildren(...n.map(x=>{const i=el('i');i.style.height=Math.max(3,x/top*100)+'%';return i}));lo.max=hi.max=end();lo.value=S.min?near(S.min):0;hi.value=S.max?near(S.max):end();write()})});
const tiny={rooms:v=>v+'+',year:v=>v+'+',floor:v=>area2(v)+'+',lot:v=>area2(v)+'+',walk:v=>'≤ '+f(T.walkS,{n:v})},FIC={photo:'grid',added:'new',park:'car',wat:'water',flush:'toilet',sew:'pipe',rep:'wrench',nego:'chat'};
const CATS=[['cheap',()=>S.max===(S.type===1?5e4:1e6)&&!S.min,on=>{S.min=0;S.max=on?0:S.type===1?5e4:1e6},'price'],['park','fl','park','car'],['y82',()=>S.year===1982,on=>S.year=on?0:1982,'shield','year'],['walk',()=>S.walk===20,on=>S.walk=on?0:20,'train','walk'],['lot',()=>S.lot===1000,on=>S.lot=on?0:1000,'area','lot'],['rep','fl','rep','wrench'],['nego','fl','nego','chat'],['added','fl','added','new']];
function panel(){
  const kinds=T.kind.map((x,i)=>{const t=S.type;S.type=i;const n=count();S.type=t;return [x,i,n]}),on=i=>i===S.type&&!S.saved;
  fill($('kind'),kinds.map(([x,i,n])=>{const b=btn('kd',ic(KIC[i]),()=>setType(i));b.append(el('span','',x),el('small','',f(T.homesN,{n:num(n)})));b.setAttribute('aria-pressed',on(i));return b}));
  const cat=(k,x,on,fn,c)=>{const b=btn('ct'+(c||''),ic(k),fn);b.append(x);b.setAttribute('aria-pressed',on);return b};
  fill($('cats'),[...kinds.map(([x,i])=>cat(KIC[i],x,on(i),()=>setType(i))),...CATS.filter(([k,t,a,,n])=>!off(n||(t==='fl'?a:k))&&(k!=='added'||D.homes.some(isNew))).map(([k,t,a,i],j)=>{const o=!S.saved&&(t==='fl'?S.fl.has(a):t());return cat(i,T.cat[k],o,()=>{t==='fl'?flip(S.fl,a):a(o);change()},j?'':' sp')})]);
  const n={},m={};D.homes.forEach(h=>{if(ok(h,'area')){const c=D.cities[h[CITY]];n[c[0]]=(n[c[0]]||0)+1;m[h[CITY]]=(m[h[CITY]]||0)+1}});
  fill($('regs'),T.regs.map(([x,a,b])=>{const ps=Object.keys(towns).map(Number).filter(p=>p>=a&&p<=b);if(!ps.length)return '';const d=el('div','rg');d.append(el('b','',x),...ps.map(p=>chip(T.pref[p],n[p]||0,S.pref.has(p),()=>area(p))));return d}));
  $$('.jp [data-p]').forEach(e=>{const p=+e.dataset.p;e.classList.toggle('has',!!towns[p]);e.classList.toggle('no',!n[p]);e.classList.toggle('on',S.pref.has(p));e.onclick=()=>towns[p]&&(n[p]||S.pref.has(p))&&area(p)});
  const sel=[...S.pref].filter(p=>towns[p]).sort((a,b)=>a-b);$('towns').hidden=!sel.length;
  fill($('towns'),sel.map(p=>{const d=el('div','rg'),cs=towns[p];d.append(el('b','',f(T.townsIn,{p:T.pref[p]})),...cs.map(i=>{const c=D.cities[i],k=c[5],x=el('span','',en?c[1]:c[2]);if(!en)x.lang='ja';return chip(x,m[i]||0,S.city.has(k),()=>{flip(S.city,k);change()})}));return d}));
  $$('[data-price]').forEach(e=>e.dispatchEvent(new Event('sync')));
  $$('[data-num]').forEach(e=>{const k=e.dataset.num,N=NUM[k];e.closest('section').hidden=off(k);if(off(k))return;const c=new Map(N.o().map(o=>[o,0]));if(S[k]&&!c.has(S[k]))c.set(S[k],0);D.homes.forEach(h=>{if(ok(h,k))c.forEach((n,o)=>N.t(h,o)&&c.set(o,n+1))});
    fill(e,[chip(T.any,null,!S[k],()=>{S[k]=0;change()},'cp'),...[...c].sort((a,b)=>a[0]-b[0]).map(([o,n])=>{const b=chip(tiny[k](o),n,S[k]===o,()=>{S[k]=S[k]===o?0:o;change()},'cp');b.setAttribute('aria-label',`${N.l(o)} (${num(n)})`);return b})])});
  $$('[data-flags]').forEach(e=>fill(e,e.dataset.flags.split(' ').filter(k=>!off(k)&&(k!=='added'||D.homes.some(isNew))).map(k=>{const b=chip(T.fg[k],count(k,FLAG[k]),S.fl.has(k),()=>{flip(S.fl,k);change()},'cp');if(FIC[k])b.prepend(ic(FIC[k]));return b})));
  if(document.activeElement!==$('q'))$('q').value=S.q;
  // 検索バーの文字
  const pl=[...used().slice(0,areas()).map(u=>u[0])],v={where:S.saved?T.savedB:pl.length?pl.slice(0,2).join(sep)+(pl.length>2?' +'+(pl.length-2):''):T.whereAny,type:T.kind[S.type],price:S.min&&S.max?`${short(S.min)} – ${short(S.max)}`:S.max?f(T.less,{p:short(S.max)}):S.min?f(T.more,{p:short(S.min)}):T.priceAny};
  $$('[data-v]').forEach(e=>e.textContent=v[e.dataset.v]);
  const u=Object.keys(NUM).filter(k=>S[k]&&!off(k)).length+[...S.fl].filter(k=>!off(k)).length,b=$('fopen').querySelector('i');b.hidden=!u;b.textContent=u}
const places=()=>[...S.box?[[T.mapArea,()=>{S.box=null;change()}]]:[],...[...S.pref].filter(p=>towns[p]&&!towns[p].some(i=>S.city.has(D.cities[i][5]))).map(p=>[T.pref[p],()=>area(p)]),...D.cities.filter(c=>S.city.has(c[5])).map(c=>[en?c[1]:c[2],()=>{S.city.delete(c[5]);change()}]),...S.q?[[`“${S.q}”`,()=>{S.q='';$('q').value='';change()}]]:[]],areas=()=>places().length;
const used=()=>[...places(),...Object.keys(NUM).filter(k=>S[k]&&!off(k)).map(k=>[NUM[k].l(S[k]),()=>{S[k]=0;change()}]),...[...S.fl].filter(k=>!off(k)).map(k=>[T.fg[k],()=>{S.fl.delete(k);change()}])];
function tools(){const n=D.homes.filter(h=>saved.has(key(h))).length,b=$('saved');b.setAttribute('aria-pressed',S.saved);b.setAttribute('aria-label',f(T.savedN,{n}));b.querySelector('span').textContent=n?f(T.savedN,{n}):T.savedB;$('comp').hidden=!S.saved||n<2;$('comp').textContent=f(T.comp,{n})}
function draw(more){
  if(!more){shown=STEP;panel();const u=used();fill($('tags'),S.saved?[]:u.map(([x,fn])=>{const b=btn('tg',x,fn);b.append(el('i','','×'));b.setAttribute('aria-label',f(T.remove,{x}));return b}).concat(u.length?[btn('tg cl2',T.clear,()=>{reset();change()})]:[]));$('added').hidden=$('added').disabled=!D.homes.some(isNew);$('sort').value=S.sort}
  tools();
  const r=result=D.homes.filter(h=>S.saved?saved.has(key(h)):ok(h)).sort(SORT[S.sort]);
  const from=more?$('list').children.length:0,items=r.slice(from,shown).map(h=>card(h));more?$('list').append(...items):$('list').replaceChildren(...items);
  if(more&&items[0])items[0].querySelector('.op').focus({preventScroll:true});
  $('cnt').textContent=r.length>1?f(T.barN,{n:num(r.length)}):r.length?T.found1:S.saved?T.noneSaved:T.none;
  $('shown').textContent=r.length>STEP?f(T.shownN,{m:num(Math.min(shown,r.length)),n:num(r.length)}):'';
  $$('[data-done]').forEach(b=>b.textContent=r.length>1?f(T.showN,{n:num(r.length)}):r.length?T.show1:T.show0);$('more').hidden=r.length<=shown;
  if(!more){groups();if(tapped){tapped=null;$('mc').hidden=true}lit=null;if(refit)fit();else $('here').hidden=true;plot();refit=true}
  const q=new URLSearchParams(),home=param().get('home');if(S.type)q.set('type',S.type);if(S.pref.size)q.set('pref',[...S.pref].join('.'));if(S.city.size)q.set('city',[...S.city].join('.'));if(S.box)q.set('box',S.box.join('_'));if(S.q)q.set('q',S.q);for(const k in NUM)if(S[k])q.set(k,S[k]);if(S.fl.size)q.set('with',[...S.fl].join('.'));if(S.sort!=='pics')q.set('sort',S.sort);if(S.saved)q.set('saved',1);if(home)q.set('home',home);
  go(q);$$('.lg a').forEach(a=>a.search=query)}
// 保存した物件を横に並べてくらべる
function compare(){
  const d=$('cp'),L=D.homes.filter(h=>saved.has(key(h))),x=el('div','in'),ac=el('div','ac'),z=el('button','',T.close),t=el('table'),w=el('div','cw');
  const h2=el('h2','',T.compT);h2.id='cpt';z.type='button';z.onclick=()=>d.close();ac.append(h2,z);
  const R=[['',h=>h[PIC].length?img(h,0,'ph'):el('div','ph',T.noPhoto)],[T.price,price],[T.area,where],[T.type,h=>T.kind[h[KIND]]],[T.layout,h=>h[LAYOUT]],[T.built,h=>h[YEAR]],[T.floor,h=>h[FLOOR]&&m2(h[FLOOR])],[T.lot,h=>h[LOT]&&m2(h[LOT])],[T.near,station],[T.park,h=>h[X].pn?(h[X].pn===1?T.pn1:f(T.pn,{n:h[X].pn})):h[PARK]!=null?T.pk[h[PARK]]:null],[T.water,h=>T.wt[h[X].wt]],[T.sewage,h=>T.sw[h[X].sw]],[T.toilet,h=>T.tl[h[X].tl]],[T.repair,h=>T.rp[h[X].rp]],
    ['',h=>{const a=el('div','ac2'),o=el('button','op',T.open);o.type='button';o.onclick=()=>{d.close();openHome(h,$('comp'))};const r=el('button','',T.drop);r.type='button';r.onclick=()=>{saved.delete(key(h));try{localStorage.setItem('akiya-homes',JSON.stringify([...saved]))}catch{}document.querySelectorAll('.sv').forEach(e=>e.dispatchEvent(new Event('sync')));S.saved?draw():tools();saved.size&&L.length>1?compare():d.close()};a.append(o,r);return a}]];
  for(const [k,g] of R){const v=L.map(g);if(k&&v.every(y=>y==null||y===''))continue;const tr=el('tr'),th=el('th','',k);th.scope='row';tr.append(th,...v.map(y=>el('td','',y==null||y===''?T.notGiven:y)));t.append(tr)}
  w.append(t);w.tabIndex=0;w.setAttribute('role','region');w.setAttribute('aria-labelledby','cpt');x.append(ac,w);d.replaceChildren(x);if(!d.open)d.showModal();z.focus()}
try{const r=await fetch('/assets/homes.json');if(!r.ok)throw 0;D=await r.json()}catch{$('cnt').textContent=T.fail;return}
const towns={};D.cities.forEach((c,i)=>(towns[c[0]]??=[]).push(i));
function read(){reset();const q=param(),n=k=>Math.max(0,+q.get(k)||0),list=k=>(q.get(k)||'').split('.').filter(Boolean);
S.type=[0,1,2].includes(n('type'))?n('type'):0;list('pref').map(Number).forEach(p=>towns[p]&&S.pref.add(p));list('city').forEach(k=>{const c=D.cities.find(c=>c[5]===k);if(c){S.city.add(k);S.pref.add(c[0])}});
for(const k in NUM)S[k]=n(k);list('with').forEach(k=>FLAG[k]&&S.fl.add(k));S.sort=SORT[q.get('sort')]?q.get('sort'):'pics';S.q=(q.get('q')||'').slice(0,60);S.saved=q.has('saved');
const b=(q.get('box')||'').split('_').map(Number);if(b.length===4&&b.every(Number.isFinite))S.box=b;
if(q.has('y82'))S.year=S.year||1982;if(q.has('park'))S.fl.add('park')}   // 前のURLも開ける
const date=new Date(D.checked+'T00:00:00Z').toLocaleDateString(en?'en-US':T.lang,{year:'numeric',month:'long',day:'numeric',timeZone:'UTC'});
const note=x=>$('find').before(el('p','note',x));
const days=Math.floor((Date.now()-new Date(D.checked+'T00:00:00+09:00'))/864e5);if(days>30)note(f(T.old,{n:days}));
$('sort').addEventListener('change',e=>{S.sort=e.target.value;refit=false;draw()});
let typing;$('q').addEventListener('input',e=>{clearTimeout(typing);typing=setTimeout(()=>{S.q=e.target.value.trim().slice(0,60);S.box=null;change()},250)});
$('q').addEventListener('keydown',e=>{if(e.key==='Enter'){clearTimeout(typing);S.q=e.target.value.trim().slice(0,60);change();$('sp').close();top()}});
$('saved').onclick=()=>{S.saved=!S.saved;if(document.body.classList.contains('mapon')&&S.saved)$('tomap').click();draw();top()};$('comp').onclick=compare;
$('more').onclick=()=>{shown+=STEP;draw(true)};
const top=()=>{if($('res').getBoundingClientRect().top<0)$('res').scrollIntoView()};
// 検索窓とフィルター
const seg=k=>$$('#sp .sh').forEach(b=>{const on=b.dataset.seg===k;b.setAttribute('aria-expanded',on);$('s-'+b.dataset.seg).hidden=!on});
$$('.bar [data-seg]').forEach(b=>b.onclick=()=>{seg(b.dataset.seg);$('sp').showModal();$('sp').querySelector(`.sh[data-seg=${b.dataset.seg}]`).focus({preventScroll:true})});
$$('#sp .sh').forEach(b=>b.onclick=()=>seg(b.dataset.seg));
$('fopen').onclick=()=>$('fd').showModal();
$$('[data-done]').forEach(b=>b.onclick=()=>{b.closest('dialog').close();top()});$$('[data-x]').forEach(b=>b.onclick=()=>b.closest('dialog').close());$$('[data-clear]').forEach(b=>b.onclick=()=>{reset();change()});
for(const i of ['sp','fd','cp','pv'])$(i).addEventListener('click',e=>{if(e.target===$(i))$(i).close()});
document.addEventListener('click',e=>{const m=document.querySelector('.mn');if(m.open&&!m.contains(e.target))m.open=false});
const noHome=()=>{const q=param();q.delete('home');go(q)};
$('dt').addEventListener('close',()=>{$('find').append($('toast'));small?.remove();small=null;$('dt').replaceChildren();if(param().has('home'))pushed?history.back():noHome();pushed=false;if(S.saved)draw();opener?.isConnected&&opener.focus({preventScroll:true})});
const sync=()=>{const k=param().get('home');if(!k){if($('pv').open)$('pv').close();return $('dt').open&&$('dt').close()}const h=D.homes.find(h=>key(h)===k);h?show(h):(note(T.gone),noHome())};
addEventListener('popstate',()=>{query=location.search;sync()});read();draw();sync();
const wide=matchMedia('(min-width:900px)');wide.addEventListener('change',()=>{if(wide.matches&&document.body.classList.contains('mapon'))$('tomap').click();openMap()});openMap()})();
