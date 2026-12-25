// /homes/ の絞り込みと、物件ごとのくわしい表示。言葉はページの #tx から読む（3つの言語で同じファイル）。
// 条件と開いている物件はURLに残す（共有できる）。保存した物件はこの端末だけに置く
(async()=>{
const $=i=>document.getElementById(i),T=JSON.parse($('tx').textContent),S=['type','pref','max','rooms','sort'],C=['y82','park','saved'];
const [NO,KIND,CITY,PRICE,YEAR,FLOOR,LOT,LAYOUT,RENT,PARK,URL,X,PIC]=Array(13).keys();
const f=(s,o)=>s.replace(/\{(\w+)\}/g,(_,k)=>o[k]),num=n=>n.toLocaleString('en-US'),yen=n=>'¥'+num(n),sep=T.lang==='en'?', ':'、';
const key=h=>`${D.cities[h[CITY]][5]}-${h[NO]}-${'brl'[h[KIND]]}`;
const MAX={0:[1e6,3e6,5e6,1e7,2e7],1:[3e4,5e4,8e4,1e5],2:[1e6,3e6,5e6,1e7,2e7]};
const STEP=24;let D,shown=STEP,saved=new Set(),pushed=false,opener;
try{saved=new Set(JSON.parse(localStorage.getItem('akiya-homes')||'[]'))}catch{}
function maxes(v){const m=$('type').value;$('max').replaceChildren(new Option(T.any,''),...MAX[m].map(n=>new Option(f(T.less,{p:yen(n)+(m==='1'?T.month:'')}),n)));$('max').value=v;if($('max').selectedIndex<0)$('max').value=''}
const el=(t,c,x)=>{const e=document.createElement(t);if(c)e.className=c;if(x!=null)e.append(x);return e};
const ja=x=>{const e=el('span','',x);e.lang='ja';return e};
const m2=n=>num(Math.round(n))+' m²'+(T.sqft?` (${num(Math.round(n*10.7639))} sq ft)`:T.tsubo?`（${num(Math.round(n*.3025*10)/10)} 坪）`:'');
const place=h=>{const c=D.cities[h[CITY]];return T.lang==='en'?`${c[1]}, ${T.pref[c[0]]}`:`${T.pref[c[0]]} ${c[2]}`};
function price(h){const r=h[PRICE]==null&&h[RENT],p=el('div','pr',r?yen(r):h[PRICE]==null?T.ask:yen(h[PRICE]));if(r||h[KIND]===1&&h[PRICE]!=null)p.append(el('small','',T.month));return p}
function where(h){const c=D.cities[h[CITY]],a=h[X].a,p=el('p','pl',place(h)+' ');if(T.lang==='en')p.append(ja(c[2]+(a?' '+a:'')));else if(a)p.append(ja(a));return p}
function saver(h){const b=el('button','sv'),x=place(h)+' '+h[NO];b.type='button';b.dataset.k=key(h);
  const set=()=>{const on=saved.has(key(h));b.textContent=on?T.saved:T.save;b.setAttribute('aria-pressed',on);b.setAttribute('aria-label',f(on?T.unsaveOne:T.saveOne,{x}))};
  set();b.addEventListener('sync',set);b.onclick=()=>{const k=key(h);saved.has(k)?saved.delete(k):saved.add(k);try{localStorage.setItem('akiya-homes',JSON.stringify([...saved]))}catch{}
    document.querySelectorAll('.sv').forEach(e=>e.dataset.k===k&&e.dispatchEvent(new Event('sync')))};return b}
function rows(list){const dl=el('dl');for(const [k,v] of list)if(v!=null)dl.append(el('dt','',k),el('dd','',v));return dl}
function img(h,i,c){const m=el('img',c);m.loading='lazy';m.decoding='async';m.alt=f(T.alt,{x:place(h)+' '+h[NO],i:i+1,n:h[PIC].length});m.src=`/photos/${h[PIC][i]}.webp`;return m}
function card(h){
  const li=el('li'),ac=el('div','ac'),o=el('button','op',T.open);o.type='button';o.setAttribute('aria-label',`${T.open}${T.lang==='en'?': ':'：'}${place(h)} ${h[NO]}`);
  o.onclick=()=>{opener=o;const q=new URLSearchParams(location.search);q.set('home',key(h));history.pushState(null,'','?'+q);pushed=true;show(h)};
  ac.append(o,saver(h));
  const p=h[PIC];li.append(p.length?img(h,0,'ph'):el('div','ph',T.noPhoto),price(h),where(h),rows([[T.orRent,h[RENT]&&h[PRICE]!=null?yen(h[RENT])+T.month:null],[T.layout,h[LAYOUT]],[T.built,h[YEAR]&&String(h[YEAR])],[T.floor,h[FLOOR]&&m2(h[FLOOR])],[T.lot,h[LOT]&&m2(h[LOT])]]),ac);return li}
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
    [T.frame,[x.w&&T.w[x.w],x.fl&&(x.fl===1?T.fl1:f(T.fl,{n:x.fl}))].filter(Boolean).join(sep)||null],[T.station,x.st&&(()=>{const [a,b]=f(T.st[x.st[1]],{s:'\n',n:x.st[2]}).split('\n'),s=el('span');s.append(a,ja(x.st[0]),b);return s})()],
    [T.park,x.pn?(x.pn===1?T.pn1:f(T.pn,{n:x.pn})):h[PARK]!=null?T.pk[h[PARK]]:null],[T.water,x.wt&&T.wt[x.wt]],[T.sewage,x.sw&&T.sw[x.sw]],[T.toilet,x.tl&&T.tl[x.tl]],[T.gas,x.gs&&T.gs[x.gs]],[T.repair,x.rp!=null?T.rp[x.rp]:null],[T.empty,x.vs&&String(x.vs)],[T.pets,x.pt!=null?T.pt[x.pt]:null],[T.no,ja(h[NO])]]));
  if(miss.length)box.append(el('p','n',f(T.missing,{x:miss.join(sep)})));
  const warn=[!land&&h[YEAR]&&h[YEAR]<1982&&'old82',x.nh&&'nh',x.nr&&'nr',x.zn&&'zn',x.ls&&'ls',x.fd&&'fd',x.fm&&'fm',(x.tl==='p'||x.sw==='n')&&'pit',x.rp===2&&'rp2'].filter(Boolean);
  if(warn.length){const u=el('ul');warn.forEach(k=>u.append(el('li','',T[k])));box.append(el('h3','',T.warn),u)}
  const a=el('a','',c[4]);a.href='tel:+81'+c[4].replace(/\D/g,'').slice(1);
  const tel=el('span');tel.append(a,` (${T.from} +81-${c[4].slice(1)})`);
  const m=el('textarea');m.lang='ja';m.setAttribute('aria-label',T.msg);
  m.value=`${c[3]} 御中\n\nはじめまして。空き家バンクの${land?'土地':'物件'}について問い合わせます。\n\n物件番号：${h[NO]}${x.a?`（${x.a}）`:''}\n\n1. この物件は、いまも募集中ですか。\n2. 見学できますか。申し込みの方法を教えてください。\n3. 海外に住む外国人でも${h[KIND]===1?'借りられますか':h[RENT]?'購入や賃借ができますか':'購入できますか'}。条件があれば教えてください。${ask.length?`\n4. 次のことを教えてください：${ask.join('、')}`:''}\n\nどうぞよろしくお願いいたします。\n\n氏名：\nメール：`;
  const cp=el('button','',T.copy);cp.type='button';cp.onclick=async()=>{try{await navigator.clipboard.writeText(m.value)}catch{m.select();document.execCommand('copy')}cp.textContent=T.copied;setTimeout(()=>cp.textContent=T.copy,2500)};
  const s=el('a','',f(T.src,{c:T.lang==='en'?c[1]:c[2]}));s.href=D.urls[h[URL]];s.rel='noopener';const n=el('p','n');n.append(s,sep+f(T.chk,{d:date}));if(h[PIC].length)n.append(el('br'),f(T.photo,{c:T.lang==='en'?c[1]:c[2]}));
  const of=el('p');of.append(ja(c[3]),el('br'),T.tel+' ',tel);
  box.append(el('h3','',T.how),el('p','',T.how1),of,el('p','',T.msg),m,cp,n);
  d.replaceChildren(box);if(!d.open)d.showModal();d.scrollTop=0}
