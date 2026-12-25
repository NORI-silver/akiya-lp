"""crawl_towns.py が読んだページから、募集中の物件の価格・広さ・間取りなどの事実だけを取り出して tools/listings.json を書く。
使い方: python3 tools/towns.py pages.jsonl.gz 読んだ日(YYYY-MM-DD)
- 交渉中・商談中・成約・受付休止の物件は入れない。番地・連絡先・紹介文・写真は取り出さない
- 市区町村ごとの書き方は TOWNS に書く。書き方が分からない市区町村は載せない（まちがった値を出さないため）"""
import collections,gzip,html,json,os,re,sys,unicodedata
HERE=os.path.dirname(os.path.abspath(__file__))
def plain(h):
    h=re.sub(r'(?i)</t[dh]>','|',h);h=re.sub(r'(?i)</tr>|<br\s*/?>|</(p|li|h\d|div|dd|dt)>','\n',h)
    h=unicodedata.normalize('NFKC',html.unescape(re.sub(r'<[^>]+>','',h))).replace('\u200b','').replace('\ufeff','')
    h=re.sub(r'[ \t]+',' ',h);return re.sub(r'\s*\n[\s|]*','\n',h)
STOP=re.compile(r'協議中|交渉(?:中|成立|予定)|商談中|成約|仲介業者と決定|契約済|契約予定|契約手続|受付休止|受付停止|受付終了|募集停止|募集終了|売約|申込あり|取下げ|取り下げ|一時停止|見学停止|売却済|賃貸成約|成約見込|取り?扱い?終了|登録取消|掲載終了|満室|お\s*試\s*し\s*居\s*住')
NUM=r'(?<![\d,.])(\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?)'
MONEY=re.compile(NUM+r' ?億 ?(?:'+NUM+r' ?万)? ?円|'+NUM+r' ?万 ?(?:(\d) ?千)? ?円|(?<![\d,])(\d{1,3}(?:,\d{3})+) ?円|(?<![\d,.])(\d{1,2}) ?千 ?円')
f=lambda s:float(s.replace(',',''))
def money(m):
    a,b,c,d,e,g=m.groups()
    if g:return int(g)*1000
    return round(f(a)*1e8+(f(b)*1e4 if b else 0)) if a else round(f(c)*1e4+(int(d)*1000 if d else 0)) if c else round(f(e))
def prices(t):
    """(売値, 月の家賃)。値下げの「A万円→B万円」はあとの方をとる"""
    t=re.sub(r'[\d,.]+ ?万?円 ?(?:→|⇒|から) ?(?=[\d,.]+ ?万?円)','',t);S=[];R=[];A=[]
    for m in MONEY.finditer(t):
        pre=re.sub(r'[\s|]+','',t[max(0,m.start()-16):m.start()]);post=t[m.end():m.end()+8]
        if re.search(r'敷金|礼金|共益|管理費|補助|最大|上限|固定資産|手数料|町会|区費|自治会|費用|税|保証|駐車|単価',pre) or re.match(r'\s*/ ?(?:坪|平方|平米|m2)',post):continue
        v=money(m)
        if v>3e8:continue
        amb=v<3e5 and (not pre or pre.endswith('価格・賃料') or not re.search(r'売|賃|月',pre+post[:4]))
        mo=bool(re.match(r'[\s)]*(?:/|・)? ?月',post));r=mo or v<3e5 and bool(re.search(r'賃[^売]*$|月額?[^売]*$',pre) or re.match(r'[\s)]*(/|・)? ?(月|1か月|ヶ月)',post))
        lab=0 if re.search(r'価格|金額|売買|売却|賃料|家賃|賃貸|売価',pre) else 1
        (A if amb and not re.match(r'[\s)]*/? ?月',post) else R if r else S).append((lab,m.start(),v))
    if A and not S and not R:(R if re.search('賃貸',t) and not re.search('売買(?!・賃貸)|売却|売家',re.sub(r'\(売買\)|（売買）','',t)) else S).append(min(A))
    return (min(S)[2] if S else None),(min(R)[2] if R else None)
def area(t,lab):
    m=re.search(r'(?:'+lab+r')[^\d\n|]{0,12}[\s|:】]*(?:公簿|実測|登記簿|約|延べ|宅地|合計)?[ :]*'+NUM+r' ?(?:m2|平方メートル|平米|平方m)',t)
    if not m:m=re.search(r'(?:'+lab+r')\(平米\)[\s|]*'+NUM,t)
    return f(m[1]) if m and f(m[1])>=10 else None
def year(t):
    m=re.search(r'(?:建築年[度月]?|築年[月数]?|建築時期|建築|築年月日)[^\d\n]{0,14}[\s|:】]*[^\d\n]{0,14}?((?:19|20)\d\d)(?: ?年|\))',t)
    if m:return int(m[1])
    m=re.search(r'(?:建築年[度月]?|築年[月数]?|建築時期|建築)[^\d\n]{0,14}[\s|:】]*[^\d\n]{0,10}?(大正|昭和|平成|令和) ?(\d+|元)',t) or re.search(r'(大正|昭和|平成|令和) ?(\d+|元)年(?:\d+月)?(?:建築|築)',t)
    return {'大正':1911,'昭和':1925,'平成':1988,'令和':2018}[m[1]]+(1 if m[2]=='元' else int(m[2])) if m else None
