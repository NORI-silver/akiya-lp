"""/homes/（募集中の空き家をさがすページ）。英語・簡体字・繁体字で同じものを作る。
- 一覧：tools/listings.json（tools/towns.py が市区町村の公式ページから取り出したもの）
- 県ごとの価格の目安：tools/homes.json（国の公開データ。tools/fetch_homes.py）
- 文章：tools/text_en.py・text_hans.py・text_hant.py。画面の動き：tools/homes.js
- 地図：tools/japan.json（Natural Earth、著作権なし）。初めて見つけた日：tools/seen.json"""
import hashlib,json,os,re,statistics,datetime
HERE=os.path.dirname(os.path.abspath(__file__));J=lambda n:json.load(open(f'{HERE}/{n}.json',encoding='utf-8'))
INQ,MAIL=J('inquiry'),J('office_mail')   # 問い合わせを受け取るURLと控えを消すまでの日数／窓口のメール（公式の資料で確かめたものだけ。2つ目は出典）
LIVE=bool(INQ['endpoint'])   # 空のあいだは、本番にフォームを出さない
assert not LIVE or INQ['endpoint'].startswith('https://') and INQ['keep_days']>0
L,REC,OFFICE=J('listings'),J('homes'),J('offices');HOMES=L['homes'];CITY={m['code']:m for m in J('cities')}
PREF='Hokkaido Aomori Iwate Miyagi Akita Yamagata Fukushima Ibaraki Tochigi Gunma Saitama Chiba Tokyo Kanagawa Niigata Toyama Ishikawa Fukui Yamanashi Nagano Gifu Shizuoka Aichi Mie Shiga Kyoto Osaka Hyogo Nara Wakayama Tottori Shimane Okayama Hiroshima Yamaguchi Tokushima Kagawa Ehime Kochi Fukuoka Saga Nagasaki Kumamoto Oita Miyazaki Kagoshima Okinawa'.split()
EN_DATE=lambda d:f'{d:%B} {d.day}, {d.year}'
day=lambda s,f=EN_DATE:f(datetime.date.fromisoformat(s))
CHECKED=day(L['checked'])
N={k:sum(h['k']==k for h in HOMES) for k in('buy','rent','land')};NC=len({h['c'] for h in HOMES})
EN={'南アルプス市':'Minami-Alps','ニセコ町':'Niseko-cho'}   # かな読みのローマ字が英語の表記とちがう
def city_en(m):
    if m['name'] in EN:return EN[m['name']]
    s=re.sub(r'-\d+$','',m['slug']);s=re.sub(r'-shi$','',s)
    return s[0].upper()+s[1:]
EXTRA='a st ng zn nr nh ls fd fm w fl vs pn tl sw wt gs rp pt'.split()
SEEN=J('seen')   # 物件を初めて見つけた日（tools/weekly.py が書き足す）。base は数え始めの日で、この日のものは「新着」にしない
def first(h):
    d=SEEN['homes'].get('-'.join((h['c'],h['no'],h['k'][0])))
    return {'d':d} if d and d>SEEN['base'] else {}
PH=J('photo_refs');SHOWN=os.path.join(os.path.dirname(HERE),'photos')
def pics(h):
    """目で見て確かめ、photos/ に置いた写真だけ"""
    return [n[:-5] for n in(hashlib.sha1(u.encode()).hexdigest()[:12]+'.webp' for u in PH.get('-'.join((h['c'],h['no'],h['k'][0])),[])) if os.path.exists(f'{SHOWN}/{n}')]
def data():
    """ページが読む小さいJSON。cities=[県の番号,ローマ字,日本語,担当の窓口,電話]、homes の並びは homes.js の先頭の定数と同じ"""
    cs=sorted({h['c'] for h in HOMES});ix={c:i for i,c in enumerate(cs)};us=sorted({h['u'] for h in HOMES});ux={u:i for i,u in enumerate(us)}
    return json.dumps({'checked':L['checked'],'pref':JA,'urls':us,'cities':[[int(c[:2])-1,city_en(CITY[c]),CITY[c]['name'],*OFFICE[c],c] for c in cs],
      'homes':[[h['no'],'brl'.index(h['k'][0]),ix[h['c']],h.get('p'),h.get('y'),h.get('f'),h.get('g'),h.get('l'),h.get('r'),h.get('pk'),ux[h['u']],{k:h[k] for k in EXTRA if k in h}|first(h),pics(h)] for h in HOMES]},ensure_ascii=False,separators=(',',':'))