const val=(h,i,d)=>h[i]==null?d:h[i],SORT={low:(a,b)=>val(a,PRICE,Infinity)-val(b,PRICE,Infinity)||0,high:(a,b)=>val(b,PRICE,-1)-val(a,PRICE,-1)||0,new:(a,b)=>val(b,YEAR,0)-val(a,YEAR,0)||0,big:(a,b)=>val(b,FLOOR,0)-val(a,FLOOR,0)||0,lot:(a,b)=>val(b,LOT,0)-val(a,LOT,0)||0};
function draw(keep){
  if(!keep)shown=STEP;const v=Object.fromEntries([...S.map(i=>[i,$(i).value]),...C.map(i=>[i,$(i).checked])]),land=v.type==='2';
  for(const i of['rooms','y82','park'])$(i).disabled=land;
  const r=D.homes.filter(h=>h[KIND]===+v.type&&(v.pref===''||D.cities[h[CITY]][0]===+v.pref)&&(!v.max||(h[PRICE]!=null&&h[PRICE]<=+v.max))&&(land||((!v.rooms||parseInt(h[LAYOUT])>=+v.rooms)&&(!v.y82||h[YEAR]>=1982)&&(!v.park||h[PARK]===1||h[X].pn)))&&(!v.saved||saved.has(key(h)))).sort(SORT[v.sort]);
  const from=keep?$('list').children.length:0,items=r.slice(from,shown).map(card);keep?$('list').append(...items):$('list').replaceChildren(...items);
  if(keep&&items[0])items[0].querySelector('button').focus({preventScroll:true});
  $('cnt').textContent=r.length>1?f(T.found,{n:num(r.length),m:num(Math.min(shown,r.length))}):r.length?T.found1:v.saved?T.noneSaved:T.none;
  $('more').hidden=r.length<=shown;
  const q=new URLSearchParams(),home=new URLSearchParams(location.search).get('home');for(const i of S)if($(i).value&&$(i).value!==({type:'0',sort:'low'})[i])q.set(i,$(i).value);for(const i of C)if($(i).checked)q.set(i,1);if(home)q.set('home',home);
  history.replaceState(null,'',location.pathname+(q.size?'?'+q:'')+location.hash);
  document.querySelectorAll('.lg a').forEach(a=>a.search=location.search)}