def fields(t,land=False):
    lay=re.search(r'(?<![\d.])(\d{1,2}) ?([Ss]?[Ll]?[Dd]?[Kk])(?![A-Za-z])',t);sale,rent=prices(t)
    pair=re.search(r'床面積 ?/ ?土地面積[\s|]*'+NUM+r' ?m2[^/\n]*/ ?'+NUM+' ?m2',t)
    fl=area(t,'延べ?床面積|家屋床面積|専有面積|建物面積|床面積|延床|(?<!付属)(?<!付帯)建物');lot=area(t,'土地面積|敷地面積|土地')
    if '周辺画像は360度画像' in t:   # 長岡市は項目名が画像なので、並びで読む
        a=re.search(r'\n(\d[\d,.]*)m2\(',t);z=re.search(r'\n合計 (\d[\d,.]*)m2',t);w=re.search(r'\n(明治|大正|昭和|平成|令和)(\d+|元)年[^\n]*(?=\n\d[\d,.]*m2\()',t)   # 面積のすぐ上の行だけ
        lot=f(a[1]) if a else None;fl=f(z[1]) if z else None
        if w:t+='\n建築年 '+w[0].strip()
    if pair:fl,lot=f(pair[1]),f(pair[2])
    if not fl:   # 「1階 70m2」「2階 30m2」だけのところは足す
        a=[f(m[1]) for m in re.finditer(r'(?<!\d)[12]階(?:面積)?[\s|:]*'+NUM+r' ?(?:m2|平方メートル)',t)]
        if 0<len(a)<3 and re.search(r'(?<!\d)1階(?:面積)?[\s|:]*\d',t):fl=round(sum(a),2)
    h=re.search(r'空き?(家|地)(?!バンク|情報|検索|\(|・|物件)|物件内容:? ?(建て?物|土地|空地)|^\s*([家地])[-‐]',t[:260])
    if re.search(r'\n売り?地\n|】 ?土地|物件種別[\s|]*(?:土地|宅地|空き?地)(?![及・付]|と建)|取引形態[\s|]*売り?地|^\s*土地番号',t):land=True
    elif h:land=any(g in('地','土地','空地') for g in h.groups())   # 1件の見出しに書いてあれば、それに従う
    if not lay and not fl and (re.search(r'売り?地|更地|土地のみ|土地情報',t) or re.search(r'土地 ?(?:\n|-)',t[:120])):land=True
    r={'l':None if land else lay and lay[1]+lay[2].upper(),'f':None if land else fl,'g':lot,'y':None if land else year(t),
       'pk':1 if re.search(r'駐車(?:場|スペース)[^\n|]{0,10}[\s|:]*(?:有|あり|\d+ ?台|スペース\d)',t) else 0 if re.search(r'駐車(?:場|スペース)[\s|:]*(?:無|なし)',t) else None}
    return land,sale,rent,{k:v for k,v in r.items() if v is not None}
def when(s):
    """「令和4(2022)年」「昭和53年」→ 西暦"""
    m=re.search(r'(?:19|20)\d\d',s)
    if m:return int(m[0])
    m=re.search(r'(昭和|平成|令和) ?(\d+|元)',s)
    return {'昭和':1925,'平成':1988,'令和':2018}[m[1]]+(1 if m[2]=='元' else int(m[2])) if m else None
# 町名だけ（番地は取らない）。項目名の無い表は、市区町村ごとの並びで読む
ROW={'184233':r'^\n[^\n]+\n([^\n|]+)','045811':r'^\n[^\n]+\n([^\n|]+)','362085':r'^\n\d+号\|?\n(?:見学予定[^\n]*\n)?([^\n|]+)','163422':r'\n([^\n|]+)\|[\s|]*$','242039':r'^\n?物件番号[\d-]+(?:※[^:]*)?:([^\n|]+)','422070':r'^No[^\n]*?】([^\n(]+)','202045':r'物件住所:([^\n]+)',
 '082112':r'登録物件\d+ ([^\s【]+)','082350':r'\(つくばみらい市([^)\d]+)','082261':r'^\nNo\.\d+\|\n([^\n|]+)','082368':r'^\n\d+\|\n([^\n|]+)','092118':r'^\n物件番号\([\d-]+\)矢板市([^\s]+)','093840':r'円(?:/月)? ?[^\n(]+\(([^)]+)\)','094072':r'・那須町(?:大字)?([^)\n]+)\)','102083':r'^\n\d+\|\n([^\n|]+)',
 '093432':r'茂木町大字([^\n|]+)','122106':r'^\nNo\.? ?\d+\.([^_\n]+)_','122351':r'番物件[^\n]*\n([^\n|]+)','122360':r'】([^ \n]+地区)','124419':r'No\.\d+\(([^)]+)\)','082163':r'No\.? ?\d+】 ?([^\s\d]+)','133078':r'物件\(([^)]+)\)'}
