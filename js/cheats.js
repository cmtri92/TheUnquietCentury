// ---------- cheats: switches kept in the save as G.cht. No browser code here. ----------
// Small hooks live where the rule lives (search for "cheat(" in sim.js and systems.js); this file refills and protects.
const CHEATS={
  cash:['Endless money','The treasury is always full'],mand:['Endless mandate','Mandate and experience are always full'],men:['Endless recruits','Reserves never run out and training takes no time'],
  fuel:['Endless fuel','Oil, fuel and power never run short'],mat:['Endless steel','Steel and chips never run short'],arms:['Endless weapons','Every weapon is in stock, with free upkeep for aircraft'],
  god:['Invincible forces','Your divisions, ships and aircraft cannot be lost'],infra:['Invincible buildings','Nothing you own can be damaged or destroyed'],fast:['Lightning moves','Troops and fleets cross a region every day'],
  build:['Instant building','Everything queued is finished the next day'],res:['Instant research','Research, programmes and breakthroughs finish the next day'],turbo:['Turbo clock','Time runs up to four times faster'],
  loyal:['Loyal nation','Unity and resolve stay at their peak'],fog:['See everything','Every enemy army is visible'],calm:['Calm world','World alarm never rises']};
const STOCK={kit:20000,art:5000,ifv:5000,tank:5000,sam:3000,uav:5000,fgt:2000,stk:1500,msl:500,nuk:50};
const FULL={cash:9999,pp:999,men:5000},SAFE=['civ','mil','yard','infra','air','fort','aa','hub','pow'];

// tops everything up; runs around each day and after each tap, so spending never bites
function topUp(){const t=G.cht;if(!t)return;const c=G.C[G.me];
  if(t.cash)c.cash=FULL.cash;
  if(t.mand){c.pp=FULL.pp;for(const k in c.xp)c.xp[k]=500}
  if(t.men){c.men=Math.max(c.men,FULL.men);for(const d of c._d||[])d.tr=0}
  if(t.fuel)c.fuel=Math.max(c.fuel,c.fcap||0);
  if(t.arms)for(const k in STOCK)c.st[k]=Math.max(c.st[k]||0,STOCK[k]);
  if(t.loyal){c.uni=1;c.rsv=1;c.exh=0}
  if(t.calm)G.alarm=Math.min(G.alarm,t.was.calm);
  if(t.fast)for(const d of c._d||[])d.rest=0;
  if(t.god){for(const d of c._d||[]){d.str=1;d.org=Math.max(d.org,TS(c,d.t).org);d.off=false}for(const f of c._f||[])f.hp=1}
  if(t.infra)for(const p of mine(c)){G.P.dmg[p]=0;G.P.rad[p]=0}}

// what a switch fills up goes back to its old level when the switch goes off
const KEEP={cash:c=>c.cash,mand:c=>[c.pp,{...c.xp}],men:c=>c.men,fuel:c=>c.fuel,arms:c=>({...c.st}),loyal:c=>[c.uni,c.rsv,c.exh],calm:()=>G.alarm};
const BACK={cash:(c,v)=>c.cash=v,mand:(c,v)=>{c.pp=v[0];c.xp=v[1]},men:(c,v)=>c.men=v,fuel:(c,v)=>c.fuel=v,arms:(c,v)=>{for(const k in STOCK)c.st[k]=v[k]||0},loyal:(c,v)=>{[c.uni,c.rsv,c.exh]=v},calm:()=>{}};
function setCheat(k,on){const c=G.C[G.me],t=G.cht=G.cht||{was:{}};if(!CHEATS[k]||!!t[k]===!!on)return;
  if(on){if(KEEP[k])t.was[k]=KEEP[k](c);t[k]=1}else{delete t[k];if(k in t.was){BACK[k](c,t.was[k]);delete t.was[k]}}
  topUp();UI.dirty('ui')}

const _cTick=tick;tick=()=>{const t=G.cht;if(!t)return _cTick();refs();topUp();
  const c=G.C[G.me],air=t.god&&{fgt:c.st.fgt,stk:c.st.stk,uav:c.st.uav},hold=t.infra?mine(c).filter(p=>G.P.own[p]===c.i).map(p=>[p,SAFE.map(k=>G.P[k][p])]):[];
  _cTick();
  for(const[p,v]of hold)SAFE.forEach((k,i)=>{if(G.P[k][p]<v[i])G.P[k][p]=v[i]});
  if(air)for(const k of['fgt','stk'])c.st[k]=Math.max(c.st[k],air[k]);
  topUp()};
const _cEco=ecoDay;ecoDay=c=>{_cEco(c);if(cheat('arms',c.i)&&c.exp['Air force']){const v=c.exp['Air force'];c.exp['Air force']=0;c.net+=v;c.cash+=v/30}};

// one-tap help. Each returns what happened.
const GIFTS={
  army:['Elite army','Five armoured and five mechanised divisions, ready now',c=>{const t=c.tpl.reduce((b,x,i)=>(x.b.arm||0)>(c.tpl[b].b.arm||0)?i:b,0),m=c.tpl.reduce((b,x,i)=>(x.b.mec||0)>(c.tpl[b].b.mec||0)?i:b,0);for(let i=0;i<10;i++){const d=addDiv(c,i%2?t:m,c.cap,{str:1,org:1,xp:.6});d.m=1}refs();UI.dirty('units');return`Ten divisions stand ready at ${NAME[c.cap]}`}],
  navy:['New fleet','Two carriers, twelve escorts and six submarines',c=>{if(!mine(c).some(p=>SADJ[p].length))return'You have no coast';for(const[k,n]of[['car',2],['esc',12],['sub',6]]){const s=c.st[k]||0;launch(c,k,n);c.st[k]=s}refs();UI.dirty('units');return'A new fleet joins the navy'}],
  land:['Modern homeland','Top infrastructure, power, air defence and supply in every region',c=>{for(const p of mine(c))if(G.P.own[p]===c.i){G.P.infra[p]=8;G.P.pow[p]=G.P.aa[p]=G.P.air[p]=5;G.P.fort[p]=Math.max(G.P.fort[p],5);G.P.hub[p]=1}supplyLv();return'Every region is fully built up'}],
  tech:['Every technology','Learn all research at once',c=>{for(const t of TECH)c.tech[t.id]=1;c.res=[];c.calc=1;return'Your scientists know it all'}],
  win:['Win your wars','Every enemy surrenders, strongest last',c=>{const l=[...EN[c.i]].map(i=>G.C[i]).filter(e=>!e.dead&&!e.pend).sort((a,b)=>power(a)-power(b));if(!l.length)return'You are not at war';for(const e of l)if(isEn(c.i,e.i)){(G.cht=G.cht||{was:{}}).win=e.i;capitulate(e,c.i)}delete G.cht.win;refs();return'Your enemies lay down their arms'}]};