JA='北海道 青森県 岩手県 宮城県 秋田県 山形県 福島県 茨城県 栃木県 群馬県 埼玉県 千葉県 東京都 神奈川県 新潟県 富山県 石川県 福井県 山梨県 長野県 岐阜県 静岡県 愛知県 三重県 滋賀県 京都府 大阪府 兵庫県 奈良県 和歌山県 鳥取県 島根県 岡山県 広島県 山口県 徳島県 香川県 愛媛県 高知県 福岡県 佐賀県 長崎県 熊本県 大分県 宮崎県 鹿児島県 沖縄県'.split()   # 日本語で探す人のため
def offices():
    """受け取る側（tools/receiver.gs）が読む、窓口の名前とメール。メールが分からない窓口は空"""
    return json.dumps({c:[OFFICE[c][0],MAIL.get(c,[''])[0]] for c in sorted({h['c'] for h in HOMES})},ensure_ascii=False,indent=0)
def yen(n):return f'¥{n:,.0f}'
def pref_rows(names):
    o=[]
    for i,p in enumerate(names,1):
        ps=[h['p'] for h in REC['homes'] if h['k']=='buy' and int(h['c'][:2])==i and 'p' in h]
        if len(ps)>=10:o.append((len(ps),[p,f'{len(ps):,}',yen(statistics.median(ps)),f'{sum(x<=3000000 for x in ps)/len(ps):.0%}']))
    return [r for _,r in sorted(o,key=lambda x:-x[0])]