def district(t,c,name):
    m=re.search(ROW[c],t) if c in ROW else None
    if not m and (c not in ROW or c in KANTO):m=re.search(r'(?:物件所在地|所在地)[\s|:】]*(?:樺戸郡)?([^\n|<]{2,40})',t) or re.search('('+name+r'[^\n|<]{'+('1' if c in KANTO else '2')+',30})',t)
    if not m:return None
    s=re.sub(r'^.*?[都道府県](?=.{2,}[市町村])|^(?:佐用|樺戸)郡','',m[1].strip());s=re.sub(r'^.{2,4}郡(?='+name+')','',s);s=re.sub('^'+name,'',s).replace('大字','')
    s=re.match(r'\s*((?:\d+(?=条|丁目)|[^\d\s(（|【<※,、。・:~])*)',s)[1];s=re.sub(r'(?:字|番地|の)$','',s)
    if c in KANTO:s=re.sub(r'(?<=..)字.+$','',s)
    return s if len(s)<=14 and re.search('[一-龥]',s) and not re.search(r'では|支所|^面積|字なし|PDF|物件|詳細|売買|賃貸|写真|万円|公式|ホームページ|価格|空き家',s) else None
def more(t,land):
    """くわしい情報。翻訳できるよう、決まった値だけにする（文章は取り出さない）"""
    r={};g=lambda rx:re.search(rx,t)
    m=g(r'([^\s|/・、,()（）:]{1,16}駅)(?:から|まで|より)?[ まで]*(徒歩|車)で?(?:約)? ?(\d+)分') or g(r'([^\s|/・、,()（）:]{1,16}駅)[(|\s]{1,3}()(\d+(?:\.\d+)?) ?(?:km|キロメートル)')
    if m:
        s=re.sub(r'^.*(?:線|鉄道|智頭急行|JR)(?=.+駅)','',m[1])
        if 2<=len(s)<=9:r['st']=[s,{'徒歩':'w','車':'c','':'k'}[m[2]],float(m[3]) if '.' in m[3] else int(m[3])]
    if g(r'応相談|価格交渉可|値段交渉可|交渉可能'):r['ng']=1
    if g(r'市街化調整区域(?!外)'):r['zn']=1
    if g(r'再建築不可'):r['nr']=1
    if g(r'居宅不可'):r['nh']=1
    if g(r'土砂災害(?:特別)?警戒区域(?!外)'):r['ls']=1
    if g(r'浸水想定区域(?!外)'):r['fd']=1
    if g(r'農地(?:と\S{0,4})?付|農地も|付帯物件[\s|]*(?:田|畑)|現況[\s|]*農地'):r['fm']=1
    if land:return r
    m=g(r'(?:構造|物件種別)[^\n|]{0,6}[\s|:]*([^\n]{2,30})');s=m[1] if m and re.search('木造|鉄骨|コンクリ|ブロック|RC',m[1]) else ''
    if not s:
        m=g(r'(?:^|[\n|「 ])((?:木造|鉄骨造|軽量鉄骨造|鉄筋コンクリート造)[^\n|]{0,20})');s=m[1] if m else ''
    if s:r['w']='m' if len(re.findall('木造|鉄骨|鉄筋コンクリ|ブロック|RC',s))>1 else 'w' if '木造' in s else 'c' if re.search('鉄筋|RC',s) else 's' if '鉄骨' in s else 'b'
    m=re.search(r'(\d) ?階 ?建|(平屋|平家)',s) or g(r'階数[\s|:]*(\d)階')
    if m:r['fl']=1 if m.lastindex==2 else int(m[1])
    m=g(r'(?:空き?家(?:になった|時期|時期))[\s|]*(?:時期)?[\s|]*([^\n]{4,24})')
    if m and '/' not in m[0]:
        y=when(m[1])
        if y and 1950<y<2028:r['vs']=y
    m=g(r'空き家時期\|[^\n/]*/ ?([^\n|]{4,14})')
    if m and when(m[1]):r['vs']=when(m[1])
    m=g(r'(?:駐車(?:場|スペース)|車庫)[^\n|]{0,12}[\s|:]*(\d{1,2}) ?台')
    if m:r['pn']=int(m[1])
    m=g(r'(?:トイレ|便所)[\s|:]*([^\n]{0,24})')
    if m:
        s=m[1]
        if re.search('汲み?取|くみ取',s):r['tl']='p'
        elif '水洗' in s:r['tl']='f'
    if '浄化槽' in t:r['sw']='t'
    elif g(r'公共下水|下水道[\s|:]*(?:接続済|有|あり)|下水道?\|\s*下水道(?!な)|公営上下水道'):r['sw']='p'
    elif r.get('tl')=='p' or g(r'・汲み?取'):r['sw']='n'
    wl,pb=g(r'井戸水|水道[^\n]{0,8}[\s|:]*井戸'),g(r'公営水道|公営上|上水道(?:[ ,、・\n/]|有)|水道[\s|:]*上水道')
    if wl or pb:r['wt']='b' if wl and pb else 'l' if wl else 'p'
    if 'プロパン' in t:r['gs']='l'
    elif g(r'都市ガス'):r['gs']='c'
    m=g(r'補修(?:の要否|は)?[^\n|]{0,8}[\s|:]*([^\n]{0,16})')
    if m and re.search('不要|必要|補修',m[0]):r['rp']=0 if '不要' in m[0] else 2 if '大幅' in m[0] else 1 if '必要' in m[0] else None
    elif g(r'修[繕理]必?要?箇所[\s|:]*(?!なし|無)[^\n|\s]'):r['rp']=1
    m=g(r'ペット[^\n|]{0,8}?[\s|:]*(不可|可)')
    if m:r['pt']=int(m[1]=='可')
    return {k:v for k,v in r.items() if v is not None}
