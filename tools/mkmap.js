// 地図の形（tools/map.json）を作る。使い方: npm i topojson-client topojson-server topojson-simplify → node tools/mkmap.js 元データ.topojson 8e-6 tools/map.json
// 元データ：npm の japan-choropleth 0.1.0 の data/topojson/municipalities.topojson（国土交通省 国土数値情報 行政区域データ 2025年版、CC BY 4.0 を加工したもの）
// p は47都道府県、m は物件がある県の市町村。数字が大きいほど粗く、軽くなる
const fs=require('fs'),S=require('topojson-server'),M=require('topojson-simplify'),C=require('topojson-client');
const src=JSON.parse(fs.readFileSync(process.argv[2]));
const L=JSON.parse(fs.readFileSync(__dirname+'/listings.json')).homes,pref=new Set(L.map(h=>h.c.slice(0,2))),city=JSON.parse(fs.readFileSync(__dirname+'/cities.json')),known=new Map(city.map(c=>[c.code.slice(0,5),c]));
let t=M.presimplify(src);const w=+process.argv[3];t=M.simplify(t,w);t=M.filter(t,M.filterAttachedWeight(t,w*4));
const all=t.objects.municipalities.geometries.filter(g=>g.type);
const by=k=>{const m=new Map;all.forEach(g=>{const i=k(g);if(i)(m.get(i)||m.set(i,[]).get(i)).push(g)});return m};
const feats=(m)=>[...m].map(([id,gs])=>({type:'Feature',id,properties:{},geometry:C.merge(t,gs)}));
const P=feats(by(g=>g.id.slice(0,2)));
// 政令市の区は、1つの市にまとめる
const cityOf=g=>{if(!pref.has(g.id.slice(0,2)))return null;if(known.has(g.id))return g.id;const p=g.properties,c=city.find(c=>c.name===p.municipality&&c.code.slice(0,2)===g.id.slice(0,2));return c?c.code.slice(0,5):null};
const Mu=feats(by(cityOf));
let o=S.topology({p:{type:'FeatureCollection',features:P},m:{type:'FeatureCollection',features:Mu}},1e5);
const enc=n=>o.objects[n].geometries.map(g=>[g.id,g.type==='Polygon'?[g.arcs]:g.arcs]);
const out={t:[...o.transform.scale,...o.transform.translate].map(x=>+x.toPrecision(9)),a:o.arcs.map(a=>a.flat()),p:enc('p'),m:enc('m')};
const s=JSON.stringify(out);fs.writeFileSync(process.argv[4],s);console.log(s.length,require('zlib').gzipSync(s).length,P.length,Mu.length,out.a.length);
