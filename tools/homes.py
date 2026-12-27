"""/homes/（募集中の空き家をさがすページ）。英語・簡体字・繁体字で同じものを作る。
- 一覧：tools/listings.json（tools/towns.py が市区町村の公式ページから取り出したもの）
- 県ごとの価格の目安：tools/homes.json（国の公開データ。tools/fetch_homes.py）
- 文章：tools/text_en.py・text_hans.py・text_hant.py。画面の動き：tools/homes.js
- 県をえらぶ地図：tools/japan.json（Natural Earth、著作権なし）。初めて見つけた日：tools/seen.json
- 価格がならぶ地図：tools/map.json（tools/mkmap.js で作る。国土数値情報 行政区域 2025年版を加工）と tools/places.py（物件のおおよその場所）。動かす部品は tools/vendor/leaflet.js（Leaflet 1.9.4、BSD-2-Clause）"""
import hashlib,json,os,re,statistics,datetime,places
HERE=os.path.dirname(os.path.abspath(__file__));J=lambda n:json.load(open(f'{HERE}/{n}.json',encoding='utf-8'))
L,REC,OFFICE=J('listings'),J('homes'),J('offices');HOMES=L['homes'];CITY={m['code']:m for m in J('cities')}
PREF='Hokkaido Aomori Iwate Miyagi Akita Yamagata Fukushima Ibaraki Tochigi Gunma Saitama Chiba Tokyo Kanagawa Niigata Toyama Ishikawa Fukui Yamanashi Nagano Gifu Shizuoka Aichi Mie Shiga Kyoto Osaka Hyogo Nara Wakayama Tottori Shimane Okayama Hiroshima Yamaguchi Tokushima Kagawa Ehime Kochi Fukuoka Saga Nagasaki Kumamoto Oita Miyazaki Kagoshima Okinawa'.split()
EN_DATE=lambda d:f'{d:%B} {d.day}, {d.year}'
day=lambda s,f=EN_DATE:f(datetime.date.fromisoformat(s))
CHECKED=day(L['checked'])
N={k:sum(h['k']==k for h in HOMES) for k in('buy','rent','land')};NC=len({h['c'] for h in HOMES})
EN={'南アルプス市':'Minami-Alps','ニセコ町':'Niseko-cho','山武市':'Sammu'}   # かな読みのローマ字が英語の表記とちがう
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
    """ページが読む小さいJSON。cities=[県の番号,ローマ字,日本語,担当の窓口,電話,コード,メール,フォームURL]（メール・フォームは公式ページで確かめた市町だけ。無い市町は空）、homes の並びは homes.js の先頭の定数と同じ"""
    cs=sorted({h['c'] for h in HOMES});ix={c:i for i,c in enumerate(cs)};us=sorted({h['u'] for h in HOMES});ux={u:i for i,u in enumerate(us)}
    return json.dumps({'checked':L['checked'],'pref':JA,'urls':us,'cities':[[int(c[:2])-1,city_en(CITY[c]),CITY[c]['name'],OFFICE[c][0],OFFICE[c][1],c]+(OFFICE[c][2:4]+['',''])[:2] for c in cs],
      'homes':[[h['no'],'brl'.index(h['k'][0]),ix[h['c']],h.get('p'),h.get('y'),h.get('f'),h.get('g'),h.get('l'),h.get('r'),h.get('pk'),ux[h['u']],{k:h[k] for k in EXTRA if k in h}|first(h),pics(h),places.place(h)] for h in HOMES]},ensure_ascii=False,separators=(',',':'))
def mapdata():
    """地図の形と、地図に書く市町村の名前"""
    m=J('map');byc={c[:5]:x for c,x in CITY.items()}
    return json.dumps(m|{'n':{i:[city_en(byc[i]),byc[i]['name']] for i,_ in m['m'] if i in byc}},ensure_ascii=False,separators=(',',':'))
