"""/homes/（募集中の空き家をさがすページ）。英語・簡体字・繁体字で同じものを作る。
- 一覧：tools/listings.json（tools/towns.py が市区町村の公式ページから取り出したもの）
- 県ごとの価格の目安：tools/homes.json（国の公開データ。tools/fetch_homes.py）
- 文章：tools/text_en.py・text_hans.py・text_hant.py。画面の動き：tools/homes.js"""
import hashlib,json,os,re,statistics,datetime
HERE=os.path.dirname(os.path.abspath(__file__));J=lambda n:json.load(open(f'{HERE}/{n}.json',encoding='utf-8'))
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
PH=J('photo_refs');SHOWN=os.path.join(os.path.dirname(HERE),'photos')
def pics(h):
    """目で見て確かめ、photos/ に置いた写真だけ"""
    return [n[:-5] for n in(hashlib.sha1(u.encode()).hexdigest()[:12]+'.webp' for u in PH.get('-'.join((h['c'],h['no'],h['k'][0])),[])) if os.path.exists(f'{SHOWN}/{n}')]
def data():
    """ページが読む小さいJSON。cities=[県の番号,ローマ字,日本語,担当の窓口,電話]、homes の並びは homes.js の先頭の定数と同じ"""
    cs=sorted({h['c'] for h in HOMES});ix={c:i for i,c in enumerate(cs)};us=sorted({h['u'] for h in HOMES});ux={u:i for i,u in enumerate(us)}
    return json.dumps({'checked':L['checked'],'urls':us,'cities':[[int(c[:2])-1,city_en(CITY[c]),CITY[c]['name'],*OFFICE[c],c] for c in cs],
      'homes':[[h['no'],'brl'.index(h['k'][0]),ix[h['c']],h.get('p'),h.get('y'),h.get('f'),h.get('g'),h.get('l'),h.get('r'),h.get('pk'),ux[h['u']],{k:h[k] for k in EXTRA if k in h},pics(h)] for h in HOMES]},ensure_ascii=False,separators=(',',':'))
def yen(n):return f'¥{n:,.0f}'
def pref_rows(names):
    o=[]
    for i,p in enumerate(names,1):
        ps=[h['p'] for h in REC['homes'] if h['k']=='buy' and int(h['c'][:2])==i and 'p' in h]
        if len(ps)>=10:o.append((len(ps),[p,f'{len(ps):,}',yen(statistics.median(ps)),f'{sum(x<=3000000 for x in ps)/len(ps):.0%}']))
    return [r for _,r in sorted(o,key=lambda x:-x[0])]
