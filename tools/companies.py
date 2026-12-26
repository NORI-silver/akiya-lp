"""/companies/（外国人の購入を手伝う会社の一覧）。英語・簡体字・繁体字で同じものを作る。
- 一覧：tools/companies.json（公式サイトに外国語対応・外国人／海外在住者の購入支援の明記があり、
  免許・登録番号も公式サイトで確かめた会社だけ。並びは種類と名前の順で、順位ではない）
- 文章：tools/text_en.py・text_hans.py・text_hant.py の CO。相談文は端末の中で作り、サイトは受け取らない"""
import json,os,html,datetime
HERE=os.path.dirname(os.path.abspath(__file__))
LANG={'en':'en','zh-Hans':'hans','zh-Hant':'hant'}
MSG='''{name} 御中

はじめまして。日本で空き家（住宅）の購入を検討している、海外在住の者です。
外国語での対応が可能と拝見し、ご相談です。

1. 購入の相談や物件探しの手伝いをお願いできますか。
2. 対応できる地域と、進め方（オンライン相談の可否など）を教えてください。
3. 費用の目安を教えてください。

どうぞよろしくお願いいたします。

氏名：
メール：
住んでいる国：'''
def page(t):
    CO,lg=t.CO,LANG[t.CODE];e=html.escape
    rows=json.load(open(HERE+'/companies.json',encoding='utf-8'))
    day=lambda s:t.DATE(datetime.date.fromisoformat(s))
    def entry(r):
        f=CO['f'];contact=f'<a href="{e(r["contact"])}" rel="noopener">{f["src"]}</a>'
        if r['email']:contact+=f'<br>{f["email"]}: {e(r["email"])}'
        trs=''.join(f'<tr><th>{f[k]}</th><td>{e(r[k][lg])}</td></tr>' for k in('place','license','lang','area','help'))
        trs+=f'<tr><th>{f["contact"]}</th><td>{contact}</td></tr><tr><th>{f["checked"]}</th><td>{day(r["checked"])}</td></tr>'
        return f'<h3>{e(r["name"])}</h3><div class="t"><table>{trs}</table></div>'
    body=f'<h1>{CO["h1"]}</h1><p>{CO["lead"]}</p><div class="k"><p>{CO["note"]}</p></div>'
    for kind in('agent','scrivener','management'):
        rs=sorted((r for r in rows if r['kind']==kind),key=lambda r:r['name'].lower())
        if rs:body+=f'<h2>{CO["kinds"][kind]}</h2>'+''.join(map(entry,rs))
    data=json.dumps([{'n':r['name_ja'],'m':r['email']} for r in sorted(rows,key=lambda r:r['name'].lower())],ensure_ascii=False).replace('<','\\u003c')
    opts=''.join(f'<option value="{i}">{e(r["name"])}</option>' for i,r in enumerate(sorted(rows,key=lambda r:r['name'].lower())))
    body+=f'''<h2>{CO['msgH']}</h2><p>{CO['msg1']}</p><label for="co-pick">{CO['pick']}<select id="co-pick">{opts}</select></label><textarea id="co-msg" lang="ja" aria-label="{CO['msgH']}"></textarea><div class="send2"><button id="co-copy" type="button" data-ev="company_copy">{CO['copy']}</button><a id="co-mail" class="ch" href="#" hidden>{CO['mailBtn']}</a></div>
<h2>{CO['srcH']}</h2><p class="n">{CO['src1']}</p>
<script>{{const D={data},T={json.dumps(MSG,ensure_ascii=False)},p=document.getElementById('co-pick'),m=document.getElementById('co-msg'),a=document.getElementById('co-mail'),c=document.getElementById('co-copy');
const set=()=>{{const r=D[p.value];m.value=T.replace('{{name}}',r.n);a.hidden=!r.m;if(r.m)a.href='mailto:'+r.m}};
p.onchange=set;set();
a.onclick=()=>{{a.href='mailto:'+D[p.value].m+'?subject='+encodeURIComponent('空き家購入の相談')+'&body='+encodeURIComponent(m.value)}};
c.onclick=async()=>{{try{{await navigator.clipboard.writeText(m.value)}}catch{{m.select();document.execCommand('copy')}}c.textContent={json.dumps(CO['copied'],ensure_ascii=False)};setTimeout(()=>c.textContent={json.dumps(CO['copy'],ensure_ascii=False)},2500)}}}}</script>'''
    return ('/companies/',CO['title'],CO['desc'],body)