JA='北海道 青森県 岩手県 宮城県 秋田県 山形県 福島県 茨城県 栃木県 群馬県 埼玉県 千葉県 東京都 神奈川県 新潟県 富山県 石川県 福井県 山梨県 長野県 岐阜県 静岡県 愛知県 三重県 滋賀県 京都府 大阪府 兵庫県 奈良県 和歌山県 鳥取県 島根県 岡山県 広島県 山口県 徳島県 香川県 愛媛県 高知県 福岡県 佐賀県 長崎県 熊本県 大分県 宮崎県 鹿児島県 沖縄県'.split()   # 日本語で探す人のため
def yen(n):return f'¥{n:,.0f}'
def pref_rows(names):
    o=[]
    for i,p in enumerate(names,1):
        ps=[h['p'] for h in REC['homes'] if h['k']=='buy' and int(h['c'][:2])==i and 'p' in h]
        if len(ps)>=10:o.append((len(ps),[p,f'{len(ps):,}',yen(statistics.median(ps)),f'{sum(x<=3000000 for x in ps)/len(ps):.0%}']))
    return [r for _,r in sorted(o,key=lambda x:-x[0])]
CSS='''.ch{display:inline-flex;align-items:center;gap:8px;min-height:44px;padding:4px 14px;border:1px solid var(--sub);background:#fff;color:var(--ink);font-size:16px;font-weight:500;line-height:1.3;text-align:left;text-decoration:none}.ch small{color:var(--sub);font-size:14px;font-weight:400}.ch:hover{background:#fff;border-color:var(--ac);color:var(--ac)}.ch[aria-pressed=true],.ch[aria-pressed=true]:hover{background:var(--ac);border-color:var(--ac);color:#fff}.ch[aria-pressed=true] small{color:#fff}.ch:disabled,.ch:disabled:hover{color:var(--sub);border-color:var(--ln);cursor:default}
.regs{display:grid;gap:14px}.rg{display:flex;flex-wrap:wrap;gap:8px}.rg b{flex:0 0 100%;font-size:15px}.at{max-width:none;grid-template-columns:repeat(auto-fit,minmax(min(300px,100%),1fr));gap:18px 40px;align-items:start;margin:20px 0 26px}'''   # トップと会社一覧でも使う部品
PAGE_CSS=open(HERE+'/homes.css',encoding='utf-8').read()+open(HERE+'/vendor/leaflet.css',encoding='utf-8').read()   # /homes/ だけ
ICON=J('icons')
def ic(k):return f'<svg class="i" viewBox="0 0 24 24" aria-hidden="true"><path d="{ICON[k]}"/></svg>'
def fill(t,s,**k):return s.format(**{'n':f'{len(HOMES):,}','buy':f"{N['buy']:,}",'rent':f"{N['rent']:,}",'land':f"{N['land']:,}",'nc':NC,'d':day(L['checked'],t.DATE),'a':day(REC['as_of'],t.DATE),'p':day(REC['published'],t.DATE),'u':REC['source'],**k})
def area(t):
    """トップに置く、県から探す入口。件数は売り家だけ（開いた先の最初の画面と同じ）"""
    names=getattr(t,'PREF',PREF);c={}
    for h in HOMES:
        if h['k']=='buy':i=int(h['c'][:2])-1;c[i]=c.get(i,0)+1
    rg=''.join(f'<div class="rg"><b>{x}</b>'+''.join(f'<a class="ch" href="{t.BASE}/homes/?pref={i}">{names[i]}<small>{c[i]}</small></a>' for i in ps)+'</div>' for x,a,b in t.J['regs'] if (ps:=[i for i in range(a,b+1) if i in c]))
    return f'<h2>{t.P["home"]}</h2><p>{fill(t,t.P["home2"])}</p><div class="regs full at">{rg}</div><a class="go" href="{t.BASE}/homes/">{t.P["homeAll"]}</a>'
