"""/guide/akiya-bank/ と /guide/abandoned-houses-in-japan/（読み物）。英語はこのファイル、中国語は text_hans.py の guides()。
- 物件の数・価格の表は tools/listings.json から毎回作る（週1回の更新で変わる。手で書かない）
- 市町のルールは2026-12-27に公式ページ・要綱・申込書で確かめたもの。直すときは出典を開いて確かめ、日付も直す"""
import statistics
import homes as H
PUB='2026-12-27'
BUY=[h for h in H.HOMES if h['k']=='buy'];PRICED=[h['p'] for h in BUY if h.get('p') is not None]
SRC={
'stat':'https://www.stat.go.jp/data/jyutaku/2023/pdf/kihon_gaiyou.pdf','law':'https://www.mlit.go.jp/jutakukentiku/house/content/001621961.pdf',
'murakami':'https://www.city.murakami.lg.jp/site/akiya-bank/akiyariyousya.html','sayo':'https://www.town.sayo.lg.jp/cms-sypher/teijyu/doc/fixed_20240417.pdf',
'usuki':'https://www.city.usuki.oita.jp/docs/2014031400010/','motegi':'https://www.town.motegi.tochigi.jp/teiju/files/kiboutouroku2.pdf',
'oyabe':'https://www.city.oyabe.toyama.jp/kurashi/1001729/1001742/1001743/1001746.html','nyuzen':'https://www.town.nyuzen.toyama.jp/gyosei/soshiki/sumai_machidukuri/2/2/5373.html',
'asahi':'https://www.town.asahi.toyama.jp/soshiki/jumin_kodomo/ijuteiju/akiya_akichibank.html','sado':'https://www.city.sado.niigata.jp/site/ijyu/5419.html','sado2':'https://www.city.sado.niigata.jp/site/ijyu/4043.html'}
def town(t,c):
    m=H.CITY[c];return H.city_en(m) if t.CODE=='en' else f'<span lang="ja">{m["name"]}</span>'
def names(t):return getattr(t,'PREF',H.PREF)
def top(t,n=10):
    """売り家の多い市町（名前・県・件数・中間の価格）。名前から、その市町だけを選んだ一覧へ"""
    g={}
    for h in BUY:g.setdefault(h['c'],[]).append(h)
    o=[]
    for c,hs in sorted(g.items(),key=lambda x:(-len(x[1]),x[0]))[:n]:
        i=int(c[:2])-1;ps=[h['p'] for h in hs if h.get('p') is not None]
        o.append([f'<a href="{t.BASE}/homes/?pref={i}&amp;city={c}">{town(t,c)}</a>',names(t)[i],f'{len(hs):,}',H.yen(statistics.median(ps)) if ps else '-'])
    return o
def bands(labels):
    e=[-1,1e6,3e6,5e6,1e7,float('inf')];return [[l,f'{(k:=sum(a<p<=b for p in PRICED)):,}',f'{k/max(len(PRICED),1):.0%}'] for l,a,b in zip(labels,e,e[1:])]
