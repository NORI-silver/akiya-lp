"""空き家の登録物件を、国土交通省の公開データ（Project LINKS「空き家・空き地バンク登録物件および成約物件データ」）から取り込む。
使い方: python3 tools/fetch_homes.py → tools/homes.json を書く（中身が同じなら書きかえない）→ python3 tools/build.py で /homes/ を作る
- 新しい年度のデータセットが出たら、自分で見つけて差しかえる（.github/workflows/homes-update.yml が週1回動かす）
- 利用条件は公共データ利用規約（第1.0版）。出典と「加工して作成」をページに書く
- LIFULL HOME'S・アットホームのサイトからは読まない（転載の許可を確かめていない）
- 市区町村のローマ字と公式サイトは tools/cities.json（pet-lp の tools/municipalities.json から写した）"""
import csv,io,json,os,re,sys,time,urllib.parse,urllib.request
HERE=os.path.dirname(os.path.abspath(__file__));OUT=HERE+'/homes.json'
API='https://www.geospatial.jp/ckan/api/3/action/'
KIND={'売買居住用':'buy','賃貸居住用':'rent','売買土地':'land'}   # 事業用と賃貸の土地は載せない
MAT={'木造':'Wood','軽量鉄骨造':'Light steel','鉄骨造':'Steel','RC(鉄筋コンクリート)':'Reinforced concrete','SRC(鉄骨鉄筋コンクリート)':'Steel and concrete','ブロック造':'Block'}
PARK={'空き有':1,'空有':1,'近隣':2,'無':0}
DRAIN={'下水':'Sewer','浄化槽':'Septic tank','汲み取り式':'Pit toilet','汲取':'Pit toilet'}
def get(u):
    for i in range(3):
        try:return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'open-data-fetch/1.0'}),timeout=90).read()
        except OSError:
            if i==2:raise
            time.sleep(5*(i+1))
def api(m,**q):
    r=json.loads(get(API+m+'?'+urllib.parse.urlencode(q)))
    if not r['success']:sys.exit(f'{m} が失敗しました')
    return r['result']
def num(s,cast=float):
    try:return cast(float(s))
    except ValueError:return None
def city(ix,p,c):
    for k in (c,re.sub(r'^.+?郡','',c),re.sub(r'^(.+?市).+区$',r'\1',c),re.sub(r'^.+島(?=.+[町村]$)','',c)):
        if (p,k) in ix:return ix[p,k]
def same(r):
    """登録と成約のファイルは物件番号が別々なので、種別・場所・面積・建築年月日がすべて同じなら同じ物件とみる"""
    a,b=num(r['OCCUPATION_AREA']),num(r['SIZE_OF_LOT'])
    return (r['PROPERTY_CATEGORY'],r['PREFECTURE'],r['CITY'],a,b,r['DATE_OF_CONSTRUCTION']) if a or b else None
def table(ds,name):
    x=[r for r in ds['resources'] if name in r['url'] and r['format'].upper()=='CSV']
    if len(x)!=1:sys.exit(name+' のファイルが見つかりません')
    return list(csv.DictReader(io.StringIO(get(x[0]['url']).decode('utf-8-sig'))))
def main():
    names=[x['name'] for x in api('package_search',fq='organization:sosei-joho',rows=500)['results'] if re.fullmatch(r'links-akiyabank-\d{4}',x['name'])]
    if not names:sys.exit('データセットが見つかりません')
    ds=api('package_show',id=max(names))
    if ds['license_id']!='public-data-license-v1.0':sys.exit(f"利用条件が変わっています（{ds['license_id']}）。人が確かめるまで取り込まない")
    asof=re.search(r'(\d{4})年(\d{1,2})月(\d{1,2})日時点',ds['notes'])
    if not asof:sys.exit('時点の書き方が変わっています')
    rows=table(ds,'tourokubukken');sold={same(r) for r in table(ds,'seiyakubukken')}-{None};gone=0
    ix={(m['pref'],m['name']):m for m in json.load(open(HERE+'/cities.json',encoding='utf-8'))}
    homes=[];miss=set();y1=int(asof[1])
    for r in rows:
        k=KIND.get(r['PROPERTY_CATEGORY'])
        if not k:continue
        if same(r) in sold or '商談中' in r['STRONG_POINTS']:gone+=1;continue   # 成約の記録がある、または商談中
        m=city(ix,r['PREFECTURE'],r['CITY'])
        if not m:miss.add(r['PREFECTURE']+r['CITY']);continue
        y=num(r['DATE_OF_CONSTRUCTION'][:4],int);lay=r['LAYOUT']
        h={'id':int(r['PROPERTY_NUMBER_ID']),'k':k,'c':m['code'],'p':num(r['AMOUNT/RENT'],int),
           'y':y if y and 1900<y<=y1 else None,   # 1900年は未記入の代わりの値、先の年は誤記とみて出さない
           'f':num(r['OCCUPATION_AREA']) if k!='land' else None,'g':num(r['SIZE_OF_LOT']),
           'l':lay if k!='land' and re.match(r'\d',lay) else None,   # 数字のない「R」は未記入の代わりの値
           's':r['NEAREST_STATION'] or None,'m':MAT.get(r['CONSTRUCTION']) if k!='land' else None,
           'pk':PARK.get(r['PARKING']),'d':DRAIN.get(r['DRAINAGE']),'n':1 if r['FARMLAND']=='有り' else None}
        homes.append({a:b for a,b in h.items() if b is not None})
    print('成約・商談中で外した:',gone)
    if miss:print('市区町村が見つからず外した:',miss)
    if len(homes)<1000 or len(miss)>20:sys.exit(f'件数がおかしい（{len(homes)}件、不明{len(miss)}）。書きかえません')
    homes.sort(key=lambda h:h['id'])
    new={'source':'https://www.geospatial.jp/ckan/dataset/'+ds['name'],'as_of':f'{asof[1]}-{int(asof[2]):02}-{int(asof[3]):02}','published':ds['metadata_modified'][:10],'homes':homes}
    txt='{"source":%s,"as_of":%s,"published":%s,"homes":[\n'%tuple(json.dumps(new[k]) for k in ('source','as_of','published'))+',\n'.join(json.dumps(h,ensure_ascii=False,separators=(',',':')) for h in homes)+'\n]}\n'
    if os.path.exists(OUT) and open(OUT,encoding='utf-8').read()==txt:print('変わりなし',len(homes));return
    open(OUT,'w',encoding='utf-8').write(txt);print('書きました',len(homes),new['as_of'])
if __name__=='__main__':main()