SHIFT={'8':(52,-2),'9':(32,-20),'10':(-4,-3),'11':(2,-6),'12':(50,8),'13':(2,3),'14':(20,28),'20':(-20,34),'15':(-34,-14),'16':(-34,-16),'18':(-24,-14),'24':(26,16),'28':(-34,-28),'33':(-52,4),'36':(26,22),'40':(-34,-22),'42':(-14,30),'43':(66,34),'44':(40,-2),'46':(24,20)}   # 県名が重ならないようにずらす幅
def japan(t,names):
    """県をえらぶ地図。飾りの扱いにして、読み上げとキーボードでは横の県のボタンを使う"""
    has={int(h['c'][:2]) for h in HOMES};M=J('japan')
    return f'<svg class="jp" viewBox="{" ".join(map(str,M["view"]))}" aria-hidden="true">'+''.join(f'<path data-p="{int(k)-1}" d="{v[0]}"><title>{names[int(k)-1]}</title></path>' for k,v in M['pref'].items())+''.join(f'<text x="{v[1]+SHIFT.get(k,(0,0))[0]:g}" y="{v[2]+SHIFT.get(k,(0,0))[1]:g}">{names[int(k)-1]}</text>' for k,v in M['pref'].items() if int(k) in has)+'</svg>'
def page(t):
    P,B=t.P,t.BASE;names=getattr(t,'PREF',PREF);e=lambda s,**k:fill(t,s,**k);X=t.J
    sort=''.join(f'<option value="{v}"{" id=added" if v=="added" else ""}>{x}</option>' for v,x in zip('pics low high new big lot near added'.split(),P['sorts']))
    T='<div class="t"><table><tr>'+''.join(f'<th>{x}</th>' for x in P['th'])+'</tr>'+''.join('<tr>'+f'<th>{r[0]}</th>'+''.join(f'<td>{c}</td>' for c in r[1:])+'</tr>' for r in pref_rows(names))+'</table></div>'
    zh=B!='';cs=sorted({h['c'] for h in HOMES});towns=('、' if zh else ', ').join(f'<span lang="ja">{CITY[c]["name"]}</span>（{names[int(c[:2])-1]}）' if zh else f'{city_en(CITY[c])} ({names[int(c[:2])-1]})' for c in cs)
    js=json.dumps({'lang':t.CODE,'pref':names,'ic':ICON,**X},ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
    seg=lambda k,x:f'<button type="button" class="sg" data-seg="{k}"><b>{x}</b><span data-v="{k}"></span></button>'
    # 検索窓の3つの見出しと中身。スマホでは縦に開き、PCでは見出しが横に並ぶ（homes.css の order）
    box=lambda k,x,body:f'<button type="button" class="sh" data-seg="{k}" aria-expanded="false" aria-controls="s-{k}"><b>{x}</b><span data-v="{k}"></span></button><div class="sbd" id="s-{k}" hidden>{body}</div>'
    where=f'<label class="qf" for="q">{P["q"]}<input id="q" type="search" maxlength="60" autocomplete="off"></label><p class="n">{P["where2"]}</p><div class="where">{japan(t,names)}<div><div class="regs" id="regs"></div><div class="regs" id="towns" aria-live="polite" hidden></div></div></div>'
    foot=f'<div class="df"><button type="button" class="tx" data-clear>{X["clear"]}</button><button type="button" class="pri" data-done></button></div>'
    head=lambda i,x:f'<div class="dh"><button type="button" class="rd" data-x aria-label="{X["close"]}">{ic("close")}</button><h2 id="{i}">{x}</h2></div>'
    num=lambda k:f'<section><h3 id="h-{k}">{P[k]}</h3><div class="cs" data-num="{k}" role="group" aria-labelledby="h-{k}"></div></section>'
    flags=lambda ks:f'<div class="cs" data-flags="{ks}"></div>'
    bar=f'''<div class="bar" id="bar"><div class="sb"><div class="segs">{seg('where',X['whereL'])}{seg('type',X['type'])}{seg('price',X['price'])}</div><button type="button" class="go2" data-seg="where" aria-label="{X['search']}">{ic('search')}</button></div></div>
<div class="hr"><button type="button" class="hb" id="saved" aria-pressed="false">{ic('heart')}<span></span></button><details class="mn"><summary class="hb">{ic('menu')}<span>{X['menu']}</span></summary><div>@NAV@</div></details></div>'''
    body=f'''<div class="homes" id="find">
<div class="cats"><div class="cl" id="cats"></div><button type="button" class="fb" id="fopen">{ic('sliders')}<span>{X['filters']}</span><i hidden></i></button></div>
<div class="split"><section class="res" id="res" aria-label="{P['res']}"><h1>{P['h1']}</h1><p class="n chk">{e(P['chk'])}{'。' if zh else '. '}<a href="#read">{P['read']}</a></p>
<div class="rh"><p id="cnt" tabindex="-1" aria-live="polite">{P['loading']}</p><label for="sort"><span>{P['sort']}</span><select id="sort">{sort}</select></label></div><div id="tags"></div><button id="comp" type="button" class="sec" hidden></button>
<ul class="hl" id="list"></ul><div class="mr"><p id="shown"></p><button id="more" type="button" class="sec" hidden>{P['more']}</button></div><noscript><p>{P['nojs']}</p></noscript></section>
<div class="mapw" id="mapw"><div id="map" role="region" aria-label="{X['map']}"></div><button type="button" id="here" hidden>{X['searchHere']}</button><div id="mc" hidden></div></div></div>
<button type="button" id="tomap">{ic('map')}<span>{X['map']}</span></button>
<dialog id="sp" aria-label="{X['search']}"><div class="dw"><div class="dh"><button type="button" class="rd" data-x aria-label="{X['close']}">{ic('close')}</button></div><div class="sgs">{box('where',X['whereL'],where)}{box('type',X['type'],'<div class="kind" id="kind"></div>')}{box('price',X['price'],'<div data-price></div>')}</div>{foot}</div></dialog>
<dialog id="fd" aria-labelledby="fdt"><div class="dw">{head('fdt',X['filters'])}<div class="db"><section><h3>{X['price']}</h3><div data-price></div></section>{''.join(map(num,'rooms year floor lot walk'.split()))}<section><h3>{P['feat']}</h3>{flags('photo added park wat flush sew rep nego')}</section><section><h3>{P['avoid']}</h3>{flags('nohaz nolim nofarm')}<p class="n">{P['avoid2']}</p></section></div>{foot}</div></dialog>
<dialog id="dt" aria-labelledby="dtt"></dialog><dialog id="pv" aria-label="{X['allPhotos']}"></dialog><dialog id="cp" aria-labelledby="cpt"></dialog><div id="toast" role="status"></div></div>
<div class="info" id="read"><p>{e(P['lead'])} {P['chk2']}</p><h2>{P['read']}</h2><ul>{''.join(f'<li>{x}</li>' for x in P['reads'])}</ul>
<h2>{P['comp']}</h2><p>{P['comp2']}</p><a class="go" href="{B}/companies/">{P['compGo']}</a>
<h2>{P['towns']}</h2><p>{towns}{'。' if zh else '.'}</p><p>{P['towns2']}</p>
<h2>{P['typ']}</h2><p>{e(P['typ2'])}</p>{T}<a class="go" href="{B}/checklist/">{P['go']}</a>
<h2>{P['src']}</h2><p class="n">{P['src1']}</p><p class="n">{e(P['src2'])}</p><p class="n">{P['src4']}</p><p class="n">{P['src3']}</p></div><script type="application/json" id="tx">{js}</script><script src="/assets/homes.js" defer></script>'''
    return ('/homes/',e(P['title']),e(P['desc']),body,{'cls':'hm','css':PAGE_CSS,'bar':bar})