# 一覧のページ: (URLに含む文字, 1件の始まりの正規表現)。1つ目の括弧が物件番号
LIST={
 'nyuzen.toyama.jp/iju_teiju/jutaku/5386':r'\n(\d{3})\|?\n(?=(?:売買|賃貸))',
 'city.murakami.lg.jp/site/akiya-bank/m-akiya-bank-bukken':r'\nNo\.? ?(\d+) ',
 'town.asahi.toyama.jp/soshiki/jumin_kodomo/ijuteiju/akiyabank':r'\n(\d{2,3})\|?\n(?=(?:\S+\n)?(?:写真|詳細)\d)',
 'city.usuki.oita.jp/docs/2020030500033':r'\n臼杵市空き家バンク登録 ?No\.? ?(\d+)',
 'town.tagami.niigata.jp/docs/12292':r'\n(\d{3})\|?\n(?=\(PDF)',
 'city.asakuchi.lg.jp/page/13085':r'\n(?=(?:建物|土地)番号\d+\n所在地)(?:建物|土地)番号(\d+)',
 'city.okaya.lg.jp/kurashi_tetsuzuki/seikatsu_sodan/akiya/9758':r'\n(?=[\d,.]+万円\n管理番号)()',
 'town.echizen.fukui.jp/kurashi/04/09/p004049':r'\n((?:[家地][-‐])?R?\d[\d-]*)\|\n(?=[^\n]+\|\n(?:売買|賃貸))',
 'city.oyabe.toyama.jp/ijyu/1001572/1003141/1004072':r'\n登録No\.(\d+)',
 'city.nabari.lg.jp/akiyabank/search/all':r'\n物件名\n【No\.? ?(\d+)',
 'city.ise.mie.jp/kurashi/hikkoshi_sumai/akiya/bank/baibai/index':r'\n物件番号([\d-]+)',
 'city.ise.mie.jp/kurashi/hikkoshi_sumai/akiya/bank/chintai/index':r'\n物件番号([\d-]+)',
 'miyoshi.i-tokushima.jp/docs/4873':r'\n(\d+)号\|?\n',
 'town.onagawa.miyagi.jp/onagawa_akiya':r'\n(\d+)\|\n',
 'town.kamikawa.hyogo.jp/0000000317':r'\n物件番号 (\S+) \S+ (?=[^\n]*\n物件概要)',
 'town.sayo.lg.jp/cms-sypher/teijyu/akiya/list.jsp':r'\n(?:【[^】\n]*】)*\s*([A-Z] ?\d+ ?R ?\d+(?:-\d+)?)',
 'city.shiso.lg.jp/cgi-bin/recruit.php/2/list':r'\n([A-Z]+ ?[-‐ー] ?\d+)\n(?=物件詳細)',
 'city.minamikyushu.lg.jp/cgi-bin/recruit.php/1/list':r'\nNo\.? ?(\d+) ?',
 'city.niimi.okayama.jp/akurashi/customer/customer_search':r'(?<!NEW)(?<!商談中)(?<!交渉中)(?<!成約)(?<!成約済)\n(?=(?:(?:NEW|商談中|成約|成約済|交渉中)\n)*(?:販売価格|賃貸価格|賃料|家賃)\n)()',
 'city.matsusaka.mie.jp/soshiki/47/tourokubukken':r'\n登録番号 ?No\.? ?(\d+)\n',
 'city.tatsuno.lg.jp/iju/akiya-bank/':r'\n物件番号(\d+)\n(?=物件番号)',
 'town.tsukigata.hokkaido.jp/site/iju/1087':r'\n登録番号:No\.? ?(\d+)',
 'city.arao.lg.jp/kurashi/sumai/akiya/akiya-bank/page4331':r'\n空[家地]バンク(\d+)号 (?=空)',
 'city.nishiwaki.lg.jp/iju/akiya_bank/index':r'(?<=詳しく見る>>\n)()(?=西脇市)',
}
# 1件1ページのところ: (URLに含む文字, 題名から物件番号をとる正規表現)
PAGE={'city.sado.niigata.jp/site/ijyu/':r'^(\S+?-\d+):佐渡島','city.nishiwaki.lg.jp/iju/akiya_bank/':r'\((\d+)\)','city.kasai.hyogo.jp/akiya/iju/':r'物件番号([\w-]+)',
 'city.nakama.lg.jp/akiya/':r'物件No\.? ?(\d+)','city.makurazaki.lg.jp/site/ijyu/':r'空き家情報 ?No\.? ?(\d+)','city.hirado.nagasaki.jp/kurashi/life/sumai/akiya/akiyabank/':r'No\.? ?(\d+)【',
 'city.uto.lg.jp/':r'【空き家(R\d+-\d+)号】','city.kasaoka.okayama.jp/teiju-akiya/teijyuu/':r'(?:物件|土地)情報\(.*No\.? ?(\d+)','city.nagaoka.niigata.jp/akiya/':r'空き家情報\(No\.? ?([\d-]+)\)',
 'city.nabari.lg.jp/akiyabank/property/':r'【No\.? ?(\d+)','city.ise.mie.jp/kurashi/hikkoshi_sumai/akiya/bank/touroku/':r'物件番号([\d-]+)','town.sayo.lg.jp/cms-sypher/teijyu/akiya/detail.jsp':r'([A-Z]\d+R\d+(?:-\d+)?)'}