INQ_CSS='''
#iq{width:min(680px,100%);max-width:100%;max-height:100dvh;margin:auto;padding:0;border:0;color:var(--ink);background:#fff}#iq::backdrop{background:rgb(20 32 27/.6)}#iq .in{padding:0 24px 30px}#iq .ac{position:sticky;top:0;z-index:1;background:#fff;display:flex;justify-content:space-between;align-items:center;gap:12px;padding:12px 0}#iq button{min-height:48px;padding:0 18px;font-size:16px}#iq h2{font-size:28px;margin:8px 0 12px;outline:0}#iq h3{margin:26px 0 8px;font-size:19px}.stp{color:var(--sub);font-size:16px}.pv{background:#fff3cd;padding:10px 14px;font-size:16px;margin:0 0 8px}
.bf{display:grid;grid-template-columns:150px minmax(0,1fr);gap:16px;align-items:start}.bf .ph{margin:0}.bf .pr{font-size:22px}.bf .pl{margin:0 0 6px;font-size:16px}#iq dl{display:grid;grid-template-columns:auto 1fr;gap:2px 14px;margin:0;font-size:15px;line-height:1.5}#iq dt{color:var(--sub)}#iq dd{margin:0;overflow-wrap:anywhere}
#iq form{display:grid;gap:16px;margin-top:22px}#iq form p{margin:0}.fd small{color:var(--sub);font-size:14px;margin-left:8px}.fd input,.fd textarea{display:block;width:100%;min-height:50px;font:inherit;font-size:17px;padding:10px 12px;margin-top:4px;border:2px solid var(--ink);border-radius:0;background:#fff;color:var(--ink)}#iq fieldset{border:0;margin:0;padding:0;min-width:0}#iq legend{padding:0;font-weight:700}.ck{display:grid;grid-template-columns:24px 1fr;gap:12px;align-items:start;padding:10px 0;font-size:17px;line-height:1.45;cursor:pointer}#iq input[type=checkbox]{width:24px;height:24px;margin:0;accent-color:var(--ac)}
.rc,.gs{list-style:none;padding:0;margin:16px 0}.rc>li{margin:0 0 14px;border:2px solid var(--ln)}.rc>li.on{border-color:var(--ac);background:#f0f6f3}.rc label{display:block;padding:12px 14px;cursor:pointer}.rc .hd{display:flex;gap:12px;align-items:center;min-height:36px;margin-bottom:10px}.rc p.n{margin:0;font-size:15px}.why{display:flex;flex-wrap:wrap;gap:6px;margin:12px 0 8px}.why span{background:#e6efe9;padding:2px 10px;font-size:14px}.rc .on .why span,.rc li.on .why span{background:#fff}
.gs>li{margin:0;padding:14px 0;border-top:1px solid var(--ln)}.gs p{margin:4px 0;font-size:16px}.gs summary{cursor:pointer;min-height:44px;display:flex;align-items:center;color:var(--ac);font-size:16px;text-decoration:underline}.gs pre{white-space:pre-wrap;overflow-wrap:anywhere;font:15px/1.7 "Hiragino Sans","Noto Sans JP",sans-serif;background:#f4f7f6;padding:14px;margin:0}#iq .rm{min-height:44px;padding:0 10px;font-size:15px;border:0;text-decoration:underline}.nv{display:flex;gap:10px;position:sticky;bottom:0;background:#fff;padding:12px 0}.nv .op{flex:1}.er{color:#a3160b;font-weight:700}.er:empty{display:none}#dt .iqo{min-height:54px;width:100%;margin:0 0 18px}
@media(max-width:600px){#iq{width:100%;height:100dvh;margin:0}#iq .in{padding-inline:20px}.bf{grid-template-columns:116px minmax(0,1fr);gap:12px}}'''
CSS='''main>.homes{max-width:none}.homes h2.s{font-size:24px;margin:38px 0 12px}.homes .s+p{margin:0 0 14px}
.ch{display:inline-flex;align-items:center;gap:8px;min-height:44px;padding:4px 14px;border:1px solid var(--sub);background:#fff;color:var(--ink);font-size:16px;font-weight:500;line-height:1.3;text-align:left;text-decoration:none}.ch small{color:var(--sub);font-size:14px;font-weight:400}.ch:hover{background:#fff;border-color:var(--ac);color:var(--ac)}.ch[aria-pressed=true],.ch[aria-pressed=true]:hover{background:var(--ac);border-color:var(--ac);color:#fff}.ch[aria-pressed=true] small{color:#fff}.ch:disabled,.ch:disabled:hover{color:var(--sub);border-color:var(--ln);cursor:default}
.regs{display:grid;gap:14px}.rg{display:flex;flex-wrap:wrap;gap:8px}.rg b{flex:0 0 100%;font-size:15px}#towns{margin-top:18px;padding-top:16px;border-top:2px solid var(--ink)}#towns[hidden]{display:none}.at{max-width:none;grid-template-columns:repeat(auto-fit,minmax(min(300px,100%),1fr));gap:18px 40px;align-items:start;margin:20px 0 26px}.quick{display:flex;flex-wrap:wrap;gap:8px}
.kind{display:grid;grid-template-columns:repeat(3,1fr);border:2px solid var(--ink)}.kd{border:0;justify-content:center;font-weight:700;min-height:56px;font-size:18px;text-align:center}.kd+.kd{border-left:2px solid var(--ink)}
.where{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.25fr);gap:28px 40px;align-items:start}.jp{display:block;width:100%;height:auto;overflow:visible}.jp path{fill:#e6eae8;stroke:#fff;stroke-width:1}.jp .has{fill:#7fb39c;cursor:pointer}.jp .has:hover{fill:#3f8a69}.jp .has.no{fill:#c4d6cd;cursor:default}.jp .has.on{fill:var(--ink)}.jp text{font:600 20px var(--f);text-anchor:middle;fill:var(--ink);stroke:#fff;stroke-width:4px;paint-order:stroke;pointer-events:none}
.find{display:grid;grid-template-columns:290px minmax(0,1fr);gap:0 40px;align-items:start;margin-top:44px;border-top:2px solid var(--ink);padding-top:20px}#cond summary{font-size:22px;font-weight:700;cursor:pointer;min-height:48px;display:flex;align-items:center}.cd{display:grid;gap:14px}.cd>label,.rh label{font-size:15px;color:var(--sub)}.homes select,#q{display:block;width:100%;font:inherit;font-size:16px;color:var(--ink);min-height:48px;padding:0 10px;border:2px solid var(--ink);background:#fff;border-radius:0;margin-top:4px;-webkit-appearance:auto;appearance:auto}
.cd fieldset{border:0;padding:0;margin:8px 0 0;min-width:0}.cd legend{padding:0;font-weight:700}.cd fieldset label{display:grid;grid-template-columns:22px 1fr;gap:10px;align-items:center;min-height:44px;font-size:16px;line-height:1.35;cursor:pointer}.cd input[type=checkbox]{width:22px;height:22px;margin:0;accent-color:var(--ac)}.cd small{color:var(--sub);font-size:14px}.cd label:has(input:disabled){color:var(--sub);cursor:default}.cd [hidden]{display:none!important}
#res{scroll-margin-top:12px;min-width:0}.rh{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:end;gap:8px 20px}.sb,#tags{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0}#tags:empty{display:none}.sb button{min-height:44px;font-size:16px;padding:0 16px}.sb button[hidden]{display:none}#saved[aria-pressed=true]{background:var(--ac);border-color:var(--ac);color:#fff}.tg{min-height:44px;padding:0 12px;font-size:15px;font-weight:500;border:0;background:#e6efe9;color:var(--ink);display:inline-flex;gap:8px;align-items:center;text-align:left}.tg i{font-style:normal}.tg.cl{background:none;text-decoration:underline}
.phb{position:relative}.phb img{cursor:pointer}.pn,.nw{position:absolute;padding:2px 10px;font-size:14px;line-height:1.6}.pn{right:0;bottom:14px;background:rgb(20 32 27/.82);color:#fff}.nw{left:0;top:0;background:var(--ac);color:#fff;font-weight:700}
#bar{position:fixed;z-index:5;left:0;right:0;bottom:0;display:flex;justify-content:space-between;align-items:center;gap:12px;padding:10px 22px calc(10px + env(safe-area-inset-bottom));background:#fff;border-top:2px solid var(--ink);font-weight:700}#bar[hidden]{display:none}#bar button{background:var(--ink);color:#fff;border-color:var(--ink);font-size:16px;flex:none}
#cp{width:min(1080px,100%);max-width:100%;max-height:100dvh;margin:auto;padding:0;border:0;color:var(--ink);background:#fff}#cp::backdrop{background:rgb(20 32 27/.6)}#cp .in{padding:0 24px 24px}#cp .ac{display:flex;justify-content:space-between;align-items:center;gap:12px;padding:14px 0}#cp h2{margin:0;font-size:24px}.cw{overflow-x:auto}#cp table{border-collapse:collapse;width:auto;min-width:0}#cp td,#cp th{width:220px;min-width:200px;padding:10px 12px 10px 0;border:0;border-bottom:1px solid var(--ln);vertical-align:top;text-align:left;font-size:16px;white-space:normal;background:#fff}#cp th{position:sticky;left:0;z-index:1;width:110px;min-width:110px;color:var(--sub);font-weight:400}#cp .ph{margin:0}.ac2{display:flex;flex-wrap:wrap;gap:8px}.ac2 button{min-height:44px;padding:0 14px;font-size:15px}
@media(min-width:900px){#cond summary{display:none}#bar{display:none}.find .hl{grid-template-columns:1fr 1fr}}@media(max-width:899px){.find{grid-template-columns:minmax(0,1fr);gap:18px}#cond{border:2px solid var(--ink);padding:0 14px}#cond[open]{padding-bottom:16px}}@media(max-width:700px){.where{grid-template-columns:minmax(0,1fr)}.jp{max-width:340px;margin:0 auto}.jp text{font-size:24px}.kd{flex-direction:column;gap:0;padding:6px 4px;font-size:16px}#cp .in{padding-inline:16px}#cp td,#cp th{min-width:160px}#cp th{min-width:88px;width:88px;font-size:14px}}
.ph{display:block;width:100%;aspect-ratio:4/3;object-fit:cover;background:#eef1ef;margin:0 0 14px}div.ph{display:grid;place-items:center;color:var(--sub);font-size:16px}.gal{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:16px 0 0}.gal img{display:block;width:100%;height:100%;object-fit:cover;aspect-ratio:4/3;background:#eef1ef}.gal img:first-child,.gal img:last-child:nth-child(even){grid-column:1/-1}.gal img:first-child{height:auto;aspect-ratio:auto;max-height:76vh;object-fit:contain}
#cnt{font-weight:700;margin:0;font-size:20px;outline:0}.hl{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(min(300px,100%),1fr));gap:0 32px}.hl>li{margin:0;padding:18px 0 22px;border-top:2px solid var(--ink);display:flex;flex-direction:column}.pr{font-size:27px;font-weight:700;line-height:1.25;letter-spacing:-.02em}.pr small{font-size:16px;font-weight:400;letter-spacing:0}.pl{margin:2px 0 10px}.hl dl,#dt dl{display:grid;grid-template-columns:auto 1fr;gap:3px 16px;margin:0 0 14px;font-size:16px;line-height:1.5}.hl dt,#dt dt{color:var(--sub)}.hl dd,#dt dd{margin:0}.hl .ac{margin-top:auto;display:flex;flex-wrap:wrap;gap:8px 12px}.hl button,#dt .ac button{min-height:46px;padding:0 18px;font-size:16px}.op{background:var(--ink);color:#fff}.op:hover{background:var(--ac);border-color:var(--ac)}.sv[aria-pressed=true]{background:var(--ac);border-color:var(--ac);color:#fff}
#dt{width:min(720px,100%);max-width:100%;max-height:100dvh;margin:auto;padding:0;border:0;color:var(--ink);background:#fff}#dt::backdrop{background:rgb(20 32 27/.6)}#dt .in{padding:0 24px 30px}#dt .ac{position:sticky;top:0;background:#fff;display:flex;justify-content:space-between;gap:12px;padding:14px 0;z-index:1}#dt h2{font-size:30px;margin:8px 0 0}#dt h3{margin:28px 0 10px;border-top:2px solid var(--ink);padding-top:16px}#dt dl{font-size:17px;gap:0 20px}#dt dt,#dt dd{padding:8px 0;border-bottom:1px solid var(--ln)}#dt ul{margin:0}#dt textarea{display:block;width:100%;height:250px;font:16px/1.7 "Hiragino Sans","Noto Sans JP",sans-serif;padding:14px;border:1px solid var(--sub);border-radius:0;color:var(--ink);background:#fff;margin:0 0 12px;resize:vertical}#dt .n{margin:20px 0 0}@media(max-width:600px){#dt{width:100%;height:100dvh;margin:0}#dt .in{padding-inline:20px}}'''+INQ_CSS
def fill(t,s,**k):return s.format(**{'n':f'{len(HOMES):,}','buy':f"{N['buy']:,}",'rent':f"{N['rent']:,}",'land':f"{N['land']:,}",'nc':NC,'d':day(L['checked'],t.DATE),'a':day(REC['as_of'],t.DATE),'p':day(REC['published'],t.DATE),'u':REC['source'],**k})
def area(t):
    """トップに置く、県から探す入口。件数は売り家だけ（開いた先の最初の画面と同じ）"""
    names=getattr(t,'PREF',PREF);c={}
    for h in HOMES:
        if h['k']=='buy':i=int(h['c'][:2])-1;c[i]=c.get(i,0)+1
    rg=''.join(f'<div class="rg"><b>{x}</b>'+''.join(f'<a class="ch" href="{t.BASE}/homes/?pref={i}">{names[i]}<small>{c[i]}</small></a>' for i in ps)+'</div>' for x,a,b in t.J['regs'] if (ps:=[i for i in range(a,b+1) if i in c]))
    return f'<h2>{t.P["home"]}</h2><p>{fill(t,t.P["home2"])}</p><div class="regs full at">{rg}</div><a class="go" href="{t.BASE}/homes/">{t.P["homeAll"]}</a>'
