"""市区町村の公式サイトから、空き家バンクの物件のページをさがして読む（GitHub Actions で動かす）。
使い方: python3 tools/crawl_towns.py 出力フォルダ 上位の数（国のデータで物件が多い順）｜listed（いま一覧にある市町だけ）｜08,09（都道府県の番号。その県の全部の市区町村）｜bank（bank_urls.json の市町だけ）
- 公式サイトと同じドメインだけを読む。LIFULL HOME'S・アットホームなど民間のサイトは読まない
- robots.txt を守り、1つのサイトには1.2秒以上あけて、最大45ページまで
- 物件のことが書いてあるページのHTMLだけを pages.jsonl.gz に置く（公開しない。価格や広さだけを取り出すため）"""
import collections,concurrent.futures as cf,gzip,heapq,html,json,os,re,sys,time,urllib.parse as up,urllib.request as ur,urllib.robotparser as rp
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE);from towns import LIST,blocks   # 物件の一覧のページと、物件の取り出し方
UA='akiya-listings-bot/1.0'
BANK=json.load(open(HERE+'/bank_urls.json',encoding='utf-8'))   # 市区町村コード → 物件一覧のページ。書いてあるところは、ここから読み始める（最大80ページ）
MAXP,GAP,LIMIT=45,1.2,240
SKIP=re.compile(r'\.(jpe?g|png|gif|svg|zip|docx?|xlsx?|pptx?|mp4|css|js|ico|webp|pdf)($|\?)|/(en|english|zh|ko|cn|kr)/|mailto:|tel:|javascript:|print=|calendar|login',re.I)
def score(t,u,depth,near,bank=False):
    s=300 if not bank and any(k in u for k in LIST) else 0   # 一覧を先に読む。後回しにすると、最大のページ数に届いて読めないことがある
    if re.search(r'空き?家.{0,8}(バンク|情報|物件)|空き?家・?空き?地',t):s+=100
    elif re.search(r'空き?家',t):s+=60
    if re.search(r'akiya',u,re.I):s+=40
    if re.search(r'移住|定住|住まい|住宅',t):s+=25
    if re.search(r'サイトマップ',t):s+=12
    if near:   # 空き家バンクのページから出るリンク
        if re.search(r'物件|一覧|売買|売却|売家|賃貸|登録(番号|No)|詳細|[NnＮ][oOｏ][.．]?\s*\d|第?\d+号|番号',t):s+=55
        elif re.fullmatch(r'\W*[\dA-ZＡ-Ｚ０-９-]{1,8}\W*|次.{0,5}',t):s+=40
    if bank and near and re.search(r'mode=detail|/detail/\d|/property/(?:page/)?\d|/house_bank/',u):s+=120   # 物件1件のページ
    if re.search(r'申請|様式|要綱|補助|助成|特定空|計画|協議会|解体|除却|相談会|セミナー|登録したい|募集します|過去|成約',t):s-=70
    return s-6*depth
def decode(b,ct):
    m=re.search(r'charset=["\']?([\w-]+)',ct or '') or re.search(r'charset=["\']?([\w-]+)',b[:3000].decode('ascii','ignore'))
    e=(m[1] if m else 'utf-8').lower()
    if e in('shift_jis','x-sjis','shift-jis','sjis'):e='cp932'
    try:return b.decode(e,'replace')
    except LookupError:return b.decode('utf-8','replace')