# 関東（2026-12-25）
LIST.update({
 'city.tsukuba.lg.jp/cgi-bin/recruit.php/2/list':r'\n物件番号(\d+)\n',
 'city.sano.lg.jp/cgi-bin/recruit.php/2/list':r'\n登録番号(\d+-\d+)',
 'town.tohnosho.chiba.jp/cgi-bin/recruit.php/1/list':r'\n(?=[^\n]+\n(?:売買|賃貸)[^\n]*\n(?:[^\n]{1,8}\n){0,3}物件番号:\d)()',
 'town.okutama.tokyo.jp/cgi-bin/recruit.php/1/list':r'\n物件番号:(\d+)\n',
 'city.chikusei.lg.jp/akiya/akiya.php':r'\n物件番号:(\d+)','city.sakuragawa.lg.jp/akiya/akiya.php':r'\n物件番号:(\d+)','city.namegata.ibaraki.jp/akiya/akiya.php':r'\n物件番号:(\d+)',
 'town.ibaraki-yachiyo.lg.jp/akiya.php':r'\n物件番号:(\d+)','town.hatoyama.saitama.jp/akiya.php':r'\n【?物件番号:(\d+)','town.mashiko.lg.jp/mashikonokurashi/akiya.php':r'\n登録番号 \| (\d+)(?=\n)',
 'town.mutsuzawa.chiba.jp/akiya':r'\nNo\.(\d+) ',
 'akiya-bank/page002897':r'\n登録物件番号\|\n?(\d+)','akiya-bank/page007096':r'\n登録物件番号\|\n?(空き地\d+)',
 'akiya-bank/exercise/akiyabaikyaku':r'\n(?:空[家地])No\.? ?(\d+)',
 'tochigi-sakura.lg.jp/viewer/akiya/search.html':r'\n【(R?\d+-\d+)・',
 'town.motegi.tochigi.jp/teiju/akiyabank':r'\n登録番号:(\d+)\n',
 'akiya-bank/akiya-taisyaku':r'\n物件番号 ?: ?(\d+-\d+)','akiya-bank/akiya-baibai':r'\n物件番号\((\d+-\d+)\)',
 'town.shioya.tochigi.jp/info/1080':r'\n登録番号:No\.(\d+)','town.mibu.tochigi.jp/docs/2020052100013':r'\n登録番号:([SR]+\d+)',
 'town.nasu.lg.jp/0094/info-0000000011':r'\n[^\n]{0,24}\(物件番号:(\d+)',
 'akiyabanku/1450770585203':r'\n物件No\.([A-Z]?\d+-\d+)\n(?=物件概要)','town.otaki.chiba.jp/':r'\n(?:商談中:)?No\.(\d+)\(',
 'site/teiju-syoushi/akiya-chintai':r'\n((?:土地)?\d{3})\|?\n(?:《[^\n]*\n)?(?=神奈川県)','city.sakado.lg.jp/soshiki/37/1359':r'\n・?物件番号(\d+):',
 'city.shibukawa.lg.jp/':r'\n(\d{2,3})\|\n(?=[^\n]+\n)','registered_property_info/page000499':r'\n登録物件(\d{3}) ',
 'city.mobara.chiba.jp/0000007702':r'\nNo\.? ?(\d+)\.','city.futtsu.lg.jp/0000007202':r'\n[^\n]{0,24}登録番号(\d+)\((?=売買|賃貸)',
 'akiya/akiyabank_buyer':r'\nNo\.(\d+) (?=[^\n]+\n我孫子市)','city.kisarazu.lg.jp/':r'\n物件概要\(([AT]\d+)\)','kenchikushisetsu/page100050':r'\n物件概要\(No\.(\d+)\)',
 'city.higashimatsuyama.lg.jp/soshiki/37/4040':r'\n登録番号(\d+)\n','town.oarai.lg.jp/akiyabank/aki':r'\n登録番号\|\n(\w+)\(クリック',
 'vill.hinohara.tokyo.jp/0000000581':r'\n(?:売買|賃貸)物件\([^)]*\)物件番号(\d+)','city.sosa.lg.jp/page/page000263':r'\n(\d{2})\|\n(?=\d+番物件)',
 'town.nagara.chiba.jp/soshiki/2/1628':r'\n(\d{2,3})\|','akiyabank/3962':r'\n登録番号 ?(S\d+-\d+)\n','city.ota.gunma.jp/page/1150':r'\n(R\d+-\d+)\|?\n(?=(?:賃料 )?[\d.,]+ ?万?円)',
 'town.ami.lg.jp/0000009864':r'\n物件登録番号 No\.(\d+)','info-0000005214':r'\n(\d{6})\|\n','akiya/page004131':r'\nNo\.(\d+)\|\n','info-0000003952':r'\n物件番号【([^】]+?)号?】',
 'nakagawa.lg.jp/archives/property':r'\nNo\.(\d+)\n',
 'ijyuu.city-kasama.jp/house-bank':r'\n[^\n]*空[家地][^\n]*\n【No\.? ?(\d+)】',
 'akiya_taisaku/202303310952':r'\nNo\.(\d+) ?【',
})
PAGE.update({'ijyuu.city-kasama.jp/house_bank/':r'【No\.? ?(\d+)】','sano.lg.jp/cgi-bin/recruit.php/2/detail':r'登録番号(\d+-\d+)','kisarazu.lg.jp/soshiki/toshiseibi/jutaku/1/bukkennitirann/':r'物件概要\(([AT]\d+)\)','akiya/living/000097/000381/p':r'【(R?\d+-\d+)・','sumai/akiyabank/':r'空[家地]バンクNo\.? ?(\d+)','sumai-joho/akiya-taisaku/':r'物件詳細ページNo\.? ?(\d+)','city.itako.lg.jp/akiya/':r'^物件No\.? ?([A-Z]-\d+)',
 'akiya-bank/exercise/akiya':r'物件詳細ページ 空[家地]No\.? ?(\d+)','town.shioya.tochigi.jp/':r'登録番号No\.(\d+)','akiyabanku/akiyajoho/':r'登録ナンバー ?([A-Z]?\d+-\d+)',
 'akiyabank_bukken/':r'登録番号([RH]\d+-\d+)','city.annaka.lg.jp/':r'^No\.? ?(\d+)\(','akiya-taisaku/page':r'空き家バンク登録物件\(No\.? ?(\d+)\)','1000929/1008111/':r'空き?[家地]バンク物件No\.? ?(\d+)',
 'town.oarai.lg.jp/akiyabank/':r'物件詳細\((\w+)\)','town.nagara.chiba.jp/soshiki/2/':r'空き家物件ナンバー(\d+)','city.sammu.lg.jp/kurashi/jyutaku/akiya/':r'登録番号([A-Z]?\d+-\d+)',
 'teiju/jutaku/akiya_':r'^(\d+-\d+) .*物件','akiyasumai/akiyajyouhou/':r'物件情報詳細\(([家土][-ー]\d+)'})
