"""/homes/（募集中の空き家をさがすページ）。
- 一覧：tools/listings.json（tools/towns.py が市区町村の公式ページから取り出したもの）
- 県ごとの価格の目安：tools/homes.json（国の公開データ。tools/fetch_homes.py）
画面の動きは tools/homes.js"""
import json,os,re,statistics,datetime
HERE=os.path.dirname(os.path.abspath(__file__));J=lambda n:json.load(open(f'{HERE}/{n}.json',encoding='utf-8'))
L,REC=J('listings'),J('homes');HOMES=L['homes'];CITY={m['code']:m for m in J('cities')}
PREF='Hokkaido Aomori Iwate Miyagi Akita Yamagata Fukushima Ibaraki Tochigi Gunma Saitama Chiba Tokyo Kanagawa Niigata Toyama Ishikawa Fukui Yamanashi Nagano Gifu Shizuoka Aichi Mie Shiga Kyoto Osaka Hyogo Nara Wakayama Tottori Shimane Okayama Hiroshima Yamaguchi Tokushima Kagawa Ehime Kochi Fukuoka Saga Nagasaki Kumamoto Oita Miyazaki Kagoshima Okinawa'.split()
day=lambda s:(lambda d:f'{d:%B} {d.day}, {d.year}')(datetime.date.fromisoformat(s))
CHECKED,ASOF,PUB,SRC=day(L['checked']),day(REC['as_of']),day(REC['published']),REC['source']
N={k:sum(h['k']==k for h in HOMES) for k in('buy','rent','land')};NC=len({h['c'] for h in HOMES})
EN={'南アルプス市':'Minami-Alps','ニセコ町':'Niseko-cho'}   # かな読みのローマ字が英語の表記とちがう
def city_en(m):
    if m['name'] in EN:return EN[m['name']]
    s=re.sub(r'-\d+$','',m['slug']);s=re.sub(r'-shi$','',s)
    return s[0].upper()+s[1:]
def data():
    """ページが読む小さいJSON。cities=[県の番号,ローマ字,日本語]、homes の並びは homes.js の先頭の定数と同じ"""
    cs=sorted({h['c'] for h in HOMES});ix={c:i for i,c in enumerate(cs)};us=sorted({h['u'] for h in HOMES});ux={u:i for i,u in enumerate(us)}
    return json.dumps({'checked':L['checked'],'pref':PREF,'urls':us,'cities':[[int(c[:2])-1,city_en(CITY[c]),CITY[c]['name']] for c in cs],
      'homes':[[h['no'],'brl'.index(h['k'][0]),ix[h['c']],h.get('p'),h.get('y'),h.get('f'),h.get('g'),h.get('l'),h.get('r'),h.get('pk'),ux[h['u']]] for h in HOMES]},ensure_ascii=False,separators=(',',':'))
def yen(n):return f'¥{n:,.0f}'
def pref_rows():
    o=[]
    for i,p in enumerate(PREF,1):
        ps=[h['p'] for h in REC['homes'] if h['k']=='buy' and int(h['c'][:2])==i and 'p' in h]
        if len(ps)>=10:o.append((len(ps),[p,f'{len(ps):,}',yen(statistics.median(ps)),f'{sum(x<=3000000 for x in ps)/len(ps):.0%}']))
    return [r for _,r in sorted(o,key=lambda x:-x[0])]
