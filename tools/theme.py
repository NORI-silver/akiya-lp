import math
BASE='''*{box-sizing:border-box}html{color-scheme:only light;background:#fff;-webkit-text-size-adjust:100%}body{margin:0;background:#fff;color:var(--ink);font:400 17px/1.95 var(--f);font-feature-settings:"palt"}
a{color:var(--ac);text-underline-offset:4px;text-decoration-thickness:1px}.w{max-width:1080px;margin:0 auto;padding:0 22px}main>*{max-width:700px}main>.full{max-width:none}
header .w{display:flex;flex-wrap:wrap;align-items:center;gap:0 26px;padding-top:14px;padding-bottom:14px}header a{color:inherit;text-decoration:none;font-size:15px;display:inline-flex;align-items:center;min-height:44px}header a:hover{text-decoration:underline}@media(max-width:560px){header .w{gap:0 22px}header .b:not(:nth-last-child(-n+3)){flex:0 0 100%;min-height:34px}header .b:nth-last-child(n+7)~a{font-size:15px}header .w:has(a:nth-child(7)){gap:0 17px}}header .b{font-weight:var(--hw);font-size:20px;margin-right:auto}
h1,h2,h3{font-family:var(--hf);font-weight:var(--hw);text-wrap:balance;word-break:auto-phrase}h1{font-size:clamp(34px,8.6vw,60px);line-height:1.28;margin:44px 0 20px;max-width:none}h2{font-size:clamp(25px,5.4vw,33px);line-height:1.42;margin:84px 0 18px}h3{font-size:20px;line-height:1.5;margin:34px 0 6px}p{margin:0 0 18px}
ul,ol{padding-left:1.35em;margin:0 0 20px}li{margin:8px 0}li::marker{color:var(--ac);font-weight:700}.t{overflow-x:auto;margin:0 0 24px;border-top:2px solid var(--ink)}table{border-collapse:collapse;width:100%;font-size:16px;line-height:1.7}th,td{text-align:left;vertical-align:top;padding:14px 16px 14px 0;border-bottom:1px solid var(--ln)}th{font-weight:700}tr:first-child th{font-size:14px;color:var(--sub);font-weight:400;padding-block:9px}
.k{margin:30px 0 26px;font-size:19px;line-height:1.85}.k>p:first-child{font-weight:700;font-size:16px;color:var(--ac);margin-bottom:6px}.k ul{list-style:none;padding:0;margin:0}.k li{padding:12px 0;margin:0;border-top:1px solid var(--ln)}.k li:last-child{border-bottom:1px solid var(--ln)}
.n{font-size:15px;line-height:1.8;color:var(--sub)}.n a{color:inherit}.go{display:inline-flex;align-items:center;min-height:56px;padding:0 30px;background:var(--ac);color:#fff;text-decoration:none;font-weight:700;margin:8px 0 18px}.go:hover{background:var(--ink)}
.cards a{display:block;border-top:2px solid var(--ink);padding:18px 0 26px;text-decoration:none;color:var(--sub);font-size:16px}.cards b{display:block;font:var(--hw) 22px/1.45 var(--hf);color:var(--ink);margin-bottom:4px}.cards a:hover b{color:var(--ac)}main>.cards{max-width:none;display:grid;grid-template-columns:repeat(auto-fit,minmax(min(280px,100%),1fr));gap:0 32px}
label.c{display:grid;grid-template-columns:28px 1fr;gap:14px;padding:14px 0;border-bottom:1px solid var(--ln);cursor:pointer}label.c input{width:24px;height:24px;margin:4px 0 0;accent-color:var(--ac)}button,input[type=date]{font:inherit;min-height:54px;padding:0 26px;border:2px solid var(--ink);background:#fff;color:var(--ink);font-weight:700;border-radius:0;max-width:100%}button{cursor:pointer}button:hover{background:var(--ink);color:#fff}#o{white-space:pre-wrap;border-top:2px solid var(--ink);padding:18px 0;margin:20px 0}
footer{margin-top:110px;padding:26px 0 50px;font-size:15px;color:var(--sub)}footer .w{border-top:1px solid var(--ln);padding-top:26px}footer p{max-width:640px}footer a{color:inherit}:focus-visible{outline:3px solid var(--ac);outline-offset:4px}@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}'''
G='<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=%s&display=swap">'
# ---------------- local
LOCAL_HEAD=G%'LINE+Seed+JP:wght@400;700;800'
LOCAL_CSS=BASE+''':root{--ink:#000;--ac:#0b3bd9;--sub:#5a6170;--ln:#d9dde5;--f:"LINE Seed JP","Hiragino Sans",sans-serif;--hf:var(--f);--hw:800}h1{letter-spacing:-.02em}
.sky{margin:34px 0 0}.sky .row{display:flex;align-items:flex-end;gap:clamp(5px,1.6vw,20px);border-bottom:2px solid #000}.sky .row>*{flex:1 1 0;min-width:0;display:block}.sky svg{display:block;width:100%;height:auto;max-width:56px;margin:auto}.sky rect{fill:#c3cbdb}.sky a rect{fill:var(--ac)}.sky a:hover rect{fill:#000}.sky .nm{display:flex;gap:clamp(5px,1.6vw,20px)}.sky .nm>*{flex:1 1 0;min-width:0;writing-mode:vertical-rl;margin:0;padding:10px 0;font-size:15px;line-height:1.2;display:flex;align-items:center;color:var(--sub);text-decoration:none;letter-spacing:.04em}.sky .nm a{color:var(--ac);font-weight:800;text-decoration:underline}
main>.deep{max-width:560px}.deep{margin:20px 0 10px}.deep .g{display:grid;grid-template-columns:repeat(3,1fr);gap:clamp(10px,3vw,34px);border-top:3px solid #000;align-items:start}.deep .g div{background:var(--ac);color:#fff;padding:0 12px 14px;display:flex;flex-direction:column;justify-content:flex-end}.deep b{font-size:clamp(17px,4.4vw,34px);line-height:1.2;white-space:nowrap}.deep span{font-size:14px;line-height:1.5}'''
POP=[('横浜',3753416,'/yokohama/'),('大阪',2814191,0),('名古屋',2354205,0),('札幌',1959506,0),('福岡',1671323,0),('川崎',1565872,0),('神戸',1489421,0),('京都',1425937,0),('さいたま',1350878,0),('広島',1166677,0)]
def tower(n):
    c=round(n/50000);r=math.ceil(c/3);H=r*12+4;o=''
    for i in range(c):o+=f'<rect x="{2+(i%3)*12}" y="{H-10-(i//3)*12}" width="8" height="8"/>'
    return f'<svg viewBox="0 0 36 {H}" aria-hidden="true">{o}</svg>'
