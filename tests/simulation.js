// Headless checks of the simulation:  node tests/simulation.js
const fs=require('fs'),path=require('path');const root=path.join(__dirname,'..');const rd=f=>fs.readFileSync(path.join(root,f),'utf8');
const src=['data','sim','systems','ai','cheats'].map(f=>rd(`js/${f}.js`)).join('\n');const saves=['first-edition','second-edition'].map(n=>[n,rd(`tests/saves/${n}.json`)]);
let fail=0;const ok=(c,t)=>{console.log((c?'ok    ':'FAIL  ')+t);if(!c)fail++};
new Function('m','ok','saves',src+`
initMap(m);const quiet=()=>{UI.ask=e=>e.o[e.o.length-1][1]();UI.peace=(c,w)=>settle(c,G.C[G.me],'regime')};
const sane=()=>{const bad=[];for(const c of G.C)for(const k of['cash','men','uni','rsv','pp','fuel','inc'])if(!isFinite(c[k]))bad.push(c.tag+'.'+k);for(const d of G.D)if(!isFinite(d.org)||!isFinite(d.str)||d.p<0||d.p>=NP||!G.C[d.c])bad.push('division '+d.id);for(let p=0;p<NL;p++)if(!G.C[G.P.ctl[p]]||!G.C[G.P.own[p]])bad.push('region '+p);return bad};
ok(NL>1400&&M.tags.length===173,'map has '+NL+' regions and '+M.tags.length+' countries');
ok(ADJ.every((a,i)=>a.length>0),'every region has a neighbour');
for(const[tag,hist,seed]of[['VNM',true,1],['USA',true,2],['BRA',false,3]]){start(tagI[tag],{seed,hist});quiet();const t=Date.now();let mx=0;for(let i=0;i<9200;i++){tick();mx=Math.max(mx,G.D.length)}const b=sane();ok(!b.length,tag+(hist?' historical':' open world')+' runs 25 years, '+((Date.now()-t)/9200).toFixed(1)+' ms a day'+(b.length?': '+b.slice(0,5):''));ok(mx<2600,'  divisions stay in bounds ('+mx+')');const s=save(),d=G.day;load(s);tick();ok(G.day===d+1&&!sane().length,'  save and load, '+Math.round(s.length/1024)+' KB')}
for(const[n,s]of saves){load(s);quiet();const d=G.day;for(let i=0;i<200;i++)tick();ok(G.day===d+200&&!sane().length,'save from the '+n+' still plays')}
// cheats: a weak country against a strong one
{const go=()=>{start(tagI.KHM,{seed:9,hist:false});quiet();for(let i=0;i<10;i++)tick();return G.C[G.me]};let c=go();const old=c.cash;
setCheat('cash',1);c.cash-=5000;tick();ok(c.cash===9999,'cheat: money refills');setCheat('cash',0);ok(c.cash===old,'cheat: switching money off gives the old treasury back');
for(const k in CHEATS)setCheat(k,1);const w=declare(G,G.C[tagI.VNM],c,'Conquest');const n=c._d.length,ships=c._f.reduce((s,f)=>s+f.s.sub+f.s.esc+f.s.car,0),b0=c.home.filter(p=>G.P.ctl[p]===c.i).reduce((s,p)=>s+G.P.civ[p]+G.P.mil[p]+G.P.infra[p],0);
for(let i=0;i<200&&isEn(c.i,tagI.VNM);i++){tick();if(i===5)nuke(G.C[tagI.VNM].st.nuk=3&&G.C[tagI.VNM],c.cap);if(i===20)missile(Object.assign(G.C[tagI.VNM],{st:{...G.C[tagI.VNM].st,msl:40}}),c.cap,40)}
ok(c._d.length>=n&&c._d.every(d=>d.str===1&&d.org>=TS(c,d.t).org*.99),'cheat: invincible divisions all survive ('+c._d.length+' of '+n+')');ok(c._f.reduce((s,f)=>s+f.s.sub+f.s.esc+f.s.car,0)>=ships,'cheat: no ship is lost');ok(mine(c).every(p=>!G.P.dmg[p]),'cheat: nothing stays damaged');ok(G.alarm<=G.cht.was.calm,'cheat: alarm does not rise');ok(!sane().length,'cheat: state stays sane');
c=go();for(const k in CHEATS)if(k!=='turbo')setCheat(k,1);const p=c.home.find(p=>!canBuild(c,'civ',p)),v=G.P.civ[p];c.q_=[{k:'civ',p,pr:0}];c.res=[{id:TECH.find(t=>!c.tech[t.id]&&(!t.need||c.tech[t.need])).id,pr:0}];const tid=c.res[0].id;tick();ok(G.P.civ[p]===v+1&&c.tech[tid]===1,'cheat: building and research finish in a day');
const r=recruit(c,0);refs();tick();ok(r.tr<=0&&r.str===1,'cheat: recruits are ready in a day');const to=c.home.find(q=>q!==c.cap&&path(c.i,c.cap,q)?.length>0);r.m=0;r.path=path(c.i,c.cap,to);const len=r.path.length;for(let i=0;i<len;i++)tick();ok(r.p===to,'cheat: a region a day');
for(const k of['army','navy','land','tech'])GIFTS[k][2](c);tick();ok(c.home.every(p=>G.P.infra[p]===8)&&TECH.every(t=>c.tech[t.id]),'cheat: one-tap help works');
declare(G,c,G.C[tagI.LAO],'Conquest');GIFTS.win[2](c);ok(!EN[c.i].size,'cheat: win your wars ends them all');const s=save();load(s);ok(cheat('god')&&cheat('cash',G.me)&&!cheat('cash',tagI.USA),'cheat: saved with the game, only for the player');for(let i=0;i<700;i++)tick();ok(!sane().length,'cheat: two more years run clean')
for(const k in CHEATS)setCheat(k,0);for(let i=0;i<60;i++)tick();ok(!sane().length&&!cheat('god'),'cheat: all off again')}
for(const[A,B,lo]of[['USA','IRQ',60],['RUS','UKR',60],['CHN','VNM',120],['IND','BGD',25]]){start(tagI.CHE,{seed:5,hist:false});quiet();for(let i=0;i<40;i++)tick();by(B).bl=-1;G.guar=[];const w=declare(G,by(A),by(B),'Conquest');let i=0;while(G.W.includes(w)&&i<1200){tick();i++}ok(i>=lo,A+' against '+B+' lasts '+i+' days')}
`)(JSON.parse(rd('data/map.json')),ok,saves);
console.log(fail?fail+' failed':'all passed');process.exit(fail?1:0);