SHIFT={'15':(-34,-14),'16':(-34,-16),'18':(-24,-14),'20':(26,12),'24':(26,16),'28':(-34,-28),'33':(-52,4),'36':(26,22),'40':(-34,-22),'42':(-14,30),'43':(66,34),'44':(40,-2),'46':(24,20)}   # 県名が重ならないようにずらす幅
def japan(t,names):
    """県をえらぶ地図。飾りの扱いにして、読み上げとキーボードでは横の県のボタンを使う"""
    has={int(h['c'][:2]) for h in HOMES};M=J('japan')
    return f'<svg class="jp" viewBox="{" ".join(map(str,M["view"]))}" aria-hidden="true">'+''.join(f'<path data-p="{int(k)-1}" d="{v[0]}"><title>{names[int(k)-1]}</title></path>' for k,v in M['pref'].items())+''.join(f'<text x="{v[1]+SHIFT.get(k,(0,0))[0]:g}" y="{v[2]+SHIFT.get(k,(0,0))[1]:g}">{names[int(k)-1]}</text>' for k,v in M['pref'].items() if int(k) in has)+'</svg>'
def page(t):
    P,B=t.P,t.BASE;names=getattr(t,'PREF',PREF);e=lambda s,**k:fill(t,s,**k)
    sel=lambda i:f'<label for="{i}">{P[i]}<select id="{i}"><option value="">{t.J["any"]}</option></select></label>'
    ck=lambda ks:''.join(f'<label><input type="checkbox" data-f="{k}"><span>{t.J["fg"][k]} <small></small></span></label>' for k in ks.split())
    sort=''.join(f'<option value="{v}"{" id=added" if v=="added" else ""}>{x}</option>' for v,x in zip('low high new big lot near added'.split(),P['sorts']))
    T='<div class="t"><table><tr>'+''.join(f'<th>{x}</th>' for x in P['th'])+'</tr>'+''.join('<tr>'+f'<th>{r[0]}</th>'+''.join(f'<td>{c}</td>' for c in r[1:])+'</tr>' for r in pref_rows(names))+'</table></div>'
    zh=B!='';cs=sorted({h['c'] for h in HOMES});towns=('、' if zh else ', ').join(f'<span lang="ja">{CITY[c]["name"]}</span>（{names[int(c[:2])-1]}）' if zh else f'{city_en(CITY[c])} ({names[int(c[:2])-1]})' for c in cs)
    js=json.dumps({'lang':t.CODE,'pref':names,**t.J,'iq':t.IQ,'iqc':INQ},ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
    body=f'''<h1>{P['h1']}</h1><p>{e(P['lead'])}</p>
<div class="k"><p>{e(P['chk'])}</p><p>{P['chk2']}</p></div>
<div class="homes" id="find">
<h2 class="s">{P['type']}</h2><div class="kind" id="kind"></div>
<h2 class="s">{P['where']}</h2><p>{P['where2']}</p><div class="where">{japan(t,names)}<div><div class="regs" id="regs"></div><div class="regs" id="towns" aria-live="polite" hidden></div></div></div>
<h2 class="s">{P['quick']}</h2><div class="quick" id="quick"></div>
<div class="find"><details id="cond"><summary>{P['cond']}</summary><div class="cd"><label for="q">{P['q']}<input id="q" type="search" maxlength="60" autocomplete="off"></label>{''.join(map(sel,'min max rooms year floor lot walk'.split()))}
<fieldset><legend>{P['feat']}</legend>{ck('photo added park wat flush sew rep nego')}</fieldset><fieldset><legend>{P['avoid']}</legend>{ck('nohaz nolim nofarm')}<p class="n">{P['avoid2']}</p></fieldset></div></details>
<section id="res" aria-label="{P['res']}"><div id="rtop"><div class="rh"><p id="cnt" tabindex="-1" aria-live="polite">{P['loading']}</p><label for="sort">{P['sort']}<select id="sort">{sort}</select></label></div><div class="sb"><button id="saved" type="button" aria-pressed="false"></button><button id="comp" type="button" hidden></button></div><div id="tags"></div></div>
<ul class="hl" id="list"></ul><button id="more" type="button" hidden>{P['more']}</button><noscript><p>{P['nojs']}</p></noscript></section></div>
<div id="bar" hidden><span id="barn"></span><button id="bargo" type="button">{P['show']}</button></div><dialog id="dt" aria-labelledby="dtt"></dialog><dialog id="cp" aria-labelledby="cpt"></dialog></div>
<h2>{P['read']}</h2><ul>{''.join(f'<li>{x}</li>' for x in P['reads'])}</ul>
<h2>{P['towns']}</h2><p>{towns}{'。' if zh else '.'}</p><p>{P['towns2']}</p>
<h2>{P['typ']}</h2><p>{e(P['typ2'])}</p>{T}<a class="go" href="{B}/checklist/">{P['go']}</a>
<h2>{P['src']}</h2><p class="n">{P['src1']}</p><p class="n">{e(P['src2'])}</p><p class="n">{t.IQ['src3'] if LIVE else P['src3']}</p><script type="application/json" id="tx">{js}</script><script src="/assets/inquiry.js" defer></script><script src="/assets/homes.js" defer></script>'''
    return ('/homes/',e(P['title']),e(P['desc']),body)
