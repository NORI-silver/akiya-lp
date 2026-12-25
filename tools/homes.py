"""/homes/（登録物件をさがすページ）。データは tools/homes.json（tools/fetch_homes.py が作る）、画面の動きは tools/homes.js"""
import json,os,re,statistics,datetime
HERE=os.path.dirname(os.path.abspath(__file__))
D=json.load(open(HERE+'/homes.json',encoding='utf-8'));HOMES=D['homes']
CITY={m['code']:m for m in json.load(open(HERE+'/cities.json',encoding='utf-8'))}
PREF='Hokkaido Aomori Iwate Miyagi Akita Yamagata Fukushima Ibaraki Tochigi Gunma Saitama Chiba Tokyo Kanagawa Niigata Toyama Ishikawa Fukui Yamanashi Nagano Gifu Shizuoka Aichi Mie Shiga Kyoto Osaka Hyogo Nara Wakayama Tottori Shimane Okayama Hiroshima Yamaguchi Tokushima Kagawa Ehime Kochi Fukuoka Saga Nagasaki Kumamoto Oita Miyazaki Kagoshima Okinawa'.split()
day=lambda s:(lambda d:f'{d:%B} {d.day}, {d.year}')(datetime.date.fromisoformat(s))
ASOF,PUB,SRC=day(D['as_of']),day(D['published']),D['source']
N={k:sum(h['k']==k for h in HOMES) for k in('buy','rent','land')};NC=len({h['c'] for h in HOMES})
EN={'南アルプス市':'Minami-Alps','ニセコ町':'Niseko-cho'}   # かな読みのローマ字が英語の表記とちがう市
def city_en(m):
    if m['name'] in EN:return EN[m['name']]
    s=re.sub(r'-\d+$','',m['slug']);s=re.sub(r'-shi$','',s)
    return s[0].upper()+s[1:]
def data():
    """ページが読む小さいJSON。cities=[県の番号,ローマ字,日本語,公式サイト]、homes の並びは homes.js の F と同じ"""
    cs=sorted({h['c'] for h in HOMES});ix={c:i for i,c in enumerate(cs)};mats=sorted({h['m'] for h in HOMES if 'm' in h});dr=sorted({h['d'] for h in HOMES if 'd' in h})
    row=lambda h:[h['id'],'brl'.index(h['k'][0]),ix[h['c']],h.get('p'),h.get('y'),h.get('f'),h.get('g'),h.get('l'),h.get('s'),mats.index(h['m']) if 'm' in h else None,h.get('pk'),dr.index(h['d']) if 'd' in h else None,h.get('n')]
    return json.dumps({'pref':PREF,'mats':mats,'drains':dr,'cities':[[int(c[:2])-1,city_en(CITY[c]),CITY[c]['name'],CITY[c]['url']] for c in cs],'homes':[row(h) for h in HOMES]},ensure_ascii=False,separators=(',',':'))
def yen(n):return f'¥{n:,.0f}'
def pref_rows():
    o=[]
    for i,p in enumerate(PREF,1):
        b=[h for h in HOMES if h['k']=='buy' and int(h['c'][:2])==i];ps=[h['p'] for h in b if 'p' in h]
        if b:o.append((len(b),[f'<a href="/homes/?pref={i-1}">{p}</a>',f'{len(b):,}',yen(statistics.median(ps)) if ps else 'No price data',f'{sum(x<=3000000 for x in ps):,}']))
    return [r for _,r in sorted(o,key=lambda x:-x[0])]
