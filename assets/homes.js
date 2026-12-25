// /homes/ の絞り込み。条件はURLに残す（共有できる）。保存した物件はこの端末だけに置く
(async()=>{
const $=i=>document.getElementById(i),S=['type','pref','max','rooms','sort'],C=['y82','park','nofarm','saved'];
const [ID,KIND,CITY,PRICE,YEAR,FLOOR,LOT,LAYOUT,STATION,MAT,PARK,DRAIN,FARM]=Array(13).keys();
const MAX={0:[1e6,3e6,5e6,1e7,2e7],1:[3e4,5e4,8e4,1e5],2:[1e6,3e6,5e6,1e7,2e7]};
const yen=n=>'¥'+n.toLocaleString('en-US'),STEP=24;let D,shown=STEP,saved=new Set();
try{saved=new Set(JSON.parse(localStorage.getItem('akiya-homes')||'[]'))}catch{}
function maxes(v){$('max').replaceChildren(new Option('Any price',''),...MAX[$('type').value].map(n=>new Option(yen(n)+($('type').value==='1'?' a month':'')+' or less',n)));$('max').value=v;if($('max').selectedIndex<0)$('max').value=''}
const el=(t,c,x)=>{const e=document.createElement(t);if(c)e.className=c;if(x!=null)e.append(x);return e};
const m2=n=>Math.round(n).toLocaleString('en-US')+' m² ('+Math.round(n*10.7639).toLocaleString('en-US')+' sq ft)';
function card(h){
  const c=D.cities[h[CITY]],li=el('li'),p=el('div','pr',h[PRICE]==null?'Price not recorded':yen(h[PRICE]));
  if(h[KIND]===1&&h[PRICE]!=null)p.append(el('small','',' a month'));
  const pl=el('p','pl',`${c[1]}, ${D.pref[c[0]]} `),ja=el('span','n',c[2]);ja.lang='ja';pl.append(ja);
  const dl=el('dl'),add=(k,v)=>{dl.append(el('dt','',k),el('dd','',v))},NR='Not recorded';
  if(h[KIND]!==2){add('Layout',h[LAYOUT]||NR);add('Built',h[YEAR]?h[YEAR]+(h[MAT]!=null?', '+D.mats[h[MAT]].toLowerCase():''):NR);add('Floor area',h[FLOOR]?m2(h[FLOOR]):NR)}
  add('Plot',h[LOT]?m2(h[LOT]):NR);
  if(h[STATION]){const s=el('span','',h[STATION]);s.lang='ja';add('Station',s)}
  if(h[DRAIN]!=null)add('Drainage',D.drains[h[DRAIN]]);
  if(h[PARK]!=null)add('Parking',['None','On site','Nearby'][h[PARK]]);
  if(h[FARM])add('Farmland','Included');
  add('Record',String(h[ID]));
  const ac=el('div','ac'),b=el('button','sv'),a=el('a','',c[1]+' official site');a.href=c[3];a.rel='noopener';
  const set=()=>{const on=saved.has(h[ID]);b.textContent=on?'Saved':'Save';b.setAttribute('aria-pressed',on);b.setAttribute('aria-label',`${on?'Remove saved':'Save'} record ${h[ID]}`)};
  b.type='button';set();b.onclick=()=>{saved.has(h[ID])?saved.delete(h[ID]):saved.add(h[ID]);try{localStorage.setItem('akiya-homes',JSON.stringify([...saved]))}catch{}set()};
  ac.append(b,a);li.append(p,pl,dl,ac);return li}
const val=(h,i,d)=>h[i]==null?d:h[i],SORT={low:(a,b)=>val(a,PRICE,Infinity)-val(b,PRICE,Infinity)||a[ID]-b[ID],high:(a,b)=>val(b,PRICE,-1)-val(a,PRICE,-1)||a[ID]-b[ID],new:(a,b)=>val(b,YEAR,0)-val(a,YEAR,0)||a[ID]-b[ID],big:(a,b)=>val(b,FLOOR,0)-val(a,FLOOR,0)||a[ID]-b[ID],lot:(a,b)=>val(b,LOT,0)-val(a,LOT,0)||a[ID]-b[ID]};
function draw(keep){
  if(!keep)shown=STEP;const v=Object.fromEntries([...S.map(i=>[i,$(i).value]),...C.map(i=>[i,$(i).checked])]),land=v.type==='2';
  for(const i of['rooms','y82','park'])$(i).disabled=land;
  const r=D.homes.filter(h=>h[KIND]===+v.type&&(v.pref===''||D.cities[h[CITY]][0]===+v.pref)&&(!v.max||(h[PRICE]!=null&&h[PRICE]<=+v.max))&&(land||((!v.rooms||parseInt(h[LAYOUT])>=+v.rooms)&&(!v.y82||h[YEAR]>=1982)&&(!v.park||h[PARK]===1)))&&(!v.nofarm||!h[FARM])&&(!v.saved||saved.has(h[ID]))).sort(SORT[v.sort]);
  const from=keep?$('list').children.length:0,items=r.slice(from,shown).map(card);keep?$('list').append(...items):$('list').replaceChildren(...items);
  if(keep&&items[0])items[0].querySelector('button').focus({preventScroll:true});
  $('cnt').textContent=r.length?`${r.length.toLocaleString('en-US')} listing${r.length>1?'s':''} found. Showing ${Math.min(shown,r.length).toLocaleString('en-US')}.`:v.saved?'No saved listings match. Press Save on a listing to keep it here.':'No listings match. Try a higher price or fewer conditions.';
  $('more').hidden=r.length<=shown;
  const q=new URLSearchParams();for(const i of S)if($(i).value&&$(i).value!==({type:'0',sort:'low'})[i])q.set(i,$(i).value);for(const i of C)if($(i).checked)q.set(i,1);
  history.replaceState(null,'',location.pathname+(q.size?'?'+q:'')+location.hash)}
const q=new URLSearchParams(location.search);
for(const i of['type','pref','rooms','sort'])if(q.has(i)){const o=$(i).value;$(i).value=q.get(i);if($(i).selectedIndex<0)$(i).value=o}
for(const i of C)$(i).checked=q.has(i);maxes(q.get('max')||'');
try{const r=await fetch('/assets/homes.json');if(!r.ok)throw 0;D=await r.json()}catch{$('cnt').textContent='The listings did not load. Reload the page to try again.';return}
$('type').addEventListener('change',()=>maxes(''));
for(const i of[...S,...C])$(i).addEventListener('change',()=>draw());
$('more').onclick=()=>{shown+=STEP;draw(true)};draw()})();
