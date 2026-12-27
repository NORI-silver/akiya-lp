"""物件の町名から、地図に置くおおよその場所を決める（homes.py が使う）。番地は扱わないので、場所は町や大字のまん中まで。
- tools/town_points.json：一覧にある市町の {市町村コード5桁:{町名:[緯度,経度]}}。国土交通省「位置参照情報」（令和元年度版）を加工したもの。
  npm の japan-address-search 2.1.1 に入っているデータから、一覧にある市町の分だけを取り出した。市町を足したら、その市町の分も足す（無い市町の物件は地図に出ない）
- 町名が見つからない物件は、市町のまん中（町名の点の中央値）に置き、画面で「町のまん中」と分かるようにする"""
import json,os,re,statistics,unicodedata
P=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'town_points.json'),encoding='utf-8'))
K='〇一二三四五六七八九'
def num(s):
    if '十' in s:a,b=s.split('十');return (K.index(a) if a else 1)*10+(K.index(b) if b else 0)
    return K.index(s)
def norm(a):
    a=re.sub(r'\s','',unicodedata.normalize('NFKC',a));a=re.sub('([一二三四五六七八九]?十[一二三四五六七八九]?|[一二三四五六七八九])丁目',lambda m:f'{num(m[1])}丁目',a)
    return re.sub('大字|字','',a).replace('ヶ','ケ').replace('ヵ','カ').replace('ノ','の').replace('之','の')
N={c:{norm(k):v for k,v in t.items()} for c,t in P.items()}
MID={c:[round(statistics.median(v[i] for v in t.values()),4) for i in(0,1)] for c,t in P.items()}
def place(h):
    """[緯度,経度] は町や大字、[緯度,経度,1] は市町のまん中、None は不明"""
    c=h['c'][:5];t=N.get(c)
    if not t:return None
    a=norm(h.get('a') or '')
    for i in range(len(a),1,-1):        # 町名＋小字のときは、長く合うところまで
        if a[:i] in t:return t[a[:i]]
    if len(a)>1:
        e=[t[k] for k in t if k.endswith(a)]        # 「下中町市之枝」が「市之枝」とだけ書かれている
        if e and all(x==e[0] for x in e):return e[0]
        e=[t[k] for k in t if k.startswith(a)]      # 旧町名だけのとき。散らばりが約5kmまでなら、そのまん中
        if e and all(max(x[i] for x in e)-min(x[i] for x in e)<.05 for i in(0,1)):return [round(sum(x[i] for x in e)/len(e),4) for i in(0,1)]
    return MID[c]+[1]
