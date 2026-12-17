// Headless checks of the simulation:  node tests/simulation.js
const fs=require('fs'),path=require('path');const root=path.join(__dirname,'..');const rd=f=>fs.readFileSync(path.join(root,f),'utf8');
const src=['data','sim','systems','ai'].map(f=>rd(`js/${f}.js`)).join('\n');const saves=['first-edition','second-edition'].map(n=>[n,rd(`tests/saves/${n}.json`)]);
let fail=0;const ok=(c,t)=>{console.log((c?'ok    ':'FAIL  ')+t);if(!c)fail++};
new Function('m','ok','saves',src+`
initMap(m);const quiet=()=>{UI.ask=e=>e.o[e.o.length-1][1]();UI.peace=(c,w)=>settle(c,G.C[G.me],'regime')};
const sane=()=>{const bad=[];for(const c of G.C)for(const k of['cash','men','uni','rsv','pp','fuel','inc'])if(!isFinite(c[k]))bad.push(c.tag+'.'+k);for(const d of G.D)if(!isFinite(d.org)||!isFinite(d.str)||d.p<0||d.p>=NP||!G.C[d.c])bad.push('division '+d.id);for(let p=0;p<NL;p++)if(!G.C[G.P.ctl[p]]||!G.C[G.P.own[p]])bad.push('region '+p);return bad};
ok(NL>1400&&M.tags.length===173,'map has '+NL+' regions and '+M.tags.length+' countries');
ok(ADJ.every((a,i)=>a.length>0),'every region has a neighbour');
for(const[tag,hist,seed]of[['VNM',true,1],['USA',true,2],['BRA',false,3]]){start(tagI[tag],{seed,hist});quiet();const t=Date.now();let mx=0;for(let i=0;i<9200;i++){tick();mx=Math.max(mx,G.D.length)}const b=sane();ok(!b.length,tag+(hist?' historical':' open world')+' runs 25 years, '+((Date.now()-t)/9200).toFixed(1)+' ms a day'+(b.length?': '+b.slice(0,5):''));ok(mx<2600,'  divisions stay in bounds ('+mx+')');const s=save(),d=G.day;load(s);tick();ok(G.day===d+1&&!sane().length,'  save and load, '+Math.round(s.length/1024)+' KB')}
for(const[n,s]of saves){load(s);quiet();const d=G.day;for(let i=0;i<200;i++)tick();ok(G.day===d+200&&!sane().length,'save from the '+n+' still plays')}
for(const[A,B,lo]of[['USA','IRQ',60],['RUS','UKR',60],['CHN','VNM',120],['IND','BGD',25]]){start(tagI.CHE,{seed:5,hist:false});quiet();for(let i=0;i<40;i++)tick();by(B).bl=-1;G.guar=[];const w=declare(G,by(A),by(B),'Conquest');let i=0;while(G.W.includes(w)&&i<1200){tick();i++}ok(i>=lo,A+' against '+B+' lasts '+i+' days')}
`)(JSON.parse(rd('data/map.json')),ok,saves);
console.log(fail?fail+' failed':'all passed');process.exit(fail?1:0);