# 1件1ページだが、番号が題名に無いところ: 本文から番号をとる
BODY={'tsukuba.lg.jp/cgi-bin/recruit.php/2/detail':r'\n物件番号(\d+)\n','okutama.tokyo.jp/cgi-bin/recruit.php/1/detail':r'\n物件番号[:|\s]*(\d+)','tohnosho.chiba.jp/cgi-bin/recruit.php/1/detail':r'物件番号:(\d+)','akiya.php?mode=detail':r'(?:物件番号|登録番号)[:|\s]*(\d+)','nakagawa.lg.jp/archives/property/':r'物件情報\nNo\.(\d+)\n','searchHouseDetail.do':r'物件番号:\s*(\d+)','town.yamakita.kanagawa.jp/':r'\nNo\.(\d{5,6})\n','site/teiju-syoushi/akiya-':r'\n物件No\.\|\n((?:土地)?\d+)\|'}
# 一覧の下の、成約した物件の欄の見出し。ここから先は読まない
END={'akiya-bank/akiya-baibai':r'\n商談中物件一覧','akiya-bank/akiya-taisyaku':r'\n商談中物件一覧','city.kisarazu.lg.jp/':r'\n契約済・取消','soshiki/37/1359':r'\n成約済物件','page100050':r'\n成約済み物件','0000007702':r'\n[^\n]*成約物件','soshiki/2/1628':r'\n[^\n]*成約済み物件情報','akiya-bank/page002897':r'\n以下(?:交渉中|成約済)','akiya-bank/page007096':r'\n(?:以下(?:交渉中|成約済)|現在、交渉中物件)','registered_property_info':r'最終更新日'}
# 市町ごとの書き方のちがいを、読む前にそろえる: コード → (正規表現, 置きかえ)
FIX={
 '082058':[(r'建物面積\((\d階)\)',r'\1面積'),(r'建物面積 計','建物面積')],
 '082112':[(r'\|\n([\d.,]+m2)(?:\n畑[^\n]*)?\|?\n([\d.,]+m2|-)\|',r'|\n敷地面積 \1\n延床面積 \2\n'),(r'(\n[\d,]+万)(?=\n)',r'\1円')],   # 項目名が無い
 '082121':[(r'⓵[^\n]*','要相談')],   # 区画ごとに値段がちがう
 '082236':[(r'(?:公簿|実測)面積','敷地面積'),(r'坪[\d.,]+ ?万?円','要相談'),(r'建物:<1階>[^計]*計:','建物:'),(r'[\d.]+平方メートルの内(?=\d)','')],   # 坪単価は総額と取りちがえるので読まない
 '092045':[(r'\n\d+平方メートル(?:以上|未満)[^\n]*','')],
 '092142':[(r'\n面積\|(?=\d)','\n敷地面積|'),(r'敷地全体面積','敷地面積'),(r'設備・条件\|[\s\S]*?(?=\n【R?\d+-\d+・|$)','')],
 '093432':[(r'(\d万)(?=/月|\()',r'\1円')],
 '094111':[(r'建物(\d)階の面積',r'\1階面積'),(r'敷地全体面積','敷地面積'),(r'\n物件を探す\n物件種別[\s\S]*$',''),(r'(\n(?:売買|賃貸)\n土地)(?=\n)',r'\1\n物件種別 土地')],
 '102059':[(r'(\nR\d+-\d+\|?\n)(?=\d{2,3},\d{3}円)',r'\1賃料 ')],
 '122351':[(r'(万円)\|?\n(?:\(母屋\)\n)?([\d.,]+平方メートル)\|?\n([\d.,]+平方メートル)',r'\1\n建物面積 \2\n土地面積 \3')],
 '123498':[(r'(\n[^\n]*土地[^\n]*\n(?:売買|賃貸)[^\n]*\n)',r'\1物件種別 土地\n')],
 '133086':[(r'物件の種別','物件種別')],'142174':[(r'物件住所地','所在地')],'143642':[(r'住所:','所在地:'),(r'(?:管理費|修繕積立金|共益費)[^\n]*','')],
}
def tidy(c,t):
    """選ばれていない「□」を消し、階数や面積の書き方をそろえる"""
    if '■' in t:t=re.sub(r'□ ?[^\s|□■]+','',t).replace('■','')
    t=re.sub(r'(?:(\d)階建て?|平屋建?て?) ?([\d.,]+ ?(?:m2|平方メートル))',lambda m:f'{m[2]}\n階数 {m[1] or 1}階',t).replace('補修の要・不要','補修の要否')
    if c=='122262':   # 項目名の行と値の行に分かれている表
        def pair(m):
            k=m[1].split('|');v=m[2].split('|');return '\n'+'\n'.join(a+' '+b.strip().replace('\n',' ') for a,b in zip(k,v))+'\n'
        t=re.sub(r'\n(?:基本情報 |設備等 )?((?:取引形態|水道)\|[^\n]+)\|\n((?:[^|]*\|){6,8})',pair,t)
    for a,b in FIX.get(c,()):t=re.sub(a,b,t)
    return re.sub(r'\n((?:昭和|平成|令和|大正)(?:\d+|元)年)\|',r'\n建築年 \1|',t)
