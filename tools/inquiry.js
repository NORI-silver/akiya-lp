// 物件の問い合わせ：入力 → 似た物件のおすすめ → 送信先の確認 → まとめて送信。homes.js のくわしい表示から開く。
// 送った内容は運営者のスプレッドシートに入り、窓口へ自動でメールされる（tools/receiver.gs）。
// tools/inquiry.json の open が false のあいだ、本番では /homes/?inquiry=test で開いたときだけ出る（公開前の確認用）。endpoint が空なら何も送らない見本になる。
// 入力した内容は、この画面を開いている間だけ覚える。端末・URL・アクセス解析には残さない
window.akiyaInquiry=({D,T,h:I,ui})=>{
const C=T.iqc,Q=T.iq,LIVE=!!C.endpoint;
if(!C.open&&location.hostname==='akiya.shiokonbu.com'&&new URLSearchParams(location.search).get('inquiry')!=='test')return null;
const {el,ja,f,key,place,price,rows,m2,img}=ui,en=T.lang==='en',MAX=6,PER_TOWN=2;
const V={name:'',email:'',phone:'',country:'',note:'',ask:new Set(['open'])};
const city=h=>D.cities[h[I.CITY]],office=h=>city(h)[3];

// ---- 似た物件。場所・価格・広さ・部屋数・年だけで機械的に選ぶ（人の判断、紹介料、特定の物件の優先は入れない）
const near=(a,b,span)=>a&&b?Math.max(0,1-Math.abs(Math.log(a/b))/Math.log(span)):0;
function similar(h){
  const land=h[I.KIND]===2,rooms=x=>parseInt(x[I.LAYOUT])||0,c=city(h);
  const scored=D.homes.filter(x=>x!==h&&x[I.KIND]===h[I.KIND]).map(x=>{
    const why=[],k=city(x);let s=0;
    if(k===c){s+=1.5;why.push('town')}else if(k[0]===c[0]){s+=1.5;why.push('pref')}
    const p=near(h[I.PRICE],x[I.PRICE],2);s+=3*p;if(p>.6)why.push('price');
    const l=near(h[I.LOT],x[I.LOT],2);s+=(land?2.5:.8)*l;if(l>.7)why.push('lot');
    if(!land){
      const a=near(h[I.FLOOR],x[I.FLOOR],1.8);s+=1.5*a;if(a>.7)why.push('floor');
      if(rooms(h)&&rooms(h)===rooms(x)){s+=1;why.push('rooms')}
      if(h[I.YEAR]&&x[I.YEAR]&&Math.abs(h[I.YEAR]-x[I.YEAR])<=8){s+=.7;why.push('year')}
    }
    return {x,s,why}}).filter(r=>r.why.length>=2).sort((a,b)=>b.s-a.s||(key(a.x)<key(b.x)?-1:1));
  // 1つの市町にかたよらないようにする
  const n=new Map(),out=[];
  for(const r of scored){const k=r.x[I.CITY],m=n.get(k)||0;if(m<PER_TOWN){n.set(k,m+1);out.push(r);if(out.length===MAX)break}}
  return out}

// ---- 窓口ごとの日本語の問い合わせ文。1つの窓口に1通。実際に送る文は receiver.gs が同じ形で作るので、直すときは両方直す
const ASK={open:()=>'この物件は、いまも募集中ですか。',view:()=>'見学できますか。申し込みの方法を教えてください。',
  abroad:h=>`海外に住む外国人でも${h[I.KIND]===1?'借りられますか':'購入できますか'}。条件があれば教えてください。`,cost:()=>'価格のほかにかかる費用や、利用の条件（移住、年齢など）を教えてください。'};
function groups(list){const m=new Map();list.forEach(h=>{const o=office(h);m.has(o)?m.get(o).push(h):m.set(o,[h])});return [...m].map(([o,homes])=>({office:o,homes}))}
function letter({office:o,homes}){
  const asks=Object.keys(ASK).filter(k=>V.ask.has(k)).map((k,i)=>`${i+1}. ${ASK[k](homes[0])}`);
  return [`${o} 御中`,'はじめまして。空き家バンクの次の物件について問い合わせます。',
    homes.map(h=>`・物件番号：${h[I.NO]}${h[I.X].a?`（${h[I.X].a}）`:''}`).join('\n'),
    ...asks.length?[asks.join('\n')]:[],...V.note?[`本人からのメッセージ（原文のまま）：\n${V.note}`]:[],
    ['氏名：'+V.name,'メール：'+V.email,...V.phone?['電話：'+V.phone]:[],...V.country?['住んでいる国・地域：'+V.country]:[]].join('\n'),
    'この問い合わせは Akiya Guide Japan（https://akiya.shiokonbu.com/homes/）の利用者からのもので、サイトの運営者が取り次いでいます。\nご返信は、上の本人のメールアドレスへ直接お願いいたします。運営者は、交渉や契約には関わりません。'].join('\n\n')}

// ---- 画面
const d=el('dialog');d.id='iq';d.setAttribute('aria-labelledby','iqt');document.body.append(d);
let home,recs,picked,id,busy=false;
const btn=(x,fn,c)=>{const b=el('button',c||'',x);b.type='button';b.onclick=fn;return b};
const homeName=h=>`${place(h)} ${T.no} ${h[I.NO]}`;
function screen(step,title,kids){
  const box=el('div','in'),ac=el('div','ac'),h2=el('h2','',title);h2.id='iqt';h2.tabIndex=-1;
  ac.append(el('span','stp',step?f(Q.step,{n:step}):''),btn(T.close,()=>d.close()));
  box.append(ac,...LIVE?[]:[el('p','pv',Q.preview)],h2,...kids);d.replaceChildren(box);if(!d.open)d.showModal();d.scrollTop=0;h2.focus({preventScroll:true})}
function brief(h){const b=el('div','bf'),t=el('div');
  b.append(h[I.PIC].length?img(h,0,'ph'):el('div','ph',T.noPhoto),t);
  t.append(price(h),el('p','pl',place(h)),rows([[T.layout,h[I.LAYOUT]],[T.built,h[I.YEAR]&&String(h[I.YEAR])],[T.floor,h[I.FLOOR]&&m2(h[I.FLOOR])],[T.lot,h[I.LOT]&&m2(h[I.LOT])],[T.no,ja(h[I.NO])]]));return b}

// 1. 入力
function form(){
  const fm=el('form'),field=(k,o={})=>{const l=el('label','fd'),i=el(o.area?'textarea':'input');
    l.append(el('b','',Q[k]),...o.required?[]:[el('small','',Q.optional)],i);
    if(o.area)i.rows=4;else i.type=o.type||'text';i.name=k;i.value=V[k];i.maxLength=o.max||100;i.required=!!o.required;if(o.auto)i.autocomplete=o.auto;
    i.oninput=()=>{V[k]=i.value.trim();i.setCustomValidity(o.required&&!V[k]?Q.need:'')};return l};
  const fs=el('fieldset');fs.append(el('legend','',Q.ask),...Object.keys(ASK).map(k=>{const l=el('label','ck'),i=el('input');i.type='checkbox';i.checked=V.ask.has(k);
    i.onchange=()=>i.checked?V.ask.add(k):V.ask.delete(k);l.append(i,el('span','',Q.asks[k]));return l}));
  const go=el('button','op',Q.next);go.type='submit';
  fm.append(field('name',{required:1,auto:'name'}),field('email',{required:1,type:'email',auto:'email',max:200}),field('phone',{type:'tel',auto:'tel',max:40}),field('country',{auto:'country-name'}),fs,field('note',{area:1,max:1000}),el('p','n',Q.purpose),go);
  fm.onsubmit=e=>{e.preventDefault();recs.length?suggest():confirm()};
  screen(1,Q.t1,[brief(home),fm])}

// 2. 似た物件。はじめは選ばれていない状態にして、本人が選んだ物件だけに送る
function suggest(){
  const ul=el('ul','rc'),all=btn('',()=>{const on=picked.size<recs.length;recs.forEach(r=>on?picked.add(r.x):picked.delete(r.x));sync()}),go=btn('',confirm,'op'),live=el('p','n');live.setAttribute('aria-live','polite');
  const boxes=recs.map(({x,why})=>{const li=el('li'),l=el('label'),i=el('input'),hd=el('span','hd'),w=el('p','why');
    i.type='checkbox';i.setAttribute('aria-label',f(Q.addOne,{x:homeName(x)}));i.onchange=()=>{i.checked?picked.add(x):picked.delete(x);sync()};
    hd.append(i,el('b','',Q.add));why.forEach(k=>w.append(el('span','',Q.why[k])));
    const o=el('p','n',Q.office+' ');o.append(ja(office(x)));l.append(hd,brief(x),w,o);li.append(l);ul.append(li);return [i,x,li]});
  const sync=()=>{boxes.forEach(([i,x,li])=>{i.checked=picked.has(x);li.classList.toggle('on',i.checked)});all.textContent=picked.size===recs.length?Q.none:f(Q.all,{n:recs.length});
    go.textContent=picked.size?f(Q.goN,{n:picked.size+1}):Q.go1;live.textContent=f(Q.picked,{n:picked.size})};
  sync();const nav=el('div','nv');nav.append(btn(Q.back,form),go);
  screen(2,Q.t2,[el('p','',Q.lead2),el('p','n',Q.how2),all,ul,live,nav])}

// 3. 送信先と文面の確認
function confirm(){
  id=crypto.randomUUID();   // 送り直しでも同じ番号にして、受け取る側で二重に送らないようにする
  const list=[home,...recs.map(r=>r.x).filter(x=>picked.has(x))],gs=groups(list),ul=el('ul','gs');
  gs.forEach(g=>{const li=el('li'),dt=el('details'),pre=el('pre','',letter(g)),b=el('b');b.lang='ja';b.append(g.office);pre.lang='ja';
    dt.append(el('summary','',Q.letter),pre);li.append(b,...g.homes.map(h=>{const p=el('p','',homeName(h)+' ');if(picked.has(h))p.append(btn(T.drop,()=>{picked.delete(h);confirm()},'rm'));return p}),dt);ul.append(li)});
  const you=rows([[Q.name,V.name],[Q.email,V.email],[Q.phone,V.phone||null],[Q.country,V.country||null]]);
  const fm=el('form'),l=el('label','ck'),i=el('input'),err=el('p','er'),nav=el('div','nv'),go=el('button','op',gs.length>1?f(Q.sendN,{n:list.length}):Q.send1);
  i.type='checkbox';i.required=true;l.append(i,el('span','',Q.agree));err.setAttribute('role','alert');go.type='submit';
  nav.append(btn(Q.back,recs.length?suggest:form),go);
  fm.append(l,el('p','n',f(Q.keep,{n:C.keep_days})),err,nav);
  fm.onsubmit=async e=>{e.preventDefault();if(busy)return;busy=true;err.textContent='';go.disabled=true;go.textContent=Q.sending;
    const ok=await send(gs);busy=false;if(!d.open)return ok&&(home=null);if(ok)return done(list);err.textContent=Q.failed;go.disabled=false;go.textContent=Q.again};
  screen(recs.length?3:2,Q.t3,[el('p','',f(Q.lead3,{n:list.length,m:gs.length})),ul,el('h3','',Q.you),you,fm])}

async function send(gs){
  if(!LIVE)return true;   // 見本では、どこにも送らない
  try{const r=await fetch(C.endpoint,{method:'POST',credentials:'omit',referrerPolicy:'no-referrer',headers:{'Content-Type':'text/plain'},signal:AbortSignal.timeout(40000),   // Apps Script は事前確認（OPTIONS）に答えないので text/plain で送る
    body:JSON.stringify({id,lang:T.lang,agreed:true,name:V.name,email:V.email,phone:V.phone,country:V.country,note:V.note,asks:[...V.ask],
      homes:gs.flatMap(g=>g.homes.map(key))})});
    return r.ok&&(await r.json()).ok===true}catch{return false}}
function done(list){screen(0,LIVE?Q.t4:Q.t4p,[el('p','',LIVE?f(Q.done,{e:V.email}):Q.donep),el('ul','')].map((e,i)=>{if(i)list.forEach(h=>e.append(el('li','',homeName(h))));return e}).concat(btn(T.close,()=>d.close(),'op')));home=null}

d.addEventListener('click',e=>{if(e.target===d&&!home)d.close()});   // 入力の途中で、外側に触れて消えないようにする
return h=>btn(Q.open,()=>{if(busy)return;if(h!==home){home=h;recs=similar(h);picked=new Set}form()},'op iqo')};