CSS='''main>.homes{max-width:none}.fl{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(140px,100%),1fr));gap:14px 20px;margin:26px 0 6px}.fl label{font-size:15px;color:var(--sub)}.fl select{display:block;width:100%;font:inherit;font-size:17px;color:var(--ink);min-height:50px;padding:0 10px;border:2px solid var(--ink);background:#fff;border-radius:0;margin-top:4px}.ck{display:flex;flex-wrap:wrap;gap:0 26px;margin:0 0 10px}.ck label{display:inline-flex;align-items:center;gap:10px;min-height:46px;font-size:17px;cursor:pointer}.ck input{width:22px;height:22px;margin:0;accent-color:var(--ac)}
#cnt{font-weight:700;margin:14px 0}.hl{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(min(300px,100%),1fr));gap:0 32px}.hl>li{margin:0;padding:18px 0 22px;border-top:2px solid var(--ink);display:flex;flex-direction:column}.hl .pr{font-size:27px;font-weight:700;line-height:1.25;letter-spacing:-.02em}.hl .pr small{font-size:16px;font-weight:400;letter-spacing:0}.hl .pl{margin:2px 0 10px}.hl dl{display:grid;grid-template-columns:auto 1fr;gap:3px 16px;margin:0 0 14px;font-size:16px;line-height:1.5}.hl dt{color:var(--sub)}.hl dd{margin:0}.hl .ac{margin-top:auto;display:flex;flex-wrap:wrap;gap:4px 20px;align-items:center;font-size:16px}.hl .ac a{display:inline-flex;align-items:center;min-height:44px}.hl .sv{min-height:44px;padding:0 18px;font-size:16px}.hl .sv[aria-pressed=true]{background:var(--ac);border-color:var(--ac);color:#fff}'''
def page():
    o=lambda xs,sel='':''.join(f'<option value="{v}"{" selected" if v==sel else ""}>{t}</option>' for v,t in xs)
    fl=lambda i,t,xs,sel='':f'<label for="{i}">{t}<select id="{i}">{o(xs,sel)}</select></label>'
    ck=lambda i,t:f'<label><input type="checkbox" id="{i}">{t}</label>'
    prefs=[('','All of Japan')]+[(str(i),p) for i,p in enumerate(PREF) if any(int(h['c'][:2])==i+1 for h in HOMES)]
    T='<div class="t"><table><tr><th>Prefecture</th><th>Houses for sale</th><th>Middle price</th><th>¥3 million or less</th></tr>'+''.join('<tr>'+f'<th>{r[0]}</th>'+''.join(f'<td>{c}</td>' for c in r[1:])+'</tr>' for r in pref_rows())+'</table></div>'
    return f'''<h1>Akiya listings across Japan</h1><p>{N['buy']:,} houses for sale, {N['rent']:,} for rent and {N['land']:,} plots of land from {NC} cities, towns and villages. Narrow them down by place, price and condition, and save the ones you like.</p>
<div class="k"><p>This is a record, not a live list</p><p>The government data shows homes registered as of {ASOF}. We removed the ones the data marks as contracted or under negotiation, but others may have been sold since. The data has no street address or photos. Ask the town whether a home is still available.</p></div>
<div class="homes"><div class="fl">{fl('type','Type',[('0','House for sale'),('1','House for rent'),('2','Land for sale')])}{fl('pref','Prefecture',prefs)}{fl('max','Highest price',[('','Any price')])}{fl('rooms','Rooms',[('','Any')]+[(str(n),f'{n} or more') for n in(2,3,4,5,6,8)])}{fl('sort','Sort by',[('low','Lowest price'),('high','Highest price'),('new','Newest built'),('big','Largest floor area'),('lot','Largest plot')])}</div>
<div class="ck">{ck('y82','Built in 1982 or later')}{ck('park','Parking on site')}{ck('nofarm','No farmland included')}{ck('saved','Saved only')}</div>
<p id="cnt" aria-live="polite">Loading listings</p><ul class="hl" id="list"></ul><button id="more" type="button" hidden>Show more</button><noscript><p>The listing search needs JavaScript. The table below works without it.</p></noscript></div>
<h2>How to read a listing</h2><ul><li><b>4DK, 5LDK</b>: the number is the count of rooms. L is a living room, D dining, K kitchen, S a storage room</li><li><b>Built in 1982 or later</b>: earthquake rules became stricter in June 1981. Many records give only the year, so this filter starts at 1982</li><li><b>¥0 or ¥1</b>: the price in the record. You still pay taxes, registration and repairs</li><li><b>Farmland included</b>: ask the town what permission you need before you buy</li><li><b>Not recorded</b>: the town left it blank. It does not mean the house lacks it</li></ul>
<h2>Houses for sale by prefecture</h2><p>Middle price means half cost less and half cost more. Homes with no recorded price are left out of it.</p>{T}
<h2>Homes on the market today</h2><p>For current listings with photos, use the two national akiya bank sites. Both are in Japanese.</p><ul><li><a href="https://www.homes.co.jp/akiyabank/">LIFULL HOME'S akiya bank</a></li><li><a href="https://www.akiya-athome.jp/">at home akiya bank</a></li></ul><a class="go" href="/checklist/">Open the buying checklist</a>
<h2>Source</h2><p class="n">Made by Akiya Guide Japan by processing <a href="{SRC}">"Akiya and vacant land bank registered and contracted property data"</a> (Ministry of Land, Infrastructure, Transport and Tourism, in Japanese), published {PUB} under the Public Data License 1.0. The original records come from LIFULL Co., Ltd. We translated the fields, left out business property and rental land, removed homes that match a contract record, and hid values that look like blanks. The ministry did not make or check this page.</p><p class="n">We are not a real estate agent. We do not take inquiries, introduce sellers or receive a fee for any home here.</p><script src="/assets/homes.js" defer></script>'''