SKY='<div class="sky full"><div class="row">'+''.join((f'<a href="{u}" tabindex="-1" aria-hidden="true">{tower(p)}</a>' if u else f'<span>{tower(p)}</span>') for n,p,u in POP)+'</div><div class="nm">'+''.join((f'<a href="{u}">{n}</a>' if u else f'<span>{n}</span>') for n,p,u in POP)+'</div></div><p class="n" style="margin-top:14px">窓1つが5万人。人口の多い10の市です（2026年10月の推計人口）。青い市は、もう読めます。</p>'
DEEP='<div class="deep full" role="img" aria-label="1年あたりの不足額。2030年度308億円、2040年度661億円、2065年度1,663億円"><div class="g">'+''.join(f'<div style="height:{h}px"><b>{a}</b><span>{y}</span></div>' for y,a,h in [('2030年度','308億円',78),('2040年度','661億円',167),('2065年度','1,663億円',420)])+'</div></div>'
# ---------------- kango
KANGO_HEAD=G%'Zen+Maru+Gothic:wght@400;700;900'
KANGO_CSS=BASE+''':root{--ink:#17224d;--ac:#2a3f9d;--sub:#5b6380;--ln:#dde0ec;--f:"Zen Maru Gothic","Hiragino Maru Gothic ProN",sans-serif;--hf:var(--f);--hw:900}.go,button{border-radius:99px}h1{letter-spacing:-.01em}
.hero{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.05fr);gap:30px 64px;align-items:center;padding-top:24px}.hero h1{margin:0 0 20px;font-size:clamp(36px,4.6vw,56px)}@media(max-width:820px){.hero{grid-template-columns:minmax(0,1fr)}.hero h1{font-size:clamp(35px,9.6vw,48px)}}
.nights svg{display:block;width:100%;height:auto}.leg{display:grid;gap:0;margin-top:22px}.leg div{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:4px 16px;align-items:center;padding:13px 0;border-top:1px solid var(--ln)}.leg b{font-size:18px;line-height:1.5}.leg small{display:block;font-size:14px;font-weight:400;color:var(--sub)}.leg svg{height:30px;width:auto;display:block}'''
def moons():
    o='<defs><clipPath id="m7"><rect x="0" y="0" width="29" height="60"/></clipPath></defs>'
    import itertools
    on=[2,6,9,13,17,20,24,28]   # 等間隔に近く並べた例。8つ目は0.7回分
    for i in range(30):
        x=30+(i%6)*58;y=30+(i//6)*58
        if i in on:
            part=i==on[-1]
            o+=f'<circle cx="{x}" cy="{y}" r="22" fill="#fff" stroke="#c9cee0" stroke-width="2"/>' if part else ''
            clip=f' clip-path="inset(0 30% 0 0)"' if part else ''
            o+=f'<g{" style=%sclip-path:inset(0 30%% 0 0)%s"%(chr(34),chr(34)) if part else ""}><circle cx="{x}" cy="{y}" r="23" fill="#17224d"/><path d="M{x+4} {y-12}a12.5 12.5 0 1 0 8.5 18.5a10.5 10.5 0 0 1-8.5-18.5z" fill="#ffc933"/></g>'
        else:o+=f'<circle cx="{x}" cy="{y}" r="22" fill="#fff" stroke="#c9cee0" stroke-width="2"/>'
    return f'<svg viewBox="0 0 350 292" role="img" aria-label="30の夜のうち、待機は平均7.7回">{o}</svg>'
PH='<path d="M7 3h5l3 8-4 3c2 4 4 6 8 8l3-4 8 3v5c0 2-1 3-3 3C14 28 4 18 4 6c0-2 1-3 3-3z"/>'
CAR='<path d="M3 20v-6l5-1 5-7h11l6 7 5 1v6h-4a4 4 0 0 1-8 0h-8a4 4 0 0 1-8 0z"/>'
def icons(g,n,w):
    k=math.ceil(n);s=''
    for i in range(k):
        f=min(1,n-i);s+=f'<g transform="translate({i*w} 0)"><g fill="#d5d9e8">{g}</g><svg width="{w*f:.1f}" height="32" fill="#17224d">{g}</svg></g>'
    return f'<svg viewBox="0 0 {k*w} 32" width="{k*w}" aria-hidden="true">{s}</svg>'
NIGHTS=f'<div class="nights">{moons()}<div class="leg"><div><b>待機 7.7回<small>手当は1回平均2,233円</small></b><span class="n">黄色い月の夜</span></div><div><b>電話での対応 5.0回<small>手当は1回平均609円</small></b>{icons(PH,5,34)}</div><div><b>緊急の出動 2.3回<small>手当は1回平均1,791円</small></b>{icons(CAR,2.3,40)}</div></div></div>'
# ---------------- akiya
AKIYA_HEAD='<link rel="preload" href="/assets/bricolage.woff2" as="font" type="font/woff2" crossorigin>'
AKIYA_CSS='@font-face{font-family:Bric;src:url(/assets/bricolage.woff2) format("woff2");font-weight:200 800;font-display:swap}'+BASE+''':root{--ink:#14201b;--ac:#0c6144;--sub:#59655f;--ln:#d8dfdb;--f:Bric,system-ui,sans-serif;--hf:var(--f);--hw:700}body{line-height:1.7;font-size:18px}h1{line-height:1.06;letter-spacing:-.035em;font-size:clamp(42px,8.4vw,86px)}h2{line-height:1.15;letter-spacing:-.02em;font-size:clamp(29px,5vw,40px)}h3{line-height:1.3}.k{line-height:1.6;font-size:20px}
.top{display:grid;grid-template-columns:minmax(0,1.5fr) minmax(0,1fr);gap:18px 60px;align-items:end;padding-top:18px}.top h1{margin:0}.top p{margin:0}.top .go{margin:20px 0 0}@media(max-width:820px){.top{grid-template-columns:minmax(0,1fr)}}
.house{margin:44px 0 0}.house svg{display:block;width:100%;height:auto}.house .hs{cursor:pointer}.house .hs circle{fill:var(--ac);stroke:#fff;stroke-width:3}.house .hs text{fill:#fff;font:700 19px Bric,sans-serif;text-anchor:middle}.house .hs.on circle{fill:var(--ink)}@media(max-width:700px){.house{margin-inline:-22px}.house svg{aspect-ratio:1.6}.house .hs circle{r:35px;stroke-width:5}.house .hs text{font-size:36px;transform:translateY(6px)}.house .pts{margin-inline:22px}}
.pts{list-style:none;padding:0;margin:26px 0 0;display:grid;grid-template-columns:repeat(auto-fit,minmax(min(290px,100%),1fr));gap:0 40px}.pts li{margin:0;padding:15px 0;border-top:1px solid var(--ln);display:grid;grid-template-columns:32px 1fr;gap:12px;font-size:17px;line-height:1.5}.pts i{font-style:normal;width:28px;height:28px;border-radius:50%;background:var(--ac);color:#fff;display:grid;place-items:center;font-weight:700;font-size:15px}.pts b{display:block}.pts li.on i{background:var(--ink)}.pts li.on{border-top-color:var(--ink)}'''
def house():
    o=[];L=lambda a,b,c,d,w=2:o.append(f'<path d="M{a:.1f} {b:.1f}L{c:.1f} {d:.1f}" stroke-width="{w}"/>')
    P=lambda pts,w=3,f='#fff':o.append(f'<path d="M'+'L'.join(f'{x} {y}' for x,y in pts)+f'z" fill="{f}" stroke-width="{w}"/>')
    # 奥の山
    o.append('<path d="M0 330C90 250 150 262 220 212C290 160 330 190 390 150M790 170C860 130 920 210 1000 214C1080 220 1130 290 1200 306" stroke="#b9c6bf" stroke-width="2"/>')
    # 壁
    P([(330,300),(870,300),(870,500),(330,500)])
    # 大屋根
    P([(250,250),(410,96),(790,96),(950,250)],3.5)
    for i in range(1,28):
        t=i/28;L(410+380*t,104,250+700*t,250,1.3)
    for y in(140,178,214):
        s=(y-96)/154;L(410-160*s,y,790+160*s,y,1)
    P([(396,82),(804,82),(796,102),(404,102)]);
    for x in range(420,790,24):L(x,84,x,101,1.2)
    P([(238,250),(962,250),(952,264),(248,264)])
    # 庇
    P([(296,306),(904,306),(940,344),(260,344)])
    for x in range(1,30):
        t=x/30;L(296+608*t,308,260+680*t,343,1.1)
    P([(256,344),(944,344),(940,353),(260,353)],2.5)
    # 柱と障子
    for x in(330,420,510,600,690,780,870):P([(x-5,353),(x+5,353),(x+5,486),(x-5,486)],2)
    for x in(425,515,605,695):
        P([(x+2,364),(x+78,364),(x+78,484),(x+2,484)],2)
        for k in(1,2,3):L(x+2+19*k,364,x+2+19*k,462,1.1)
        for y in(384,404,424,444,462):L(x+2,y,x+78,y,1.1 if y!=462 else 2)
    # 玄関
    P([(787,364),(863,364),(863,498),(787,498)],2);L(825,364,825,498,2)
    for x in range(793,862,8):L(x,370,x,470,1)
    # 板壁
    for x in range(342,414,12):L(x,356,x,484,1.1)
    # 縁側と石
    P([(322,486),(778,486),(778,498),(322,498)],2.5)
    for x in(340,430,520,610,700,768):P([(x-4,498),(x+4,498),(x+4,522),(x-4,522)],1.8);o.append(f'<path d="M{x-14} 532q0-11 14-11t14 11z" fill="#fff" stroke-width="2"/>')
    P([(776,506),(876,506),(884,532),(768,532)],2.5)
    # 柿の木
    o.append('<path d="M150 532C156 470 146 430 152 380M152 440C130 410 104 402 92 370M152 410C176 380 196 372 204 340M152 380C146 350 156 326 150 300M92 370C82 352 84 340 74 326M204 340C214 326 212 312 222 300M112 388C120 370 116 352 122 338M184 372C178 350 184 336 180 322" stroke-width="3"/>')
    for x,y in((74,330),(120,344),(152,306),(182,328),(220,306),(96,376),(200,350)):o.append(f'<circle cx="{x}" cy="{y}" r="9" fill="#e2711d" stroke-width="2"/>')
    # 地面・道・地下
    L(0,532,1010,532,4);o.append('<path d="M1010 532L1040 544H1200" stroke-width="4"/>');o.append('<path d="M1060 560h34M1118 560h34M1176 560h24" stroke-width="3"/>')
    o.append('<path d="M840 532V574H900" stroke-width="2.5" stroke-dasharray="7 6"/>');P([(900,556),(980,556),(980,606),(900,606)],2.5);L(940,556,940,606,2)
    # 郵便受け・草
    P([(986,470),(1012,470),(1012,492),(986,492)],2);L(999,492,999,532,2.5)
    for x in(28,58,238,262,286,1022):o.append(f'<path d="M{x} 532q-3-14-9-20M{x} 532q0-16 2-26M{x} 532q3-12 10-18" stroke-width="1.8"/>')
    pt=[(1,600,176),(2,870,392),(3,560,492),(4,940,582),(5,1056,508),(6,300,178)]
    return f'<svg viewBox="0 0 1200 620" preserveAspectRatio="xMidYMid slice" role="img" aria-label="Line drawing of an old Japanese house with six places to check"><g fill="none" stroke="#14201b" stroke-linejoin="round" stroke-linecap="round">{"".join(o)}</g>'+''.join(f'<g class="hs" data-i="{n}"><circle cx="{x}" cy="{y}" r="21"/><text x="{x}" y="{y+7}">{n}</text></g>' for n,x,y in pt)+'</svg>'
PTS=[('Roof','Look for leaks, slipped tiles and stains on the ceiling below'),('Walls and frame','Approved before June 1981? Ask about earthquake resistance'),('Floors','Sloping or soft floors can mean rot or termites'),('Water and sewage','Ask if the septic tank or sewer connection still works'),('Road access','The plot must legally connect to a road if you want to rebuild'),('The land around it','Check flood, landslide and tsunami risk on the official hazard map')]
HOUSE='<div class="house full">'+house()+'<ol class="pts">'+''.join(f'<li data-i="{i}"><i>{i}</i><span><b>{a}</b>{b}</span></li>' for i,(a,b) in enumerate(PTS,1))+'</ol></div><script>document.querySelectorAll(".house [data-i]").forEach((e,_,l)=>{const s=()=>l.forEach(x=>x.classList.toggle("on",x.dataset.i===e.dataset.i));e.onclick=()=>{s();if(e.classList.contains("hs"))document.querySelector(`.pts [data-i="${e.dataset.i}"]`).scrollIntoView({block:"center",behavior:matchMedia("(prefers-reduced-motion:reduce)").matches?"auto":"smooth"})};e.onmouseenter=s})</script>'