const q=new URLSearchParams(location.search);
for(const i of['type','pref','rooms','sort'])if(q.has(i)){const o=$(i).value;$(i).value=q.get(i);if($(i).selectedIndex<0)$(i).value=o}
for(const i of C)$(i).checked=q.has(i);maxes(q.get('max')||'');
try{const r=await fetch('/assets/homes.json');if(!r.ok)throw 0;D=await r.json()}catch{$('cnt').textContent=T.fail;return}
const date=new Date(D.checked+'T00:00:00Z').toLocaleDateString(T.lang==='en'?'en-US':T.lang,{year:'numeric',month:'long',day:'numeric',timeZone:'UTC'});
const note=x=>{const w=el('p','',x);w.style.fontWeight='700';$('cnt').before(w)};
const days=Math.floor((Date.now()-new Date(D.checked+'T00:00:00+09:00'))/864e5);if(days>30)note(f(T.old,{n:days}));
$('type').addEventListener('change',()=>maxes(''));
for(const i of[...S,...C])$(i).addEventListener('change',()=>draw());
$('more').onclick=()=>{shown+=STEP;draw(true)};
const noHome=()=>{const q=new URLSearchParams(location.search);q.delete('home');history.replaceState(null,'',location.pathname+(q.size?'?'+q:''))};
$('dt').addEventListener('click',e=>{if(e.target===$('dt'))$('dt').close()});
$('dt').addEventListener('close',()=>{if(new URLSearchParams(location.search).has('home'))pushed?history.back():noHome();pushed=false;opener?.focus({preventScroll:true})});
const sync=()=>{const k=new URLSearchParams(location.search).get('home');if(!k)return $('dt').open&&$('dt').close();const h=D.homes.find(h=>key(h)===k);h?show(h):(note(T.gone),noHome())};
addEventListener('popstate',sync);draw();sync()})();