YEAR=[h['y'] for h in BUY if h.get('y')];OLD=sum(int(str(y)[:4])<1982 for y in YEAR)
def facts(t):return {'n':f'{len(BUY):,}','priced':f'{len(PRICED):,}','nc':len({h['c'] for h in BUY}),'d':H.day(H.L['checked'],t.DATE),'med':H.yen(statistics.median(PRICED or [0])),'yrs':f'{len(YEAR):,}','old':f'{OLD:,}','oldp':f'{OLD/max(len(YEAR),1):.0%}'}
def pages(t,T,L,TS):
    """英語の2ページ"""
    f=facts(t);B=t.BASE;a=lambda k,x:f'<a href="{SRC[k]}">{x}</a>'
    note='<p class="n">Rules checked December 27, 2026. This is general information, not legal or tax advice. Towns change their rules, so confirm with the town office before you travel.</p>'
    return [
('/guide/akiya-bank/','Akiya Bank Japan: How It Works and What Towns Ask of Buyers','An akiya bank is a town-run list of vacant houses. See how to register, which towns want you to live there, and the towns with the most homes for sale.',
f'''<h1>Akiya banks: how they work and what towns ask of buyers</h1><div class="k"><p>Short answer</p><p>An akiya bank is a list of vacant homes run by a city, town or village. It is not a bank and it does not lend money. The town lists the homes. You then deal with the owner or a licensed agent. Many towns ask you to register first, and some only accept people who plan to live there.</p></div>
<h2>How buying through an akiya bank works</h2>{L(['<b>Find a home.</b> Each town runs its own list, almost always in Japanese. Our <a href="/homes/">listing search</a> shows homes from '+str(H.NC)+' towns in English','<b>Register as a user.</b> Expect an application form, a copy of your ID and often a signed pledge to follow the rules','<b>Book a viewing.</b> The town, the owner or an agent sets the time. Do not turn up without a booking','<b>Agree on the price and sign.</b> Towns say they take no part in the negotiation or the contract. Some hand this step to a licensed agent','<b>Register the title.</b> See <a href="/guide/how-to-buy-an-akiya/">the steps from viewing to keys</a>'],'ol')}
<h2>What eight towns ask of buyers</h2><p>We read the official page, rules or form of eight towns from our search. The rules are not the same, so read them before you choose a town.</p>
{TS([['Town','Do you have to live there?','How to apply','Who handles the sale'],
[a('murakami','Murakami, Niigata'),'Yes. Only for people who plan to move and settle. Buying for any other purpose is refused','Form, signed pledge and copy of ID, by post or in person','A real estate company shows the home. The city does not broker'],
[a('sayo','Sayo, Hyogo'),'You settle there or stay regularly and get along with the community, or you farm unused farmland. The mayor can approve other cases','Form, user card and copy of ID','The town asks a licensed agent to handle it'],
[a('usuki','Usuki, Oita'),'The city says it welcomes people who will settle there. The page does not give this as a condition','Form and signed pledge, online or by email, fax or post, before any viewing','A local real estate center joins at the contract stage. A judicial scrivener must register the title'],
[a('motegi','Motegi, Tochigi'),'The form lets you choose moving there, living in two places, business, farming or other','Form and signed pledge, with a copy of ID if you post it','The town passes on information and does not broker'],
[a('oyabe','Oyabe, Toyama'),'Not stated on the page','Form or online, with a copy of ID. Lasts two years','The owner or manager contacts you. The city recommends using an agent'],
[a('nyuzen','Nyuzen, Toyama'),'Not stated on the page','Online form or post. A tax certificate is no longer needed since April 2025','The town takes no part in the sale'],
[a('asahi','Asahi, Toyama'),'Not stated on the page. You sign a pledge, so read it first','Form and signed pledge, by post or in person','You deal with the owner directly or through an agent'],
[a('sado','Sado, Niigata'),f'No rule for buyers on the page. The city describes {a("sado2","the system")} as a way to introduce homes to people who want to move to Sado','Contact the office named on each listing','A real estate agent on the city list']])}
<p>None of these pages says whether a buyer who lives outside Japan can register. Ask before you plan a trip.</p>
<h2>Small rules that catch people out</h2>{L(['Murakami lets you view up to three homes at a time and negotiate on one','In Murakami, homes listed in the last three months can only be viewed by registered users who live outside the city','Oyabe registrations end after two years. Sayo removes yours two years after the end of the fiscal year you registered in, unless you apply again','Motegi asks you to promise to take an active part in your local district if you move in','In Usuki, the agent\'s fee can be up to ¥330,000 including tax for a home priced at ¥8 million or less'])}
<h2>Five questions to ask the town</h2>{L(['Can I register if I live outside Japan?','Do I have to live in the house, and for how long each year?','Can someone view the house for me, or can we do it by video?','Does an agent handle the contract, and what is the fee?','Are there district fees or duties, such as cleaning days?'])}<p>Open any home in our <a href="/homes/">listing search</a> to get a ready-made message in Japanese and the contact details of the town office. You send it yourself. We do not take inquiries.</p>
<h2>Towns with the most homes for sale</h2><p>From our own count of homes for sale on official town pages, checked {f['d']}. The middle price means half of the homes cost less. Homes with no listed price are counted but left out of the middle price. Select a town to see its homes.</p>{T([['Town','Prefecture','Homes for sale','Middle price']]+top(t))}<p class="n">Our search covers {H.NC} towns, not all of Japan. Other towns may have more homes.</p>
<a class="go" href="/homes/">Search all towns</a>
<h2>Sources</h2><p class="n">Official pages, rules and forms of the eight towns, linked in the table above. Prices and counts come from the town pages named on each listing.</p>{note}'''),
('/guide/abandoned-houses-in-japan/','Abandoned Houses in Japan: How Many, Prices and How to Buy','Japan has 9 million vacant homes. About 43% are not for rent, for sale or second homes. See the numbers, real asking prices and how to buy one.',
f'''<h1>Abandoned houses in Japan: the numbers, the prices and how to buy one</h1><div class="k"><p>Short answer</p><p>Japan counted 9,002,000 vacant homes in October 2023. About 3,856,000 of them were not for rent, not for sale and not second homes. An empty house still has an owner, so you can only buy it if the owner agrees to sell. In our search, half of the homes with a listed price cost {f['med']} or less.</p></div>
<h2>How many houses are empty?</h2>{T([['2023 survey','Homes','Share of all homes'],['All vacant homes','9,002,000','13.8%'],['Not for rent or sale, and not second homes','3,856,000','5.9%']])}<p>The bigger number includes flats waiting for a tenant and holiday homes. The smaller number is closer to what people mean by abandoned. It grew by 369,000 in five years.</p><p>The prefectures with the highest vacancy rates were Tokushima (21.3%), Wakayama (21.2%), Kagoshima (20.5%), Yamanashi (20.4%) and Kochi (20.3%). These rates cover all vacant homes, including rentals and holiday homes.</p>
<h2>What do they cost?</h2><p>These are asking prices for the {f['priced']} homes for sale in {f['nc']} towns that list a price, taken from official town pages and checked {f['d']}. The price is for the house as it is. Repairs, taxes and fees come on top.</p>{T([['Asking price','Homes','Share']]+bands(['¥1 million or less','Over ¥1 million to ¥3 million','Over ¥3 million to ¥5 million','Over ¥5 million to ¥10 million','Over ¥10 million']))}<p>Check the building year as well as the price. Of the {f['yrs']} homes that give a building year, {f['old']} ({f['oldp']}) were built before 1982. Japan made its earthquake rules stricter in June 1981, so ask about earthquake resistance.</p><a class="go" href="/homes/?max=3000000">See homes up to ¥3 million</a>
<h2>Can you just take an empty house?</h2><p>No. A house that looks abandoned still belongs to someone, often to several relatives who inherited it. All the owners must agree to sell, so ask whether the inheritance has been registered. Homes on a town's <a href="/guide/akiya-bank/">akiya bank</a> are the easier place to start, because the owner has already asked the town to list them.</p>
<h2>Why owners are under more pressure to act</h2><p>Land with a home on it gets a large cut in the yearly fixed asset tax. For the first 200 m², the tax is worked out on one-sixth of the value. Since December 13, 2023, a town can guide the owner of a badly kept vacant house to fix it. If the town goes on to issue a formal recommendation, the tax cut ends.</p><p>The same rule applies to you once you own the house. If you will be away for long periods, plan who will air it, cut the grass and check the roof.</p>
<h2>How to buy one</h2>{L(['Check <a href="/guide/can-foreigners-buy-property-in-japan/">the rules and taxes for foreign buyers</a>','Read <a href="/guide/akiya-bank/">what towns ask of buyers</a>. Some want you to live there','Take <a href="/checklist/">the viewing checklist</a> with you','Get a written repair estimate before you sign','Need help in English? See <a href="/companies/">companies that help foreign buyers</a>'],'ol')}
<h2>Sources</h2><ul class="n"><li><a href="{SRC['stat']}">Statistics Bureau: 2023 Housing and Land Survey, basic results (Japanese)</a></li><li><a href="{SRC['law']}">Ministry of Land, Infrastructure, Transport and Tourism: the 2023 change to the vacant house law (Japanese)</a></li><li>Asking prices and building years: official town pages named on each listing</li></ul>{note}''')]
