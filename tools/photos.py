"""物件の写真。一覧にある市町の掲載の許可は Nori が取った（2026-12-25 Nori「許可は事前に取ってるから自由に使っていいよ」）。
1) python3 tools/photos.py refs pages.jsonl.gz … 物件ごとの写真のURLを tools/photo_refs.json に書き、使わなくなった写真を photos/ から消す
2) python3 tools/photos.py get OUT … まだ見ていない写真だけを取り込み、小さくして OUT に置く（位置情報などは消える）。GitHub Actions で動かす
3) OUT の写真を1枚ずつ見る。人・車のナンバー・表札・書類・個人の持ち物が分かるもの、間取り図や地図は、名前を tools/photo_no.json の no に足す。写真に「商談中」「交渉中」と書いてあるものは talk に足す（refs がその物件を一覧から外す）。残りを photos/ に置く
   python3 tools/photos.py sheet DIR → DIR/sheets の画像を見る → python3 tools/photos.py keep DIR 外す番号 商談中の番号 → build.py
ファイル名は写真のURLから作る。photos/ に無い写真はサイトに出ない（見ていない写真が出ることはない）"""
import collections,gzip,hashlib,html,io,json,os,re,sys,threading,time,urllib.parse,urllib.request,urllib.robotparser
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
MAX=5   # 1件に載せる枚数
BAD=re.compile(r'(?i)\.(?:svgz?|gif)\b|/theme/|(?<!/data)/img/|adobe|/(?:top|advertise)/upload/|/images/(?:color|char)-|/img_|/design|/assets|logo|icon|spacer|banner|madori|btn|_template_|access_log|get_trend|qr|%E5%A3%B2|%E8%B3%83|チラシ')
BADALT=re.compile(r'間取|地図|マップ|内覧申込|補助金|お問い?合わ?せ|アイコン|ロゴ|平面図|配置図|ハザード|区域|チラシ|QR|公図|バナー')
BEFORE={'163431','242080','285013','082121','122050','082163'}   # 一覧で、写真が物件番号の前にある市町
name=lambda u:hashlib.sha1(u.encode()).hexdigest()[:12]+'.webp'
SHOW=os.path.join(os.path.dirname(HERE),'photos')
ink=lambda s:len(re.sub(r'[\s|]','',s))
def images(p,plain):
    """ページの写真を [文字数で数えた位置, URL, 説明] で返す。サムネイルは、リンク先の大きい写真にかえる"""
    I=[]
    def put(tag,href):
        g=lambda k:(re.search(r'(?i)\b'+k+r'''=["']([^"']*)''',tag) or [0,''])[1]
        s=html.unescape(g('src')).strip()
        if s.startswith('data:') and g('data-src'):s=html.unescape(g('data-src')).strip()   # あとから読みこむ書き方
        if href and re.search(r'(?i)\.jpe?g$',href) and re.search(r'(?i)thumb|s\.jpe?g$',s):s=html.unescape(href)
        I.append([0,urllib.parse.urljoin(p['url'],s),html.unescape(g('alt'))]);return f'\n\ue000{len(I)-1}\ue001\n'
    h=re.sub(r'(?is)<!--.*?-->','',p['html'])
    h=re.sub(r'''(?is)<a\b[^>]*href=["']([^"']+)["'][^>]*>((?:(?!</a>).)*?<img\b(?:(?!</a>).)*?)</a>''',lambda m:re.sub(r'(?is)<img\b[^>]*>',lambda t:put(t[0],m[1]),m[2]),h)
    h=re.sub(r'(?is)<img\b[^>]*>',lambda t:put(t[0],None),h);n=0
    for x in re.split('(\ue000\\d+\ue001)','\n'+plain(h)):
        if x[:1]=='\ue000':I[int(x[1:-1])][0]=n
        else:n+=ink(x)
    return I