CSS='''main>.homes{max-width:none}.fl{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(140px,100%),1fr));gap:14px 20px;margin:26px 0 6px}.fl label{font-size:15px;color:var(--sub)}.fl select{display:block;width:100%;font:inherit;font-size:17px;color:var(--ink);min-height:50px;padding:0 10px;border:2px solid var(--ink);background:#fff;border-radius:0;margin-top:4px}.ck{display:flex;flex-wrap:wrap;gap:0 26px;margin:0 0 10px}.ck label{display:inline-flex;align-items:center;gap:10px;min-height:46px;font-size:17px;cursor:pointer}.ck input{width:22px;height:22px;margin:0;accent-color:var(--ac)}
#cnt{font-weight:700;margin:14px 0}.hl{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(min(300px,100%),1fr));gap:0 32px}.hl>li{margin:0;padding:18px 0 22px;border-top:2px solid var(--ink);display:flex;flex-direction:column}.hl .pr{font-size:27px;font-weight:700;line-height:1.25;letter-spacing:-.02em}.hl .pr small{font-size:16px;font-weight:400;letter-spacing:0}.hl .pl{margin:2px 0 10px}.hl dl{display:grid;grid-template-columns:auto 1fr;gap:3px 16px;margin:0 0 14px;font-size:16px;line-height:1.5}.hl dt{color:var(--sub)}.hl dd{margin:0}.hl .ac{margin-top:auto;display:flex;flex-wrap:wrap;gap:4px 20px;align-items:center;font-size:16px}.hl .ac a{display:inline-flex;align-items:center;min-height:44px}.hl .sv{min-height:44px;padding:0 18px;font-size:16px}.hl .sv[aria-pressed=true]{background:var(--ac);border-color:var(--ac);color:#fff}'''
def page():
    o=lambda xs:''.join(f'<option value="{v}">{t}</option>' for v,t in xs)
    fl=lambda i,t,xs:f'<label for="{i}">{t}<select id="{i}">{o(xs)}</select></label>'
    ck=lambda i,t:f'<label><input type="checkbox" id="{i}">{t}</label>'
    ps={int(h['c'][:2])-1 for h in HOMES};prefs=[('','All')]+[(str(i),p) for i,p in enumerate(PREF) if i in ps]
    T='<div class="t"><table><tr><th>Prefecture</th><th>Houses</th><th>Middle price</th><th>¥3 million or less</th></tr>'+''.join('<tr>'+f'<th>{r[0]}</th>'+''.join(f'<td>{c}</td>' for c in r[1:])+'</tr>' for r in pref_rows())+'</table></div>'
    towns=', '.join(f'{city_en(CITY[c])} ({PREF[int(c[:2])-1]})' for c in sorted({h['c'] for h in HOMES}))
    return f'''<h1>Akiya for sale and rent in Japan</h1><p>{N['buy']:,} houses for sale, {N['rent']:,} for rent and {N['land']:,} plots of land, collected from the official websites of {NC} cities and towns. Narrow them down by place, price and condition, and save the ones you like.</p>
<div class="k"><p>Checked on {CHECKED}</p><p>We left out homes the town marks as sold or under negotiation. A home can still sell after our check, so follow the link to the town's page before you plan a visit.</p></div>
<div class="homes"><div class="fl">{fl('type','Type',[('0','House for sale'),('1','House for rent'),('2','Land')])}{fl('pref','Prefecture',prefs)}{fl('max','Highest price',[('','Any price')])}{fl('rooms','Rooms',[('','Any')]+[(str(n),f'{n} or more') for n in(2,3,4,5,6,8)])}{fl('sort','Sort by',[('low','Lowest price'),('high','Highest price'),('new','Newest built'),('big','Largest floor area'),('lot','Largest plot')])}</div>
<div class="ck">{ck('y82','Built in 1982 or later')}{ck('park','Parking on site')}{ck('saved','Saved only')}</div>
<p id="cnt" aria-live="polite">Loading listings</p><ul class="hl" id="list"></ul><button id="more" type="button" hidden>Show more</button><noscript><p>The listing search needs JavaScript.</p></noscript></div>
<h2>How to read a listing</h2><ul><li><b>4DK, 5LDK</b>: the number is the count of rooms. L is a living room, D dining, K kitchen, S a storage room</li><li><b>Built in 1982 or later</b>: earthquake rules became stricter in June 1981. Many towns give only the year, so this filter starts at 1982</li><li><b>Ask the town</b>: the page gives no price, or says it is negotiable</li><li><b>Not on the page</b>: we did not find it in the text of the town's page. Many towns put it in a PDF</li><li><b>Filters</b>: a home is hidden when the page does not give the detail you filter by</li></ul>
<h2>Which towns are included</h2><p>{towns}.</p><p>We read the sites of the 80 cities and towns with the most homes in the government's akiya data and kept those whose own site lists homes in a form we could read. For other towns, use the two national akiya bank sites. Both are in Japanese.</p><ul><li><a href="https://www.homes.co.jp/akiyabank/">LIFULL HOME'S akiya bank</a></li><li><a href="https://www.akiya-athome.jp/">at home akiya bank</a></li></ul>
<h2>Typical akiya prices by prefecture</h2><p>These are past records from government data, as of {ASOF}, not homes on sale now. Middle price means half cost less and half cost more. Prefectures with fewer than 10 priced houses are left out.</p>{T}<a class="go" href="/checklist/">Open the buying checklist</a>
<h2>Sources</h2><p class="n">Listings: facts taken by a program from each town's official page, linked on every listing. We do not copy photos or descriptions. If something is wrong, tell us on the <a href="https://github.com/NORI-silver/akiya-lp/issues">GitHub issues page</a>.</p><p class="n">Prices by prefecture: made by Akiya Guide Japan by processing <a href="{SRC}">"Akiya and vacant land bank registered and contracted property data"</a> (Ministry of Land, Infrastructure, Transport and Tourism, in Japanese), published {PUB} under the Public Data License 1.0. The ministry did not make or check this page.</p><p class="n">We are not a real estate agent. We do not take inquiries, introduce sellers or receive a fee for any home here.</p><script src="/assets/homes.js" defer></script>'''
