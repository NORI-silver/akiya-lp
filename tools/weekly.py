"""週1回の更新の安全確認。使い方: python3 tools/weekly.py 前の listings.json → 今回の内容を1行で出す。おかしいときは止める（公開しない）"""
import json,os,sys
HERE=os.path.dirname(os.path.abspath(__file__));J=lambda p:json.load(open(p,encoding='utf-8'))['homes']
old,new=J(sys.argv[1]),J(HERE+'/listings.json');K=lambda L:{(h['c'],h['no'],h['k']) for h in L};a,b=K(old),K(new);C={m['code']:m['name'] for m in json.load(open(HERE+'/cities.json',encoding='utf-8'))}
gone=sorted({c for c,_,_ in a}-{c for c,_,_ in b})
cnt=lambda S,c:sum(x[0]==c for x in S);less=[c for c in sorted({c for c,_,_ in b}) if cnt(a,c)-cnt(a&b,c)>=5 and cnt(a&b,c)<cnt(a,c)*.7]   # 読み残しかもしれないので、月曜の確認で見る
print(f'募集中 {len(new)}件（増えた {len(b-a)}件、消えた {len(a-b)}件）'+(f'。物件が読めなかった市町: {"、".join(C[c] for c in gone)}' if gone else '')+(f'。3割より多く減った市町: {"、".join(C[c] for c in less)}' if less else ''))
if len(new)<len(old)*.7:sys.exit('物件が3割より多く減った。読み取りの失敗かもしれないので、公開しない')
for k,x in(('p','価格'),('y','建築年')):   # 読み物の表がこの2つを使うので、まとめて読めなくなったときも止める
    if sum(h.get(k) is not None for h in new)<sum(h.get(k) is not None for h in old)*.7:sys.exit(f'{x}の書いてある物件が3割より多く減った。読み取りの失敗かもしれないので、公開しない')
# 初めて見つけた日を書き足す（「新着」の印に使う）。消えた物件も残し、読めなかった市町が戻ったときに新着にしない
P=HERE+'/seen.json';S=json.load(open(P,encoding='utf-8'));D=json.load(open(HERE+'/listings.json',encoding='utf-8'))['checked']
for c,no,k in sorted(b):S['homes'].setdefault('-'.join((c,no,k[0])),D)
json.dump(S,open(P,'w',encoding='utf-8'),ensure_ascii=False,indent=0)