def refs(src):
    import towns
    H=json.load(open(HERE+'/listings.json',encoding='utf-8'))['homes'];key=lambda c,no:(c,re.sub(r'[\s‐ー]','-',no.lstrip('0')))
    P=[json.loads(l) for l in gzip.open(src,'rt',encoding='utf-8')];codes={h['c'] for h in H};got=collections.defaultdict(list)
    for p in P:
        if p['code'] not in codes or p['code']=='184233':continue   # 越前町はPDFだけ
        bl=list(towns.blocks(p))
        if not bl:continue
        I=[i for i in images(p,towns.plain) if not BAD.search(i[1]) and not BADALT.search(i[2]) and i[1]!=p['url'] and not(p['code'] in towns.KANTO and re.search('メイン画像|サムネ',i[2]))]
        if bl[0][2]:
            t='\n'+towns.plain(p['html']);a=t.find('\n物件内容\n') if p['code']=='242039' else 0
            for n,u,alt in I:
                if n>=ink(t[:max(a,0)]):got[key(p['code'],bl[0][0]),None].append((0,u,alt))
            continue
        t='\n'+towns.plain(p['html']);rx=next(r for k,r in towns.LIST.items() if k in p['url']);ms=[ink(t[:m.start()]) for m in re.finditer(rx,t)]
        for j,(no,b,_,sec) in enumerate(bl):
            if not no:continue
            if p['code'] in BEFORE:x=[i for i in I if ms[j]-14<=i[0]<=ms[j]]
            elif p['code']=='332101':x=[i for i in I if re.search(r'登録番号\D{0,2}0*'+re.escape(no.lstrip('0'))+r'(?!\d)',i[2])]
            elif 'akiya-bank/akiya-taisyaku' in p['url']:   # 矢板市の土地は、写真3枚の行の下に、物件3件の行がある
                a=j
                while a and not any(ms[a-1]<i[0]<=ms[a] for i in I):a-=1
                z=[i for i in I if i[0]<=ms[a]][-3:];x=z[j-a:j-a+1]
            elif p['code']=='112097':x=[i for i in I if no in i[1]]
            elif p['code']=='092142':x=[i for i in I if f'【{no}・' in i[2]]
            elif p['code']=='124419':x=[i for i in I if re.search(r'No[._]*'+no+r'(?!\d)',i[1]+' '+i[2])]
            elif p['code'] in towns.KANTO:e=min(ms[j+1] if j+1<len(ms) else 9**9,ms[j]+ink(b));x=[i for i in I if ms[j]<i[0]<=e]
            elif p['code']=='332160':e=ms[j+1] if j+1<len(ms) else ms[j]+ink(b);x=[i for i in I if ms[j]<=i[0]<e]
            else:e=ms[j+1] if j+1<len(ms) else ms[j]+ink(b);x=[i for i in I if ms[j]<i[0]<=e]   # 次の見出しの直前の写真は、こちらの物件のもの
            for n,u,alt in x:got[key(p['code'],no),sec].append((1,u,alt))
    use=collections.Counter(u for _,u in {(k[0],u) for k,v in got.items() for _,u,_ in v});nos=collections.Counter(key(h['c'],h['no']) for h in H);out={}
    for h in H:
        k=key(h['c'],h['no']);v=got.get((k,None),[])
        if not v:
            s=[got[q] for q in((k,False),(k,True)) if got.get(q)]
            if len(s)>1 and nos[k]>1:s=[got.get((k,h['k']=='land'),[])]   # 家と土地で番号が重なる
            v=[i for q in s for i in q]
        r=[]
        for _,u,alt in v:
            m=re.search(r'(?:No|番号)\W*(\d[\d-]*)',alt) if h['c'] in('162094','282294','242047','332101','242080') else None   # 説明の番号がちがう写真は使わない
            if m and m[1].lstrip('0')!=k[1] and k[1] not in u.rsplit('/',1)[1]:continue
            if use[u]>1 and h['c']!='162094':continue
            if u not in [x[0] for x in r]:r.append((u,alt))
        r.sort(key=lambda x:0 if re.search('外観|全景',x[1]) else 1)
        if r:out['-'.join((h['c'],h['no'],h['k'][0]))]=[u for u,_ in r[:MAX]]
    talk=set(json.load(open(HERE+'/photo_no.json'))['talk']);gone={k for k,v in out.items() if any(name(u) in talk for u in v)}
    if gone:
        s=open(HERE+'/listings.json',encoding='utf-8').read().split('\n');body=[l.rstrip(',') for l in s[1:-2]]
        body=[l for l in body if '-'.join(((h:=json.loads(l))['c'],h['no'],h['k'][0])) not in gone]
        open(HERE+'/listings.json','w',encoding='utf-8').write(s[0]+'\n'+',\n'.join(body)+'\n'+s[-2]+'\n')
        print('写真に商談中と書いてある物件を外した',sorted(gone));out={k:v for k,v in out.items() if k not in gone};H=[h for h in H if '-'.join((h['c'],h['no'],h['k'][0])) not in gone]
    json.dump(out,open(HERE+'/photo_refs.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
    keep={name(u) for v in out.values() for u in v}
    for f in os.listdir(SHOW) if os.path.isdir(SHOW) else []:
        if f not in keep:os.remove(f'{SHOW}/{f}')
    C={m['code']:m['name'] for m in json.load(open(HERE+'/cities.json',encoding='utf-8'))};n=collections.Counter(h['c'] for h in H);w=collections.Counter(k[:6] for k in out)
    print(len(out),sum(map(len,out.values())),' '.join(f'{C[c]}{w[c]}/{n[c]}' for c in n))
def get(out):
    from PIL import Image,ImageOps
    UA='akiya-listings-bot/1.0';R=json.load(open(HERE+'/photo_refs.json',encoding='utf-8'));os.makedirs(out,exist_ok=True);log={};by=collections.defaultdict(list)
    x=json.load(open(HERE+'/photo_no.json'));done={*x['no'],*x['talk'],*(os.listdir(SHOW) if os.path.isdir(SHOW) else [])}
    for u in dict.fromkeys(u for v in R.values() for u in v):
        if name(u) not in done:by[urllib.parse.urlsplit(u).netloc].append((name(u),u))
    def host(h,xs):
        rp=urllib.robotparser.RobotFileParser()
        try:rp.parse(urllib.request.urlopen(urllib.request.Request(f'https://{h}/robots.txt',headers={'User-Agent':UA}),timeout=20).read().decode('utf-8','replace').splitlines())
        except urllib.error.HTTPError as e:
            if e.code in(401,403) or e.code>=500:log[h]=f'robots {e.code}';return
            rp.parse([])
        except Exception as e:log[h]=f'robots {e}';return
        for n,u in xs:
            if not rp.can_fetch(UA,u):log[n]='robots';continue
            try:
                q=urllib.parse.quote(u,safe=':/?&=%+,;@~()!$*')
                b=urllib.request.urlopen(urllib.request.Request(q,headers={'User-Agent':UA}),timeout=30).read(25_000_000)
                im=ImageOps.exif_transpose(Image.open(io.BytesIO(b))).convert('RGB')
                if min(im.size)<150:log[n]=f'small {im.size}'
                else:
                    im.thumbnail((720,720));im.save(f'{out}/{n}',quality=62,method=6)
            except Exception as e:log[n]=f'{type(e).__name__} {e}'[:120]
            time.sleep(.8)
    T=[threading.Thread(target=host,args=a) for a in by.items()];[t.start() for t in T];[t.join() for t in T]
    json.dump(log,open(out+'/log.json','w'),ensure_ascii=False,indent=0);print(len(os.listdir(out))-1,'枚',len(log),'件は取れない')
def sheet(d):
    """DIR の写真を番号つきの一覧画像 DIR/sheets/NN.jpg にする。1枚に12枚ずつ"""
    from PIL import Image,ImageDraw,ImageFont
    L=sorted(f for f in os.listdir(d) if f.endswith('.webp'));os.makedirs(d+'/sheets',exist_ok=True);F=ImageFont.load_default(24);w,h=500,380
    for s in range(0,len(L),12):
        im=Image.new('RGB',(4*w,3*h),'white');q=ImageDraw.Draw(im)
        for j,f in enumerate(L[s:s+12]):
            a=Image.open(f'{d}/{f}');a.thumbnail((w-6,h-6));x,y=j%4*w,j//4*h;im.paste(a,(x,y));q.rectangle((x,y,x+50,y+28),fill='yellow');q.text((x+4,y),str(s+j),fill='black',font=F)
        im.save(f'{d}/sheets/{s//12:02d}.jpg',quality=88)
    print(len(L),'枚')
def keep(d,no='',talk=''):
    """見終わった DIR の写真を photos/ に置く。no・talk は sheet の番号（例 3,8）。1枚も見ていないときは使わない"""
    import shutil
    L=sorted(f for f in os.listdir(d) if f.endswith('.webp'));P=HERE+'/photo_no.json';x=json.load(open(P));N={'no':{int(i) for i in no.split(',') if i},'talk':{int(i) for i in talk.split(',') if i}}
    for i,f in enumerate(L):
        k=next((k for k in N if i in N[k]),None)
        if k:x[k]=sorted({*x[k],f})
        else:shutil.copy(f'{d}/{f}',f'{SHOW}/{f}')
    json.dump(x,open(P,'w'),indent=0);print('載せる',len(L)-len(N['no'])-len(N['talk']),'外す',len(N['no']),'商談中',len(N['talk']))
if __name__=='__main__':{'refs':refs,'get':get,'sheet':sheet,'keep':keep}[sys.argv[1]](*sys.argv[2:])