def text(h):return re.sub(r'\s+',' ',html.unescape(re.sub(r'(?s)<(script|style)\b.*?</\1>|<!--.*?-->|<[^>]+>',' ',h))).strip()
def town(m):
    t0=time.time();bank=BANK.get(m['code']);starts=bank or [m['url']];start=starts[0];base=re.sub(r'^www\d*\.','',up.urlsplit(start).netloc);out=[];log={'code':m['code'],'pages':0,'kept':0,'err':None,'seen':[]};robots={};last=0
    ok=lambda u:up.urlsplit(u).netloc==base or up.urlsplit(u).netloc.endswith('.'+base)
    def fetch(u):
        nonlocal last
        p=up.urlsplit(u)
        if p.netloc not in robots:
            r=rp.RobotFileParser()
            try:r.parse(decode(ur.urlopen(ur.Request(f'{p.scheme}://{p.netloc}/robots.txt',headers={'User-Agent':UA}),timeout=15).read(200000),'').splitlines())
            except OSError as e:r.parse(['User-agent: *','Disallow: /'] if getattr(e,'code',0) in(401,403) else [])
            robots[p.netloc]=r;last=time.time()
        if not robots[p.netloc].can_fetch(UA,u):return None,None
        time.sleep(max(0,last+GAP-time.time()));last=time.time()
        q=ur.Request(up.quote(u,safe="%/:=&?~#+!$,;'@()*[]"),headers={'User-Agent':UA,'Accept-Language':'ja'})
        with ur.urlopen(q,timeout=20) as r:
            if 'html' not in r.headers.get('Content-Type',''):return None,None
            return decode(r.read(1500000),r.headers.get('Content-Type')),r.geturl()
    seen=set(starts);again=set();heap=[(-999,i-99,u,0,'空き家バンク' if bank else '') for i,u in enumerate(starts)];n=0
    while heap and log['pages']<(80 if bank else MAXP) and time.time()-t0<LIMIT:
        sc,_,u,d,anchor=heapq.heappop(heap)
        try:h,real=fetch(u)
        except Exception as e:
            log['err']=log['err'] or f'{type(e).__name__} {getattr(e,"code","")}'.strip()
            if (u in starts or any(k in u for k in LIST)) and u not in again:again.add(u);time.sleep(5);heapq.heappush(heap,(-998,n,u,d,anchor))   # 最初のページと一覧のページは、もう1回だけ読む
            continue
        if not h or not ok(real):continue
        log['pages']+=1;t=text(h);title=text((re.search(r'(?is)<title[^>]*>(.*?)</title>',h) or [0,''])[1])
        near=bool(re.search(r'空き?家',title+anchor) or re.search(r'akiya',u,re.I) or bank and d<3);log['seen'].append([real,title[:80],anchor[:40]])
        if near and (bank or '円' in t and re.search(r'物件|売買|賃貸|間取',t) or len(re.findall(r'(?i)\.pdf["\'?]',h))>2):   # 物件をPDFで出しているところも残す
            out.append({'code':m['code'],'url':real,'anchor':anchor,'title':title,'html':re.sub(r'(?is)<(script|style|svg|noscript)\b.*?</\1>|<!--.*?-->','',h)[:600000]});log['kept']+=1
        if d>=5:continue
        for a in re.finditer(r'(?is)<a\b[^>]*?href\s*=\s*["\']?([^"\'\s>]+)[^>]*>(.*?)</a>',h):
            try:v=up.urldefrag(up.urljoin(real,html.unescape(a[1])))[0]
            except ValueError:continue
            if v in seen or SKIP.search(v) or not v.startswith('http') or not ok(v):continue
            at=text(a[2]) or ' '.join(re.findall(r'alt=["\']([^"\']*)',a[2]));s=score(at[:120],v,d+1,near,bank)
            if s>0:seen.add(v);n+=1;heapq.heappush(heap,(-s,n,v,d+1,at[:120]))
    return out,log
def main():
    out=sys.argv[1];os.makedirs(out,exist_ok=True);C=json.load(open(HERE+'/cities.json',encoding='utf-8'))
    n=collections.Counter(h['c'] for h in json.load(open(HERE+'/homes.json',encoding='utf-8'))['homes'])
    if sys.argv[2]=='listed':on=set(json.load(open(HERE+'/offices.json',encoding='utf-8')));C=[m for m in C if m['code'] in on]
    elif sys.argv[2]=='bank':C=[m for m in C if m['code'] in BANK]
    elif re.fullmatch(r'\d{6}(,\d{6})*',sys.argv[2]):C=[m for m in C if m['code'] in sys.argv[2].split(',')]
    elif re.fullmatch(r'\d\d(,\d\d)*',sys.argv[2]):C=[m for m in C if m['code'][:2] in sys.argv[2].split(',')]   # 1けたの県も 08 と書く
    else:C=sorted(C,key=lambda m:-n[m['code']])[:int(sys.argv[2])]
    logs=[];known=set(json.load(open(HERE+'/offices.json',encoding='utf-8')));found=lambda pages:any(True for p in pages for _ in blocks(p))
    with gzip.open(out+'/pages.jsonl.gz','wt',encoding='utf-8') as f:
        for last in(False,True):   # いま一覧にある市町で物件が1件も見つからなければ、少しおいて、もう1回だけ読む
            miss=[]
            with cf.ThreadPoolExecutor(40) as ex:
                T={ex.submit(town,m):m for m in C}
                for r in cf.as_completed(T):
                    try:pages,log=r.result()
                    except Exception as e:print('!!',T[r]['name'],repr(e));continue
                    if log['code'] in known and not found(pages):
                        print('物件が見つからない'+('（2回目）' if last else ''),T[r]['name'],log['pages'],'ページ',log['err'],[x[0] for x in log['seen']][:6])
                        if not last:miss.append(T[r]);continue
                    logs.append(log)
                    for p in pages:f.write(json.dumps(p,ensure_ascii=False)+'\n')
            C=miss
            if not C:break
            time.sleep(30)
    json.dump(logs,open(out+'/log.json','w'),ensure_ascii=False)
    print(f"{len(logs)}市区町村、読んだ {sum(l['pages'] for l in logs)}ページ、物件らしい {sum(l['kept'] for l in logs)}ページ、1ページも読めない {sum(l['pages']==0 for l in logs)}")
if __name__=='__main__':main()