IDIN=re.compile(r'(?:物件登録番号|管理番号|登録番号|物件番号)[\s|::]*([\w-]+)')
def blocks(p):
    """ページ → (物件番号, 本文, 1件1ページか, 土地の欄か)"""
    t='\n'+plain(p['html']);ti=unicodedata.normalize('NFKC',p['title']);u=p['url']
    if p['code'] in KANTO:t=tidy(p['code'],t)
    for k,rx in PAGE.items():
        m=k in u and re.search(rx,ti)
        if m:
            i=t.rfind(ti[:14])
            if p['code'] in KANTO:   # 題名と同じ見出しのうち、すぐ下に物件の表があるもの
                a=[x.start() for x in re.finditer(re.escape(m[0].strip()),t)];g=[x for x in a if re.search(r'(?:所在地|住所地|地域)[|:\s]',t[x:x+700])] or [x for x in a if re.search(r'円|m2|平方メートル',t[x:x+900])];i=(g or a or [0])[-1]
            b=t[max(i,0):];e=re.search(r'お問い?合わ?せ先|このページに関する|この記事に関する|このページを見ている|\n絞り込み検索|\n物件種別\n売買\n',b[60:])
            yield m[1],(ti+'\n'+b[:60+e.start()] if e else ti+'\n'+b[:3000]),True,'土地情報' in ti or bool(re.search(r'\n売り?地\n',b[:300]));return
    for k,rx in BODY.items():
        m=k in u and re.search(rx,t)
        if m:
            a=[x.start() for x in re.finditer(rx,t) if x[1]==m[1]];b=t[([x for x in a if re.search('所在地',t[x:x+700])] or a)[-1]:]
            if 'yamakita' in u or 'matsuda' in u:b=t[max(t.rfind('\n'+ti[:12],0,m.start()),0):]   # 見出しに価格や間取りがある
            e=re.search(r'お問い?合わ?せ先|問い合わせ先|お問い合わせ\n|このページに関する|印刷する|担当不動産業者|\n新着物件|周辺マップ',b[60:])
            yield m[1],(b[:60+e.start()] if e else b[:3000]),True,bool(re.search(r'\n売地',b[:400]));return
    for k,rx in LIST.items():
        if k in u:
            m=re.search(rx,t)
            for q,x in END.items():
                e=q in u and m and re.search(x,t[m.end():])
                if e:t=t[:m.end()+e.start()]
            ms=list(re.finditer(rx,t))
            for i,m in enumerate(ms):
                b=t[m.start():ms[i+1].start() if i+1<len(ms) else m.start()+700];b=re.split(r'\n(?:賃貸物件一覧|空き地\n空き地の登録|全国版空き家バンク\n|成約実績|成約物件|商談中物件一覧|[^\n]*問い合わせの時点|[^\n]*年度別|【交渉中】登録番号)',b[:1500])[0];no=m[1] or (IDIN.search(b) or [0,''])[1]
                head=[x[1] for x in re.finditer(r'\n[^\n]{0,8}(空き?家|空き?地)[^\n]{0,8}(?=\n)',t[:m.start()])]
                yield no,b,False,bool(head) and '地' in head[-1] and '家' not in head[-1] and '空家' not in m[0]
            return