CSS='''main>.homes{max-width:none}.fl{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(140px,100%),1fr));gap:14px 20px;margin:26px 0 6px}.fl label{font-size:15px;color:var(--sub)}.fl select{display:block;width:100%;font:inherit;font-size:17px;color:var(--ink);min-height:50px;padding:0 10px;border:2px solid var(--ink);background:#fff;border-radius:0;margin-top:4px}.ck{display:flex;flex-wrap:wrap;gap:0 26px;margin:0 0 10px}.ck label{display:inline-flex;align-items:center;gap:10px;min-height:46px;font-size:17px;cursor:pointer}.ck input{width:22px;height:22px;margin:0;accent-color:var(--ac)}
.ph{display:block;width:100%;aspect-ratio:4/3;object-fit:cover;background:#eef1ef;margin:0 0 14px}div.ph{display:grid;place-items:center;color:var(--sub);font-size:16px}.gal{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:16px 0 0}.gal img{display:block;width:100%;height:100%;object-fit:cover;aspect-ratio:4/3;background:#eef1ef}.gal img:first-child,.gal img:last-child:nth-child(even){grid-column:1/-1}.gal img:first-child{height:auto;aspect-ratio:auto;max-height:76vh;object-fit:contain}
#cnt{font-weight:700;margin:14px 0}.hl{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(min(300px,100%),1fr));gap:0 32px}.hl>li{margin:0;padding:18px 0 22px;border-top:2px solid var(--ink);display:flex;flex-direction:column}.pr{font-size:27px;font-weight:700;line-height:1.25;letter-spacing:-.02em}.pr small{font-size:16px;font-weight:400;letter-spacing:0}.pl{margin:2px 0 10px}.hl dl,#dt dl{display:grid;grid-template-columns:auto 1fr;gap:3px 16px;margin:0 0 14px;font-size:16px;line-height:1.5}.hl dt,#dt dt{color:var(--sub)}.hl dd,#dt dd{margin:0}.hl .ac{margin-top:auto;display:flex;flex-wrap:wrap;gap:8px 12px}.hl button,#dt .ac button{min-height:46px;padding:0 18px;font-size:16px}.op{background:var(--ink);color:#fff}.op:hover{background:var(--ac);border-color:var(--ac)}.sv[aria-pressed=true]{background:var(--ac);border-color:var(--ac);color:#fff}
#dt{width:min(720px,100%);max-width:100%;max-height:100dvh;margin:auto;padding:0;border:0;color:var(--ink);background:#fff}#dt::backdrop{background:rgb(20 32 27/.6)}#dt .in{padding:0 24px 30px}#dt .ac{position:sticky;top:0;background:#fff;display:flex;justify-content:space-between;gap:12px;padding:14px 0;z-index:1}#dt h2{font-size:30px;margin:8px 0 0}#dt h3{margin:28px 0 10px;border-top:2px solid var(--ink);padding-top:16px}#dt dl{font-size:17px;gap:0 20px}#dt dt,#dt dd{padding:8px 0;border-bottom:1px solid var(--ln)}#dt ul{margin:0}#dt textarea{display:block;width:100%;height:250px;font:16px/1.7 "Hiragino Sans","Noto Sans JP",sans-serif;padding:14px;border:1px solid var(--sub);border-radius:0;color:var(--ink);background:#fff;margin:0 0 12px;resize:vertical}#dt .n{margin:20px 0 0}@media(max-width:600px){#dt{width:100%;height:100dvh;margin:0}#dt .in{padding-inline:20px}}'''
def page(t):
    P,B=t.P,t.BASE;names=getattr(t,'PREF',PREF);e=lambda s,**k:s.format(**{'n':f'{len(HOMES):,}','buy':f"{N['buy']:,}",'rent':f"{N['rent']:,}",'land':f"{N['land']:,}",'nc':NC,'d':day(L['checked'],t.DATE),'a':day(REC['as_of'],t.DATE),'p':day(REC['published'],t.DATE),'u':REC['source'],**k})
    o=lambda xs:''.join(f'<option value="{v}">{x}</option>' for v,x in xs)
    fl=lambda i,x,xs:f'<label for="{i}">{x}<select id="{i}">{o(xs)}</select></label>'
    ck=lambda i:f'<label><input type="checkbox" id="{i}">{P[i]}</label>'
    ps={int(h['c'][:2])-1 for h in HOMES};prefs=[('',P['all'])]+[(str(i),p) for i,p in enumerate(names) if i in ps]
    T='<div class="t"><table><tr>'+''.join(f'<th>{x}</th>' for x in P['th'])+'</tr>'+''.join('<tr>'+f'<th>{r[0]}</th>'+''.join(f'<td>{c}</td>' for c in r[1:])+'</tr>' for r in pref_rows(names))+'</table></div>'
    zh=B!='';cs=sorted({h['c'] for h in HOMES});towns=('、' if zh else ', ').join(f'<span lang="ja">{CITY[c]["name"]}</span>（{names[int(c[:2])-1]}）' if zh else f'{city_en(CITY[c])} ({names[int(c[:2])-1]})' for c in cs)
    js=json.dumps({'lang':t.CODE,'pref':names,**t.J},ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
    body=f'''<h1>{P['h1']}</h1><p>{e(P['lead'])}</p>
<div class="k"><p>{e(P['chk'])}</p><p>{P['chk2']}</p></div>
<div class="homes"><div class="fl">{fl('type',P['type'],list(enumerate(t.J['kind'])))}{fl('pref',P['pref'],prefs)}{fl('max',P['max'],[('',t.J['any'])])}{fl('rooms',P['rooms'],[('',P['anyr'])]+[(str(n),P['more_r'].format(n=n)) for n in(2,3,4,5,6,8)])}{fl('sort',P['sort'],list(zip(('low','high','new','big','lot'),P['sorts'])))}</div>
<div class="ck">{ck('y82')}{ck('park')}{ck('saved')}</div>
<p id="cnt" aria-live="polite">{P['loading']}</p><ul class="hl" id="list"></ul><button id="more" type="button" hidden>{P['more']}</button><noscript><p>{P['nojs']}</p></noscript><dialog id="dt" aria-labelledby="dtt"></dialog></div>
<h2>{P['read']}</h2><ul>{''.join(f'<li>{x}</li>' for x in P['reads'])}</ul>
<h2>{P['towns']}</h2><p>{towns}{'。' if zh else '.'}</p><p>{P['towns2']}</p>
<h2>{P['typ']}</h2><p>{e(P['typ2'])}</p>{T}<a class="go" href="{B}/checklist/">{P['go']}</a>
<h2>{P['src']}</h2><p class="n">{P['src1']}</p><p class="n">{e(P['src2'])}</p><p class="n">{P['src3']}</p><script type="application/json" id="tx">{js}</script><script src="/assets/homes.js" defer></script>'''
    return ('/homes/',e(P['title']),e(P['desc']),body)