KANTO=set(json.load(open(HERE+'/bank_urls.json',encoding='utf-8')))
def main():
    src,day=sys.argv[1:3];P=[json.loads(l) for l in gzip.open(src,'rt',encoding='utf-8')];out={};st=collections.defaultdict(collections.Counter)
    dead=set();NAME={m['code']:m['name'] for m in json.load(open(HERE+'/cities.json',encoding='utf-8'))};paged={p['code'] for p in P if any(b[2] for b in blocks(p))}
    now=collections.defaultdict(set)   # 関東は、いまの一覧にのっている番号だけにする（取り下げた物件のページが残っている市町がある）
    norm=lambda no:re.sub(r'[\s‐ー]','-',no.lstrip('0'))
    for p in P:
        if p['code'] in KANTO:
            for b in blocks(p):
                if not b[2] and b[0]:now[p['code']].add(norm(b[0]))
    for p in P:
        for no,b,single,sec in blocks(p):
            if single and now.get(p['code']) and norm(no) not in now[p['code']]:st[p['code']]['一覧に無い']+=1;continue
            c=p['code'];key=(c,re.sub(r'[\s‐ー]','-',no.lstrip('0')) if no else None);two=c in paged
            if not no:st[c]['番号なし']+=1;continue
            if '佐渡島' in b[:60]:b=b[:b.find('\n')]+b[max(b.find('物件概要'),0):]   # 上の価格の変更の記録を読まない
            if 'sayo.lg.jp' in p['url']:b=re.sub(r'賃料及び','',b) if single else re.sub(r'賃料及び','',b).split('物件詳細|')[0]
            if 'city.ise' in p['url'] and single:t=plain(p['html']);b=b[:b.find('\n')]+t[max(t.find('\n物件内容\n'),0):][:1200]   # メニューを読まない
            q=re.search(r'(?:取扱状況|募集状況)[\s|:]*(\S+)',b)
            if q and '受付中' not in q[1]:dead.add((*key,sec));continue
            chk=b[:260] if single else b
            if single:chk+='\n'.join(l for l in plain(p['html']).split('\n') if len(l)<140 and re.search(r'(?<![\w-])'+re.escape(no)+r'(?![\w-])',l))   # 見出しだけに「交渉中」と書くところがある
            if STOP.search(re.sub(r'成約(?:時|の際|促進|した場合|後|奨励)','',chk)):dead.add(key if two else (*key,sec));continue
            if c in KANTO and '店舗物件' in b:st[c]['店舗']+=1;continue   # 住まいではない
            land,sale,rent,x=fields(b,land=sec)
            if sale is None and rent is None and not re.search(r'相談|要問|0円',b):st[c]['価格も相談も無い']+=1
            k='land' if land else 'rent' if sale is None and (rent is not None or (re.search('賃貸|賃料',b) and not re.search('売買|売却|販売',b))) else 'buy'
            if c in KANTO:
                if no.startswith('土') or c=='093424' and single and not {'f','l','y'}&x.keys():k='land'   # 益子町の1件のページには種別が無い
                if rent and sale==rent*12:sale=None   # 年額と月額の両方が書いてある
            r={'no':no,'k':k,'c':c,'p':rent if k=='rent' else sale,'r':rent if k!='rent' else None,'u':p['url'],'a':district(b,c,NAME[c]),**x,**more(b,land)};r={a:v for a,v in r.items() if v is not None}
            if not two:key=(*key,sec,k)   # 一覧だけの市区町村は、家と土地・売買と賃貸で番号が重なることがある
            o=out.get(key)
            if o and o['k']!=r['k']:   # 売買か賃貸かは、値段が書いてあるほうのページに従う
                a,b=('p' in v or 'r' in v for v in(o,r));w=o if a and not b else r if b and not a else r if single else o
                k='land' if w['k']=='buy' and 'land' in(o['k'],r['k']) else w['k'];o['k']=r['k']=k
            if o is None or single:out[key]={**(o or {}),**r}
            else:out[key]={**r,**o}
    L=[v for k,v in out.items() if k not in dead]
    for v in L:
        if v['c'] in KANTO:
            for a in ('l','f','y','rp','w','fl','vs','tl') if v['k']=='land' else ('r',) if v['k']=='rent' else ():v.pop(a,None)
    M={}   # 同じ番号の土地が売買と賃貸の両方に出ていたら、1件にまとめる
    for v in L:
        i=(v['c'],v['no'],v['k']);M[i]={**v,**M[i]} if i in M else v
    L=list(M.values());dup={(v['c'],v['p'],v['g']) for v in L if v['k']=='buy' and 'p' in v and 'g' in v}
    L=[v for v in L if not(v['c'] in KANTO and v['k']=='land' and (v['c'],v.get('p'),v.get('g')) in dup)]   # 同じ物件が、家と土地の両方の一覧に出ている
    C={m['code']:m for m in json.load(open(HERE+'/cities.json',encoding='utf-8'))}
    for v in L:st[v['c']][v['k']]+=1
    for k in dead:st[k[0]]['交渉中など']+=1
    for c,n in st.items():print(C[c]['name'],dict(n))
    print('募集中',len(L),'除いた',len(dead));L.sort(key=lambda v:(v['c'],v['no']))
    open(HERE+'/listings.json','w',encoding='utf-8').write('{"checked":%s,"homes":[\n'%json.dumps(day)+',\n'.join(json.dumps(v,ensure_ascii=False,separators=(',',':')) for v in L)+'\n]}\n')
if __name__=='__main__':main()
