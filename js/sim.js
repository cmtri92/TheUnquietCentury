// ---------- simulation (no DOM) ----------
let G=null,M=null,NL=0,NP=0;const UI={note(){},ask(){},peace(){},war(){},dirty(){},boom(){}};
const clamp=(v,a,b)=>v<a?a:v>b?b:v,DAY=864e5,T0=Date.UTC(2000,0,1);
const dayOf=s=>Math.round((Date.parse(s+'T00:00:00Z')-T0)/DAY),dateOf=d=>new Date(T0+d*DAY),yearOf=d=>dateOf(d).getUTCFullYear();
function rnd(){G.rng=(G.rng*1664525+1013904223)>>>0;let t=G.rng;t^=t>>>15;t=Math.imul(t,2246822519);t^=t>>>13;return (t>>>0)/4294967296}
const pick=a=>a[Math.floor(rnd()*a.length)];
const tagI={};const by=t=>G.C[tagI[t]],alive=t=>tagI[t]!=null&&!G.C[tagI[t]].dead;
const sea=p=>p>=NL;
// cheats (js/cheats.js) only ever help the player's own country
const cheat=(k,c)=>!!(G&&G.cht&&G.cht[k])&&(c==null||c===G.me);
let X,Yp,ADJ,SADJ,LAD,AREA,TE,POP,NAME,KM,COAST,COMP,REGN;
function initMap(m){M=m;NL=m.NL;NP=m.prov.length;X=m.prov.map(p=>p[1]);Yp=m.prov.map(p=>p[2]);NAME=m.prov.map(p=>{const f={'San Marino':['ITA','Rimini'],'Monaco':['FRA','Nice'],'Andorra':['ESP','Lleida'],'Basel':['DEU','Freiburg'],'Vaduz':['CHE','Chur'],'Vatican City':['ITA','Rome']}[p[0]];return f&&m.tags[p[3]]!=='CHE'||f&&p[0]==='Vaduz'?f[1]:p[0]});TE=m.prov.map(p=>p[4]);POP=m.prov.map(p=>p[5]);AREA=m.prov.map(p=>p[7]);
ADJ=m.prov.map(p=>p[6].map(q=>q-1));LAD=ADJ.map(a=>a.filter(q=>q<NL));SADJ=ADJ.map(a=>a.filter(q=>q>=NL));COAST=SADJ.map((a,i)=>i<NL&&a.length>0);
const K=m.W/(2*Math.PI),my=la=>1.25*Math.log(Math.tan(Math.PI/4+.4*la*Math.PI/180)),Y0=my(78)*K;
M.lat=y=>(Math.atan(Math.exp((Y0-y)/K*.8))-Math.PI/4)/.4*180/Math.PI;M.lon=x=>x/m.W*360-180;M.xy=(lo,la)=>[(lo+180)/360*m.W,Y0-my(la)*K];
KM=Yp.map(y=>9.784*Math.cos(M.lat(y)*Math.PI/180));
COMP=new Int16Array(NP).fill(-1);let n=0;for(let i=0;i<NL;i++)if(COMP[i]<0){const q=[i];COMP[i]=n;while(q.length)for(const b of LAD[q.pop()])if(COMP[b]<0){COMP[b]=n;q.push(b)}n++}
m.tags.forEach((t,i)=>tagI[t]=i);
REGN=X.map((x,i)=>{const lo=M.lon(x),la=M.lat(Yp[i]);if(lo<-30)return la>12?0:1;if(la<-9&&lo>108||lo>145&&la<5)return 11;if(lo<25&&la>36)return lo<15?2:3;if(la>44&&lo<50)return 3;if(la>40&&lo<45&&lo>25)return 3;if(lo<60&&la>12&&lo>34)return 4;if(la<=36.5&&la>18&&lo<=34)return 5;if(la<=18&&lo<55)return 6;if(la>47||la>36&&lo<74)return 7;if(lo<92&&la<37)return 8;if(la>21.5)return 9;if(lo>=92)return 10;return 8})}
function dist(a,b){let d=Math.abs(X[a]-X[b]);if(d>M.W/2)d=M.W-d;return Math.hypot(d,Yp[a]-Yp[b])*(KM[a]+KM[b])/2}
// --- helpers on state
const bloc=c=>c.bl<0?null:G.BL[c.bl];
function rel(a,b,v){if(!a||!b||a===b)return 0;const k=a.i<b.i?a.i*200+b.i:b.i*200+a.i;if(v!=null)G.rel[k]=clamp((G.rel[k]||0)+v,-100,100);return G.rel[k]||0}
function alarm(v){G.alarm=clamp(G.alarm+v,0,100)}
function addMod(c,m){for(const k in m)c.mod[k]=(c.mod[k]||0)+m[k];c.calc=1}
function tmp(c,m,days){if(!c)return;c.tmp.push([G.day+days,m]);c.calc=1}
function mods(c){if(!c.calc&&c.mx)return c.mx;const x={};const a=m=>{for(const k in m)if(k[0]!=='_')x[k]=(x[k]||0)+m[k]};a(c.mod);for(const t of c.tmp)a(t[1]);for(const t in c.tech)a(TI[t].fx);for(const k of c.adv)a(ADV[k][2]);const e=LAWS.eco[1][c.law.eco];a({arm:e[1],inc:e[2]});const r=LAWS.trd[1][c.law.trd];a({inc:r[1],rsc:r[2]});xMods(c,a);c.calc=0;c.mx=x;return x}
const mod=(c,k)=>mods(c)[k]||0;
const isEn=(a,b)=>EN[a]&&EN[a].has(b);let EN=[];
function rebuildEn(){EN=G.C.map(()=>new Set());for(const w of G.W)for(const a of w.a)for(const d of w.d){EN[a].add(d);EN[d].add(a)}for(const c of G.C)c.war=EN[c.i].size>0}
const sameBl=(a,b)=>G.C[a].bl>=0&&G.C[a].bl===G.C[b].bl;
function coBel(a,b){return G.W.some(w=>w.a.includes(a)&&w.a.includes(b)||w.d.includes(a)&&w.d.includes(b))}
let FRI=null;function friendly(a,b){if(a===b)return true;const k=a*200+b;let v=FRI.get(k);if(v===undefined){const A=G.C[a],B=G.C[b];v=!isEn(a,b)&&(A.over===b||B.over===a||(A.over>=0&&A.over===B.over)||sameBl(a,b)||A.acc.includes(b)||coBel(a,b));FRI.set(k,v)}return v}
function canEnter(c,p){if(sea(p))return true;const o=G.P.ctl[p];return friendly(c,o)||isEn(c,o)}
function touch(){FRI=new Map();rebuildEn();UI.dirty('own')}
function setCtl(p,c){if(G.P.ctl[p]!==c){G.P.ctl[p]=c;UI.dirty('own');G.ownv++}}
function setOwn(p,c){G.P.own[p]=c;setCtl(p,c)}
// --- positions
let AT=[],FAT=[];function index(){AT=Array.from({length:NP},()=>[]);FAT=Array.from({length:NP},()=>[]);for(const d of G.D)AT[d.p].push(d);for(const f of G.F)FAT[f.p].push(f)}
function moveTo(u,p,arr){const a=arr[u.p],i=a.indexOf(u);if(i>=0)a.splice(i,1);u.p=p;arr[p].push(u)}
const enAt=(c,p)=>{for(const d of AT[p])if(isEn(c,d.c))return true;return false};
// --- templates
function tst(t){const b=t.b;let n=0,s={a:0,d:0,org:0,spd:999,men:0,mot:0,aa:0,need:{},n:0,spf:0,kinds:{}};for(const k in b){const q=b[k],e=BT[k];if(!q)continue;n+=q;s.a+=q*e[1];s.d+=q*e[2];s.org+=q*e[3];s.spd=Math.min(s.spd,e[4]);s.men+=q*e[5];s.mot+=q*e[6];s.aa+=q*e[7];for(const x in e[8])s.need[x]=(s.need[x]||0)+q*e[8][x];s.kinds[k]=q}
s.n=n||1;s.org/=s.n;s.mot/=s.n;s.spf=(b.spf||0)/s.n;s.eng=(b.eng||0)/s.n;s.cost=0;for(const x in s.need)s.cost+=s.need[x]*EQ[x][1];s.up=.16+s.cost/5200;return s}
const TS=(c,i)=>{const t=c.tpl[i]||c.tpl[0];return t.s||(Object.defineProperty(t,'s',{value:tst(t),writable:true,enumerable:false,configurable:true}),t.s)};
const tname=(c,d)=>(c.tpl[d.t]||c.tpl[0]).n;
// quality multiplier by battalion mix
function qual(c,s){let v=0,n=0;for(const k in s.kinds){const q=s.kinds[k];v+=q*(k==='arm'||k==='mec'?mod(c,'armr'):k==='art'?mod(c,'art'):k==='aad'?mod(c,'aad'):k==='drn'?mod(c,'drn'):mod(c,'inf'));n+=q}return (1+v/(n||1))*(1+mod(c,'land'))*c.q}
// --- pathfinding
const heapPush=(h,c,v)=>{let k=h.length;h.push(null);while(k){const p=(k-1)>>1;if(h[p][0]<=c)break;h[k]=h[p];k=p}h[k]=[c,v]},heapPop=h=>{const r=h[0],l=h.pop();if(h.length){let k=0;for(;;){let c=2*k+1;if(c>=h.length)break;if(c+1<h.length&&h[c+1][0]<h[c][0])c++;if(h[c][0]>=l[0])break;h[k]=h[c];k=c}h[k]=l}return r};
function path(c,a,b,opt={}){if(a===b)return[];if(!opt.sea&&!canEnter(c,b))return null;const g=new Float32Array(NP).fill(1e9),pr=new Int16Array(NP).fill(-1),h=[];g[a]=0;heapPush(h,0,a);while(h.length){const[f,u]=heapPop(h);if(u===b){const r=[];let x=b;while(x!==a){r.unshift(x);x=pr[x]}return r}if(f>g[u]+dist(u,b)+1)continue;
for(const v of ADJ[u]){if(opt.sea&&!sea(v))continue;if(opt.land&&sea(v))continue;if(v!==b&&!sea(v)&&!canEnter(c,v))continue;let k=dist(u,v)*(sea(v)?(sea(u)?.25:.6):TM[TE[v]]);if(sea(u)&&!sea(v))k+=500;if(sea(v)){if(!sea(u))k+=400;if(SEAP[v]&&seaDom(c,v)>1.5)k*=6}else if(isEn(c,G.P.ctl[v])&&v!==b)k=k*2.5+(AT[v].length?600:0);const n=g[u]+k;if(n<g[v]){g[v]=n;pr[v]=u;heapPush(h,n+dist(v,b)*.25,v)}}}return null}
let SEAP=[];function seaPow(){SEAP=new Array(NP).fill(null);for(const f of G.F){const m=SEAP[f.p]||(SEAP[f.p]={});m[f.c]=(m[f.c]||0)+fpow(f)}}
function seaDom(c,p){const m=SEAP[p];if(!m)return 0;let e=0,o=1;for(const k in m)if(isEn(c,+k))e+=m[k];else if(friendly(c,+k))o+=m[k];return e>4?e/o:0}
const fpow=f=>{const A=f.ad&&(G.C[f.c].cmd||[]).find(x=>x.id===f.ad);const t=A?A.tr:[];return(f.s.sub*2.2*(t.includes('wolf')?1.2:1)+f.s.esc*2.4+f.s.car*15*(t.includes('flat')?1.2:1))*(A?1+.03*A.lv+(t.includes('gun')?.1:0):1)*f.hp*(1+mod(G.C[f.c],'nav'))*G.C[f.c].q};
// --- new game
function newGame(me,o){const s={v:1,day:0,rng:(o.seed||Date.now())>>>0,hist:o.hist!==false,diff:o.diff||1,alarm:8,me,C:[],P:null,D:[],F:[],W:[],BL:[],rel:{},guar:[],log:[],fired:{},nid:1,ownv:0,nato:0};G=s;FRI=new Map();
G.build=(c,k,n)=>{for(let i=0;i<n;i++){const l=mine(c).filter(p=>k!=='yard'||COAST[p]);if(!l.length)return;const p=l.map(p=>[POP[p]*(.3+rnd())/(1+G.P.civ[p]+G.P.mil[p]),p]).sort((a,b)=>b[0]-a[0])[0][1];G.P[k][p]++}};G.resAdd=(c,r,n)=>{const p=c.cap;G.P.res[p*3+r]+=n};G.named=n=>NAME.map((x,i)=>n.includes(x)&&i<NL?i:-1).filter(i=>i>=0);
const z=()=>new Array(NL).fill(0);G.P={own:M.prov.slice(0,NL).map(p=>p[3]),ctl:M.prov.slice(0,NL).map(p=>p[3]),civ:z(),mil:z(),yard:z(),infra:z(),air:z(),fort:z(),aa:z(),dmg:z(),cap:z(),rad:z(),res:new Array(NL*3).fill(0)};
M.tags.forEach((t,i)=>{const inf=M.info[i],x=CDEF[t];let gov=x?x[0]:'D';if(!x)for(const k in GOVX)if(GOVX[k].split(' ').includes(t))gov=k;const pop=inf.pop/1e6*(/Africa/.test(inf.cont)?.62:/Europe/.test(inf.cont)?1:.8),gd=inf.gdp/1000;const d=x||[gov,Math.max(1,Math.round(Math.sqrt(gd)/2.6)),Math.round(Math.sqrt(gd)/9),0,clamp(Math.round(Math.sqrt(pop)*.7),1,6),gd>60?14:0,0,0,gd>90?1:0,0,0,gd>150?1:0,0];
const c={i,tag:t,name:NAMES[t]||inf.name,gov,col:COL[t]||`hsl(${(i*137)%360} ${24+i*7%18}% ${40+i*11%18}%)`,pop,q:.82+d[11]*.1,ql:d[11],agg:d[12],bl:-1,over:-1,acc:[],uni:gov==='D'?.7:gov==='H'?.5:.62,rsv:.25+d[12]*.12,pp:60,cash:d[1]*3,men:0,st:{},lines:[],q_:[],res:[],slots:d[1]>=40?4:d[1]>=12?3:d[1]>=4?2:1,tech:{},ag:null,agd:{},law:{con:d[4]>=20?2:gov==='D'&&d[11]>1?0:1,eco:1,trd:d[11]>1?0:1},adv:[],tpl:TPL0.map(a=>({n:a[0],b:{...a[1]}})),mod:{},tmp:[],calc:1,air:{},war:false,dead:false,cap:-1,lost:0,cas:0,kil:0,just:{},truce:{},exh:0,front:'def',auto:true};
c.men=pop*1000*LAWS.con[1][c.law.con][1]/100;G.C.push(c);c.d0=d;
const pr=[];for(let p=0;p<NL;p++)if(G.P.own[p]===i)pr.push(p);c.cap=pr.find(p=>M.prov[p][8])??pr.slice().sort((a,b)=>POP[b]-POP[a])[0];
pr.forEach(p=>{G.P.infra[p]=clamp(Math.round(1+d[11]*1.3+(POP[p]>1500?1:0)),1,6);G.P.cap[p]=Math.round(3+Math.sqrt(POP[p]/90));if(POP[p]>1500&&d[11]>0)G.P.air[p]=POP[p]>5000?2:1});G.P.air[c.cap]=Math.max(1,G.P.air[c.cap]);
const dst=(k,n,f)=>{const l=pr.filter(f||(()=>1));if(!l.length)return;const w=l.map(p=>Math.pow(POP[p]+60,.7)*(p===c.cap?1.3:1)),S=w.reduce((a,b)=>a+b,0);const r=l.map((p,j)=>[n*w[j]/S,p]);let left=n;r.forEach(x=>{const q=Math.floor(x[0]);G.P[k][x[1]]+=q;left-=q;x[0]-=q});r.sort((a,b)=>b[0]-a[0]);for(let j=0;j<left;j++)G.P[k][r[j%r.length][1]]++};
dst('civ',d[1]);dst('mil',d[2]);dst('yard',d[3],p=>COAST[p]);pr.forEach(p=>G.P.cap[p]=Math.max(G.P.cap[p],G.P.civ[p]+G.P.mil[p]+G.P.yard[p]+2));
[OIL,STEEL,CHIP].forEach((T,r)=>{let n=T[t]||(r===1?d[1]*.3|0:0);if(!n)return;const l=r===2?pr.slice().sort((a,b)=>POP[b]-POP[a]).slice(0,4):pr.slice().sort((a,b)=>((a*7919+r*31)%97)-((b*7919+r*31)%97)).slice(0,6);const w=Math.ceil(n/l.length);for(const p of l){const q=Math.min(w,n);G.P.res[p*3+r]+=q;n-=q}});
for(const k of EQK)c.st[k]=0;c.st.fgt=d[5];c.st.stk=d[6];c.st.nuk=d[10];if(d[10]){c.tech.nuc0=c.tech.nuc1=c.tech.nuc2=1}if(d[11]>=3){c.tech.inf0=c.tech.air0=1;c.tech.ele0=1}if(d[11]>=3&&d[4]>6)c.tech.fir2=1;if(t==='RUS'||t==='USA'){c.st.msl=60;c.tech.fir2=1}
c.home=pr});
for(const[a,b]of RIVALS)if(tagI[a]!=null&&tagI[b]!=null)rel(by(a),by(b),-55);for(const[a,b]of FRIENDS)rel(by(a),by(b),55);
BLOCS0.forEach((b,i)=>{const m=b[2].split(' ').map(t=>tagI[t]);G.BL.push({i,n:b[0],col:b[1],lead:m[0],m});m.forEach(j=>{G.C[j].bl=i;m.forEach(k=>k>j&&rel(G.C[j],G.C[k],30))})});
for(const x of GUAR0){const[a,b]=x.split('>');G.guar.push([tagI[a],tagI[b]])}
for(const h of['JPN','KOR','KWT','SAU'])by('USA').acc.push(tagI[h]);
rebuildEn();index();
G.C.forEach(c=>{const d=c.d0;delete c.d0;const n=d[4],rich=d[11];const mix=rich>=3?[.15,.45,.3,.1]:rich===2?[.45,.3,.2,.05]:rich===1?[.66,.16,.14,.04]:[.75,.08,.07,0];
// border-aware garrisons
const bord=c.home.filter(p=>LAD[p].some(q=>G.P.own[q]!==c.i)).sort((a,b)=>bw(b)-bw(a));function bw(p){let w=0;for(const q of LAD[p]){const o=G.P.own[q];if(o!==c.i)w=Math.max(w,30-rel(c,G.C[o]))}return w+POP[p]/4000}
for(let j=0;j<n;j++){const f=(j+.5)/n;let t=f<mix[0]?0:f<mix[0]+mix[1]?1:f<mix[0]+mix[1]+mix[2]?2:f<mix[0]+mix[1]+mix[2]+mix[3]?3:4;if(rich===0&&t===0&&j%2)t=4;let p=j%3===0||!bord.length?(j===0?c.cap:c.home.slice().sort((a,b)=>POP[b]-POP[a])[j%Math.min(c.home.length,6)]):bord[(j*2)%Math.min(bord.length,Math.max(3,n))%bord.length];
if(c.tag==='USA'){const ov={2:'DEU',3:'DEU',5:'KOR',6:'JPN',8:'KWT',9:'ITA'}[j];if(ov)p=by(ov).cap}addDiv(c,t,p,{xp:rich*.12,org:1,str:c.ql===0?.8:.95})}
for(const k in c.st)if(!c.st[k]){const L={kit:150,ifv:2,tank:2,art:2.4,sam:.6,uav:0}[k];if(L)c.st[k]=Math.round(L*n*(1+rich*.4)*(k==='kit'?1:1))}
const nf=d[9]?Math.min(5,d[9]):d[7]+d[8]>0?(d[7]+d[8]>24?2:1):0;if(nf){const z=[...new Set(c.home.flatMap(p=>SADJ[p]))];const cz=SADJ[c.cap].length?SADJ[c.cap][0]:z[0];if(z.length)for(let j=0;j<nf;j++){const sp=(v)=>Math.floor(v/nf)+(j<v%nf?1:0);G.F.push({id:G.nid++,c:c.i,p:j?z[j%z.length]:cz,s:{sub:sp(d[7]),esc:sp(d[8]),car:sp(d[9])},hp:1,path:[],pr:0,m:0,n:`${ord(j+1)} Fleet`})}}
c.lines=defLines(c)});index();touch();seaPow();
for(const c of G.C)if(c.i!==me)for(let r=0;r<c.slots;r++)aiTech(c);
return G}
const ord=n=>n+(n%100>10&&n%100<14?'th':['th','st','nd','rd'][n%10]||'th');
function addDiv(c,t,p,o={}){const s=TS(c,t);c.dn=(c.dn||0)+1;const d={id:G.nid++,c:c.i,t,p,org:s.org*(o.org||0),str:o.str??.15,xp:o.xp||0,path:[],pr:0,m:1,dug:0,tr:o.tr||0,n:`${ord(c.dn)} ${['Infantry','Mechanised','Armoured','Rapid Reaction','Militia'][t]||c.tpl[t].n}`};G.D.push(d);if(AT.length)AT[p].push(d);return d}
const mine=c=>{if(c._ov!==G.ownv){const l=G.C.map(()=>[]);for(let p=0;p<NL;p++)l[G.P.ctl[p]].push(p);G.C.forEach((x,i)=>{Object.defineProperty(x,'_m',{value:l[i],writable:true,configurable:true,enumerable:false});Object.defineProperty(x,'_ov',{value:G.ownv,writable:true,configurable:true,enumerable:false})})}return c._m};
const PSUM=(c,k)=>{let s=0;const a=G.P[k],o=G.P.own,d=G.P.dmg;for(const p of mine(c))s+=a[p]*occY(c,p)*(1-d[p]);return s};
function totals(c){const r=[0,0,0];for(const p of mine(c)){const f=occY(c,p)*(1-G.P.dmg[p]);for(let j=0;j<3;j++)r[j]+=G.P.res[p*3+j]*f}const m=1+mod(c,'rsc');return{civ:PSUM(c,'civ'),mil:PSUM(c,'mil'),yard:PSUM(c,'yard'),res:r.map(x=>x*m)}}
function defLines(c){const m=c.ql;const W=m>=2?{kit:3,ifv:2.4,tank:2.4,art:1.6,sam:1,fgt:2.6,stk:1.6}:m===1?{kit:4,ifv:1.6,tank:2,art:2,sam:.6,fgt:1.5,stk:.6}:{kit:5,art:2,tank:1,ifv:.6};const t=totals(c),S=Object.values(W).reduce((a,b)=>a+b,0);let left=Math.floor(t.mil);const l=[];for(const k in W){const n=Math.min(left,Math.round(W[k]/S*t.mil));if(n>0){l.push({k,n,e:.5,pr:0});left-=n}}if(left>0){if(l[0])l[0].n+=left;else l.push({k:'kit',n:left,e:.5,pr:0})}const y=Math.floor(t.yard);if(y>0)l.push({k:m>=2&&y>=20?'car':'esc',n:Math.min(y,y>=20?10:y),e:.5,pr:0});if(y>=20)l.push({k:'esc',n:y-10,e:.5,pr:0});return l}
// --- costs/availability
function canMake(c,k){if(k==='uav')return mod(c,'uav')>0;if(k==='msl')return mod(c,'msl')>0;if(k==='nuk')return mod(c,'nuk')>0;return true}
const BUILD={civ:['Civil industry',9000],mil:['Arms plant',6800],yard:['Shipyard',6000],infra:['Infrastructure',3200],air:['Air base',1600],fort:['Fortification',1300],aa:['Air-defence site',1500],well:['Resource extraction',7500],pow:['Power station',5200],hub:['Supply hub',3800]};
function canBuild(c,k,p){if(G.P.ctl[p]!==c.i||G.P.own[p]!==c.i)return'Not your territory';const P=G.P,q=c.q_.filter(x=>x.p===p);if(k==='civ'||k==='mil'||k==='yard'){if(k==='yard'&&!COAST[p])return'Needs a coast';if(P.civ[p]+P.mil[p]+P.yard[p]+q.filter(x=>'civ mil yard'.includes(x.k)).length>=P.cap[p]+Math.floor((yearOf(G.day)-2000)/4))return'No room left'}else if(k==='well'){if(!P.res[p*3]&&!P.res[p*3+1])return'No oil or steel here'}else if(P[k][p]+q.filter(x=>x.k===k).length>=(k==='infra'?8:k==='fort'?8:k==='hub'?1:5))return'At maximum';return''}
// --- daily economy
function ecoDay(c){const mx=mods(c),T=totals(c);c.T=T;const broke=(c.cash<0?.5:1)*energy(c,T),uf=.55+.45*clamp(c.uni,0,1);
// resources
let need=[0,0,0];let mil=Math.floor(T.mil+.01),yd=Math.floor(T.yard+.01);for(const l of c.lines){const s=SHIP[l.k];let n=s?Math.min(l.n,yd):Math.min(l.n,mil);if(s)yd-=n;else mil-=n;l.w=n;need[1]+=n*EQ[l.k][2];need[2]+=n*EQ[l.k][3]}
c.freeMil=mil;c.freeYard=yd;let mot=0,up=0;for(const d of c._d||[]){const s=TS(c,d.t);mot+=s.mot*s.n*.09;up+=s.up*d.str*(c.war?1.35:1)}need[0]=mot*(c.war?1.6:1)+(c.st.fgt+c.st.stk)*.006*(c.war?2:1);let sh=0;for(const f of c._f||[])sh+=f.s.sub*.14+f.s.esc*.14+f.s.car*1.3;need[0]+=sh*.12;c.need=need;
const blk=c.block||0;let imp=0,exp=0;c.sh=[1,1,1];for(let r=0;r<3;r++){const df=need[r]-T.res[r];if(df>0){const ok=c.cash>0?1-blk*.8-(c.sanc||0)*.12:0;imp+=df*Math.max(0,ok)*[.16,.06,.22][r];c.sh[r]=(T.res[r]+df*Math.max(.15,ok))/need[r]}else exp+=-df*[.11,.03,.16][r]}
const fl=fuelDay(c,T,need[0]);c.sh[0]=Math.min(1,Math.max(c.sh[0],fl*.9))*(fl<1?fl:1);c.sh[0]=clamp(Math.max(c.sh[0],fl),.2,1);if(cheat('fuel',c.i)){c.sh[0]=1;c.fuel=c.fcap}if(cheat('mat',c.i))c.sh[1]=c.sh[2]=1;
// cash
const tw=c.war?.94:1;c.inc=T.civ*1.14*(1+(mx.inc||0))*uf*tw*(1-blk*.35)*(1-Math.min(.3,(c.sanc||0)*.04))+exp*(1-blk);let pl=0;for(const l of c.lines)pl+=l.w*(SHIP[l.k]?.5:.42);const conN=Math.min(Math.floor(T.civ*.5),c.q_.length*15);c.con=conN;const uk=c.uk??1;c.exp={Army:(1+(mx.upk||0))*up*(c.ql>1?1.25:c.ql===1?.5:.32),Navy:sh*.8,'Air force':(c.st.fgt+c.st.stk)*.0055*(c.ql>1?1.2:.8),'Arms output':pl*(c.ql>1?.9:c.ql===1?.5:.36),Building:conN*.55,Imports:imp,Research:c.res.length*(.15+T.civ*.012)};if(uk<1)for(const k in c.exp)if(k!=='Building')c.exp[k]*=uk;let ex=0;for(const k in c.exp)ex+=c.exp[k];if(c.uk==null){const b=ex-c.exp.Building;c.uk=b>c.inc*.84?clamp(c.inc*.84/b,.2,1):1}if(c.over>=0){const o=G.C[c.over];o.cash+=c.inc*.12/30;c.inc*=.88}c.net=c.inc-ex;c.cash+=c.net/30;if(c.cash<-c.inc*6)c.cash=-c.inc*6;
// production
const am=(1+(mx.arm||0))*broke*uf*(c.i===G.me?1:G.diff);for(const l of c.lines){if(!canMake(c,l.k)){l.pr=0;continue}const e=EQ[l.k];l.e=Math.min(1+(mx.ind||0),l.e+(l.w?.0022:0));const rs=Math.min(e[2]?c.sh[1]:1,e[3]?c.sh[2]:1);l.r=rs;l.pr+=l.w*4.4*l.e*am*(.3+.7*rs)*(l.k==='uav'?1+(mx.upr||0):1)*(SHIP[l.k]?1.15:1);const ec=e[1]*desCost(c,l.k);const q=Math.floor(l.pr/ec);if(q>0){l.pr-=q*ec;c.st[l.k]+=q;if(SHIP[l.k])launch(c,l.k,q)}}
// building
let cp=cheat('build',c.i)?15:conN;const cs=(1+(mx.con||0))*broke*5*(c.i===G.me?1:G.diff);for(let j=0;j<c.q_.length&&cp>0;j++){const b=c.q_[j],n=Math.min(15,cp);cp-=n;b.pr+=n*cs*(1+.06*G.P.infra[b.p]);if(cheat('build',c.i)){b.pr=BUILD[b.k][1];cp+=n}if(b.pr>=BUILD[b.k][1]){if(G.P.ctl[b.p]===c.i){if(b.k==='well'){const r=G.P.res[b.p*3]?0:1;G.P.res[b.p*3+r]+=3}else G.P[b.k][b.p]++}c.q_.splice(j--,1);if(c.i===G.me){UI.note('build',`${BUILD[b.k][0]} finished in ${NAME[b.p]}`,b.p);UI.dirty('ui')}}}
for(const p of mine(c))if(G.P.dmg[p]>0)G.P.dmg[p]=Math.max(0,G.P.dmg[p]-.004);
// research
for(let j=0;j<c.res.length;j++){const r=c.res[j],t=TI[r.id];r.pr+=cheat('res',c.i)?t.c:(1+(mx.res||0))*techSpeed(t)*broke;if(r.pr>=t.c){c.tech[r.id]=1;c.calc=1;c.res.splice(j--,1);if(c.i===G.me)UI.note('tech',`Research complete: ${t.n}`,-1,'research')}}
// agenda
if(c.ag){const a=agById(c,c.ag.id);c.ag.pr+=cheat('res',c.i)?a[5]:1;if(c.ag.pr>=a[5]){c.agd[a[0]]=1;agFx(c,a[6]);c.ag=null;if(c.i===G.me)UI.note('agenda',`Programme complete: ${a[1]}`,-1,'agenda')}}
// politics
c.pp=Math.min(999,c.pp+.55+.35*c.uni+(mx.pol||0));const ut=clamp((c.gov==='D'?.68:c.gov==='H'?.5:.6)+(mx.uni||0)-(c.war?.08:0)-c.exh*.4-(c.cash<0?.12:0)-[0,0,.02,.08,.16][c.law.con]-[0,0,.02,.06][c.law.eco],.05,1);c.uni+=clamp(ut-c.uni,-.0025,.0025);const rt=clamp(.25+c.agg*.12+(mx.rsv||0)+G.alarm*.003+(c.def?.35:0)-c.exh*.3,.05,1);c.rsv+=clamp(rt-c.rsv,-.003,.003);c.exh=Math.max(0,c.exh+(c.war?.00012:-.0012));
// manpower
const cap=c.pop*10*LAWS.con[1][c.law.con][1]*(homeFrac(c))*(1+(mx.mpw||0));const inuse=(c._men||0);const tgt=Math.max(0,cap-inuse*.6);c.men+=clamp((tgt-c.men)*.004,-5,c.pop*.02+1);
xDay(c);if(c.tmp.length&&c.tmp.some(t=>t[0]<=G.day)){c.tmp=c.tmp.filter(t=>t[0]>G.day);c.calc=1}}
TECH.forEach((t,i)=>t.c=110+35*(+t.id.slice(3))+(t.b==='nuc'?120:0));
function techSpeed(t){const d=t.y-yearOf(G.day);return d>0?1/(1+d*.55):1.0+Math.min(.5,-d*.05)}
const homeFrac=c=>{let a=0,b=0;for(const p of c.home){const w=POP[p]+50;b+=w;if(G.P.ctl[p]===c.i)a+=w}return b?a/b:0};
function agList(c){const n=NATAG[c.tag];let e=[];if(n)e=n[1].map((x,i)=>['n'+i,x[0],13,i,i?['n'+(i-1)]:[],70,x[1],x[2]]);return AGENDA.concat(e)}
const agById=(c,id)=>agList(c).find(a=>a[0]===id);
function agFx(c,f){addMod(c,Object.fromEntries(Object.entries(f).filter(([k])=>k[0]!=='_')));for(const k in f){const v=f[k];if(k==='_civ'||k==='_mil'||k==='_yard')G.build(c,k.slice(1),v);else if(k==='_infra'){mine(c).filter(p=>G.P.own[p]===c.i).sort((a,b)=>POP[b]-POP[a]).slice(0,v).forEach(p=>G.P.infra[p]=Math.min(8,G.P.infra[p]+1))}else if(k==='_cash')c.cash+=v;else if(k==='_slot')c.slots++;else if(k==='_fgt')c.st.fgt+=v;else if(k==='_msl'){c.st.msl+=v;c.tech.fir2=1}else if(k==='_oil')G.resAdd(c,0,v);else if(k==='_chip')G.resAdd(c,2,v);else if(k==='_car')launch(c,'car',v);else if(k==='_nuc'){c.tech.nuc0=c.tech.nuc1=1}else if(k==='_claim')c.mod.clm=(c.mod.clm||0)+.4;else if(k==='_rel')neigh(c).forEach(o=>rel(c,o,v))}c.calc=1}
const neigh=c=>{const s=new Set();for(const p of mine(c))for(const q of LAD[p]){const o=G.P.ctl[q];if(o!==c.i)s.add(o)}return[...s].map(i=>G.C[i])};
function launch(c,k,n){c.st[k]=0;let f=G.F.find(f=>f.c===c.i);if(!f){const z=SADJ[c.cap]?.[0]??mine(c).flatMap(p=>SADJ[p])[0];if(z==null)return;f={id:G.nid++,c:c.i,p:z,s:{sub:0,esc:0,car:0},hp:1,path:[],pr:0,m:0,n:'1st Fleet'};G.F.push(f);FAT[z].push(f)}f.s[k]+=n;if(c.i===G.me)UI.note('ship',`${EQ[k][0]} joins the ${f.n}`,f.p)}
function recruit(c,t,p){const s=TS(c,t);if(c.men<s.men)return'Not enough reserves';c.men-=s.men;const d=addDiv(c,t,p??c.cap,{tr:40});UI.dirty('units');return d}
function disband(d){const c=G.C[d.c],s=TS(c,d.t);for(const k in s.need)c.st[k]+=Math.round(s.need[k]*d.str*.8);c.men+=s.men*d.str;kill(d,1)}
function kill(d,sure){if(!sure&&cheat('god',d.c))return;d.gone=1;const a=AT[d.p],i=a.indexOf(d);if(i>=0)a.splice(i,1)}
// --- war & diplomacy
const warOf=(a,b)=>G.W.find(w=>w.a.includes(a)&&w.d.includes(b)||w.a.includes(b)&&w.d.includes(a));
function declare(g,a,b,goal='Conquest',help=[]){if(a.i===b.i||isEn(a.i,b.i)||a.dead||b.dead)return;if(a.over>=0)a.over=-1;if(b.over===a.i)b.over=-1;const nx=(G.nap||[]).findIndex(n=>n[0]===Math.min(a.i,b.i)&&n[1]===Math.max(a.i,b.i));if(nx>=0){G.nap.splice(nx,1);a.uni-=.08;alarm(3)}const w={id:G.nid++,n:`${a.name}–${b.name} War`,goal,a:[a.i],d:[b.i],s:G.day,la:a.i,ld:b.i,ca:0,cd:0,last:G.day};if(sameBl(a.i,b.i))leaveBloc(a);G.W.push(w);b.def=1;rel(a,b,-100);a.acc=a.acc.filter(x=>x!==b.i);b.acc=b.acc.filter(x=>x!==a.i);delete a.just[b.i];
const join=(i,s)=>{const c=G.C[i];if(c.dead||w.a.includes(i)||w.d.includes(i))return;if(i===G.me){UI.ask({t:'Call to arms',x:`${(s==='d'?b:a).name} calls on you to join the ${w.n}.`,o:[['Honour the call',()=>joinWar(w,i,s)],['Refuse (−50 mandate, relations suffer)',()=>{c.pp-=50;rel(c,s==='d'?b:a,-50)}]]});return}joinWar(w,i,s)};
for(const t of help)if(alive(t)&&tagI[t]!==G.me&&!isEn(tagI[t],a.i))join(tagI[t],'a');
for(const c of G.C){if(c.dead||c===a||c===b)continue;if(c.over===b.i||b.over===c.i)join(c.i,'d');else if(c.over===a.i)join(c.i,'a');else if(sameBl(c.i,b.i))join(c.i,'d')}
for(const[x,y]of G.guar)if(y===b.i&&x!==a.i&&!sameBl(x,a.i)){const c=G.C[x];if(x===G.me||rnd()<.85)join(x,'d')}
alarm(3+Math.min(6,(a.T?.civ||5)/12));for(const c of G.C)if(c.gov==='D'&&goal!=='Intervention'&&goal!=='Regime change')rel(c,a,-12);touch();log(`${a.name} declares war on ${b.name}`,'war',b.cap);UI.war(a,b,w);return w}
function joinWar(w,i,s){if(w.a.includes(i)||w.d.includes(i)||G.C[i].dead)return;const o=s==='a'?w.d:w.a;if(o.some(x=>sameBl(x,i))){return}w[s].push(i);for(const x of o)rel(G.C[i],G.C[x],-60);for(const p of G.C)if(p.over===i&&!w.a.includes(p.i)&&!w.d.includes(p.i))w[s].push(p.i);touch();log(`${G.C[i].name} joins the ${w.n}`,'war',G.C[i].cap)}
function log(t,k,p){G.log.unshift([G.day,t,k,p??-1]);if(G.log.length>160)G.log.length=160;UI.note(k,t,p??-1,null,true)}
function leaveWar(w,i){w.a=w.a.filter(x=>x!==i);w.d=w.d.filter(x=>x!==i);if(!w.a.length||!w.d.length)endWar(w)}
function endWar(w){G.W=G.W.filter(x=>x!==w);touch();log(`The ${w.n} is over`,'peace');cleanup()}
function cleanup(){// return foreign troops, restore control of neutral land
for(let p=0;p<NL;p++){const o=G.P.own[p],t=G.P.ctl[p];if(o!==t&&!isEn(o,t))setCtl(p,o)}FRI=new Map();
for(const c of G.C){if(!EN[c.i].size){c.def=0;c.mil_=0;if(c.i!==G.me)for(const d of G.D)if(d.c===c.i&&d.mi&&!d.gone){c.men+=TS(c,d.t).men*d.str*.8;kill(d)}}}
for(const d of G.D){if(d.gone)continue;if(sea(d.p)?!G.C[d.c].war&&!d.path.length:!canEnter(d.c,d.p)){const c=G.C[d.c];if(c.dead){kill(d,1);continue}moveTo(d,G.P.ctl[c.cap]===c.i?c.cap:(mine(c)[0]??d.p),AT);d.path=[];d.pr=0}}G.D=G.D.filter(d=>!d.gone);UI.dirty('units')}
function truce(a,b){a.truce[b.i]=b.truce[a.i]=G.day+1100}
function vpOf(p){return 1+Math.sqrt(POP[p]/300)+(G.P.civ[p]+G.P.mil[p])*.5}
function lossFrac(c){let a=0,b=0;for(const p of c.home){const v=vpOf(p)*(p===c.cap?3:1);b+=v;if(isEn(c.i,G.P.ctl[p]))a+=v}return b?a/b:0}
function capitulate(c,win){const ws=G.W.filter(w=>w.a.includes(c.i)||w.d.includes(c.i));const occ={};for(const p of c.home){const t=G.P.ctl[p];if(isEn(c.i,t))occ[t]=(occ[t]||0)+vpOf(p)}let v=win??+Object.entries(occ).sort((a,b)=>b[1]-a[1])[0]?.[0];if(isNaN(v))return;if(isEn(G.me,c.i)&&(occ[G.me]||0)>=.35*occ[v])v=G.me;const V=G.C[v];log(`${c.name} capitulates`,'cap',c.cap);for(const d of G.D)if(d.c===c.i)kill(d,1);G.D=G.D.filter(d=>!d.gone);for(const f of G.F)if(f.c===c.i)f.hp=0;
G.F=G.F.filter(f=>f.hp>0);index();c.st.fgt=c.st.fgt*.2|0;c.st.stk=c.st.stk*.2|0;const w=ws.find(w=>w.a.includes(v)||w.d.includes(v))||ws[0];
V.won=(V.won||0)+1;if(v===G.me&&c.i!==G.me){c.pend=1;UI.peace(c,w);return}let k;if(w.goal==='Regime change'||w.goal==='Intervention')k='regime';else if(w.goal==='Border war')k='border';else if(V.gov==='D')k='regime';else if(w.goal==='Invasion'||V.agg>=3)k=rnd()<.5?'annex':'puppet';else k=rnd()<.5?'puppet':'border';if(w.ld===v&&w.la===c.i)k=V.gov==='D'?'regime':rnd()<.5?'border':'puppet';settle(c,V,k)}
function settle(c,V,k){c.pend=0;if(c.i===G.me&&k!=='annex'){}
const isHome=p=>G.P.own[p]===c.i;if(k==='annex'){for(let p=0;p<NL;p++)if(G.P.own[p]===c.i)setOwn(p,V.i);c.dead=true;log(`${V.name} annexes ${c.name}`,'cap',c.cap);alarm(10)}else if(k==='border'){for(let p=0;p<NL;p++)if(isHome(p)){if(G.P.ctl[p]===V.i&&p!==c.cap&&(LAD[p].some(q=>G.P.own[q]===V.i)||COAST[p]&&!LAD[p].some(q=>G.P.own[q]===V.i)&&rnd()<.3))setOwn(p,V.i);else setCtl(p,c.i)}alarm(4);log(`${c.name} cedes border regions to ${V.name}`,'cap',c.cap)}else{for(let p=0;p<NL;p++)if(isHome(p))setCtl(p,c.i);if(k==='puppet'){c.over=V.i;if(c.bl>=0)leaveBloc(c);c.aut=1;c.lib=0;c.gov=V.gov;alarm(5);log(`${c.name} becomes a client state of ${V.name}`,'cap',c.cap)}else if(k==='white'){log(`${c.name} signs terms with ${V.name}`,'cap',c.cap)}else{c.gov=V.gov==='D'?'D':V.gov;c.uni=.35;rel(c,V,160);if(c.bl>=0&&c.bl!==V.bl)leaveBloc(c);alarm(1);log(`${V.name} installs a new government in ${c.name}`,'cap',c.cap)}}
for(let p=0;p<NL;p++)if(G.P.own[p]!==c.i&&G.P.ctl[p]===c.i)setCtl(p,G.P.own[p]);
for(const w of G.W.slice())if(w.a.includes(c.i)||w.d.includes(c.i)){for(const o of(w.a.includes(c.i)?w.d:w.a))truce(c,G.C[o]);leaveWar(w,c.i)}
c.exh=0;touch();if(!c.dead){c.cap=G.P.own[c.cap]===c.i?c.cap:(mine(c)[0]??c.cap);c.home=c.home.filter(p=>G.P.own[p]===c.i);if(!c.home.length)c.dead=true;else if(c.i!==G.me)addDiv(c,0,c.cap,{str:.6,org:.5})}if(!V.dead)V.home=allOwn(V);cleanup();index();if(c.i===G.me&&c.dead)UI.over()}
const allOwn=c=>{const r=[];for(let p=0;p<NL;p++)if(G.P.own[p]===c.i)r.push(p);return r};
function whitePeace(w,a,b){const A=G.C[a],B=G.C[b];log(`${A.name} and ${B.name} agree a ceasefire`,'peace');truce(A,B);if(a===w.la||a===w.ld||b===w.la||b===w.ld){for(const x of w.a)for(const y of w.d)truce(G.C[x],G.C[y]);endWar(w)}else{leaveWar(w,a);touch();cleanup()}}
function leaveBloc(c){const b=bloc(c);if(!b)return;b.m=b.m.filter(x=>x!==c.i);c.bl=-1;if(b.lead===c.i&&b.m.length)b.lead=b.m[0];FRI=new Map();UI.dirty('ui')}
function joinBloc(c,b,q){if(c.bl>=0)leaveBloc(c);c.bl=b.i;b.m.push(c.i);FRI=new Map();for(const m of b.m)rel(c,G.C[m],15);if(!q)log(`${c.name} joins ${b.n}`,'bloc',c.cap);for(const w of G.W)if(w.d.some(i=>i!==c.i&&G.C[i].bl===b.i)&&!w.a.includes(c.i)&&!w.a.some(x=>sameBl(x,c.i))&&w.d.includes(b.lead)&&c.i!==G.me)joinWar(w,c.i,'d')}
const power=c=>{if(c.dead)return 0;const t=c.T||(c.T=totals(c));let n=0;for(const d of c._d||[])n+=TS(c,d.t).a*d.str/40;return t.civ*1+t.mil*1.6+t.yard+n*1.4*c.q+(c.st.fgt+c.st.stk)*.02+(c._f||[]).reduce((s,f)=>s+fpow(f),0)*.05+Math.min(40,c.st.nuk*1.2)};
// diplomatic actions: returns '' if ok else reason
const DIP={
improve:{n:'Improve relations',c:15,ok:(a,b)=>isEn(a.i,b.i)?'At war':rel(a,b)>=90?'Relations are excellent':'',go:(a,b)=>rel(a,b,18),d:'+18 relations'},
aid:{n:'Send arms aid',c:10,ok:(a,b)=>isEn(a.i,b.i)?'At war':a.st.kit<500?'Needs 500 infantry kit in stock':'',go:(a,b)=>{const f=Math.min(.25,1);for(const k of['kit','art','tank','ifv','sam','uav']){const n=Math.floor(a.st[k]*f);a.st[k]-=n;b.st[k]+=n}rel(a,b,15)},d:'Gives a quarter of your stockpiled land equipment'},
guar:{n:'Guarantee independence',c:30,ok:(a,b)=>isEn(a.i,b.i)?'At war':sameBl(a.i,b.i)?'Already allied':G.guar.some(g=>g[0]===a.i&&g[1]===b.i)?'Already guaranteed':'',go:(a,b)=>{G.guar.push([a.i,b.i]);rel(a,b,15);log(`${a.name} guarantees ${b.name}`,'bloc',b.cap)},d:'You are called in if they are attacked'},
acc:{n:'Ask for transit rights',c:20,ok:(a,b)=>isEn(a.i,b.i)?'At war':friendly(a.i,b.i)?'You already have access':rel(a,b)<25?'Needs relations of 25':'',go:(a,b)=>{a.acc.push(b.i);FRI=new Map()},d:'Your divisions may cross their territory'},
sanc:{n:'Impose sanctions',c:25,ok:(a,b)=>sameBl(a.i,b.i)?'Allied':(b.sb||[]).includes(a.i)?'Already sanctioned':'',go:(a,b)=>{(b.sb=b.sb||[]).push(a.i);b.sanc=b.sb.reduce((s,i)=>s+Math.sqrt((G.C[i].T?.civ||4)/20),0);rel(a,b,-35)},d:'Cuts their income and imports'},
unrest:{n:'Back the opposition',c:60,ok:(a,b)=>sameBl(a.i,b.i)?'Allied':'',go:(a,b)=>{b.uni-=.12;rel(a,b,-20);if(rnd()<.35){rel(a,b,-30);log(`${a.name} is caught meddling in ${b.name}`,'bloc',b.cap)}if(b.uni<.22&&rnd()<.5&&b.i!==G.me){b.gov=a.gov;b.uni=.45;rel(a,b,120);log(`A friendly government takes power in ${b.name}`,'cap',b.cap)}},d:'−12% unity. Below 22% the government may fall'},
invite:{n:'Invite to your bloc',c:40,ok:(a,b)=>a.bl<0?'You are in no bloc':bloc(a).lead!==a.i?'Only the bloc leader can invite':sameBl(a.i,b.i)?'Already a member':b.bl>=0?'Belongs to another bloc':b.over>=0&&b.over!==a.i?'Client of another state':rel(a,b)<60?'Needs relations of 60':isEn(a.i,b.i)?'At war':'',go:(a,b)=>joinBloc(b,bloc(a)),d:'They join your alliance'},
join:{n:'Ask to join their bloc',c:40,ok:(a,b)=>b.bl<0?'They are in no bloc':sameBl(a.i,b.i)?'Already a member':a.over>=0?'You are a client state':rel(a,G.C[bloc(b).lead])<50?`Needs relations of 50 with ${G.C[bloc(b).lead].name}`:bloc(b).m.some(m=>isEn(a.i,m))?'At war with a member':'',go:(a,b)=>joinBloc(a,bloc(b)),d:'Mutual defence with every member'},
just:{n:'Prepare a case for war',c:35,ok:(a,b)=>isEn(a.i,b.i)?'Already at war':sameBl(a.i,b.i)?'Allied':a.just[b.i]?(a.just[b.i]>G.day?`Ready in ${a.just[b.i]-G.day} days`:'Case is ready'):(a.truce[b.i]||0)>G.day?`Truce for ${a.truce[b.i]-G.day} more days`:b.over===a.i?'Your client state':'',go:(a,b)=>{a.just[b.i]=G.day+Math.round(60*(1-(a.mod.clm||0)));rel(a,b,-25);alarm(2);if(b.i===G.me)UI.note('war',`${a.name} is preparing a case for war against you`,a.cap)},d:'Takes about 60 days and raises world alarm'},
war:{n:'Declare war',c:0,ok:(a,b)=>isEn(a.i,b.i)?'Already at war':!a.just[b.i]?'Prepare a case first':a.just[b.i]>G.day?`Case ready in ${a.just[b.i]-G.day} days`:a.gov==='D'&&a.rsv<.35&&G.alarm<30?'Resolve is too low for a democracy (35%)':'',go:(a,b)=>{declare(G,a,b,'Conquest')},d:'Their allies and guarantors will respond'},
call:{n:'Call to arms',c:15,ok:(a,b)=>{const w=G.W.find(w=>(w.a.includes(a.i)||w.d.includes(a.i))&&!w.a.includes(b.i)&&!w.d.includes(b.i));return!w?'No war they could join':!(sameBl(a.i,b.i)||b.over===a.i||rel(a,b)>75)?'Not close enough (relations 75 or alliance)':''},go:(a,b)=>{const w=G.W.find(w=>(w.a.includes(a.i)||w.d.includes(a.i))&&!w.a.includes(b.i)&&!w.d.includes(b.i));joinWar(w,b.i,w.a.includes(a.i)?'a':'d')},d:'They enter your war'},
peace:{n:'Offer a ceasefire',c:0,ok:(a,b)=>{const w=warOf(a.i,b.i);if(!w)return'Not at war';return peaceWill(b,a,w)>0?'':'They refuse for now'},go:(a,b)=>whitePeace(warOf(a.i,b.i),a.i,b.i),d:'Both sides return to their own borders'}};
function peaceWill(b,a,w){const age=G.day-w.s;return age/900+lossFrac(b)*1.6-lossFrac(a)*1.8+b.exh*2-(w.la===b.i?.15:0)-.75+(power(a)>power(b)*1.5?.15:-.1)}
function dip(a,b,k){const D=DIP[k],r=D.ok(a,b);if(r)return r;if(a.pp<D.c)return`Needs ${D.c} mandate`;a.pp-=D.c;D.go(a,b);UI.dirty('ui');return''}
// --- strikes
function missile(c,p,n){if(mod(G.C[G.P.ctl[p]],'shd')&&rnd()<mod(G.C[G.P.ctl[p]],'shd')){n=Math.min(n,c.st.msl);c.st.msl-=n;if(c.i===G.me)UI.note('lost','The salvo was intercepted',p);return''}n=Math.min(n,c.st.msl);if(n<1)return'No missiles in stock';const o=G.P.ctl[p];if(!isEn(c.i,o))return'Not an enemy target';c.st.msl-=n;const V=G.C[o],def=1/(1+G.P.aa[p]*.3+mod(V,'aad'));const hit=n*def*(1+mod(c,'msl')*.5-.5);G.P.dmg[p]=Math.min(.95,G.P.dmg[p]+hit*.035);for(const d of AT[p])if(isEn(c.i,d.c)){d.org*=Math.max(.3,1-hit*.035);d.str=Math.max(.05,d.str-hit*.008)}if(hit>4&&G.P.air[p]){const l=Math.min(V.st.fgt,Math.round(hit*.8));V.st.fgt-=l}UI.boom(p,1);return''}
function nuke(c,p){if(c.st.nuk<1)return'No warheads';const o=G.P.ctl[p];if(!isEn(c.i,o))return'Not an enemy target';c.st.nuk--;if(rnd()<mod(G.C[o],'shd')*.8){log(`A warhead aimed at ${NAME[p]} is intercepted`,'nuke',p);G.C[o].nk=c.i;alarm(25);return''}const V=G.C[o],y=1+mod(c,'nkp');G.P.dmg[p]=.95;G.P.rad[p]=720;for(const k of['civ','mil','yard','infra','air','fort'])G.P[k][p]=Math.floor(G.P[k][p]*(1-.45*y));for(const d of AT[p].slice()){d.str-=.6*y;d.org=0;if(d.str<.1)kill(d)}G.D=G.D.filter(d=>!d.gone);V.uni-=.14;V.exh+=.25;V.nk=c.i;alarm(35);for(const x of G.C)if(x!==c)rel(x,c,-35);log(`Nuclear strike on ${NAME[p]}`,'nuke',p);UI.boom(p,2);UI.dirty('units');return''}
// --- supply
let SUP=null;function supply(){SUP=new Map();for(const c of G.C)if(c.war){const s=new Uint8Array(NL);const q=[];for(const p of mine(c))if(p===c.cap||COAST[p]||G.P.own[p]===c.i&&G.P.civ[p]+G.P.mil[p]>4){s[p]=1;q.push(p)}for(const o of G.C)if(o!==c&&!o.dead&&friendly(c.i,o.i)&&G.P.ctl[o.cap]===o.i){s[o.cap]=1;q.push(o.cap)}while(q.length){for(const n of LAD[q.pop()])if(!s[n]&&friendly(c.i,G.P.ctl[n])){s[n]=1;q.push(n)}}SUP.set(c.i,s);
// blockade
let z=0,b=0;for(const p of SADJ[c.cap].length?mine(c):mine(c))for(const v of SADJ[p]){z++;if(seaDom(c.i,v)>1.4)b++}c.block=z?b/z*Math.min(1,z/6):0}else c.block=0}
const inSup=d=>sea(d.p)||!SUP||!SUP.get(d.c)||SUP.get(d.c)[d.p];
// --- air: allocation per region
let AIRP={};function airDay(){AIRP={};const R=REG.length;for(const c of G.C){if(!c.war||c.dead)continue;const tot=c.st.fgt+c.st.stk;if(c.i!==G.me||c.autoair!==false){c.air={};const w={};for(const d of c._d||[])if(!sea(d.p))w[REGN[d.p]]=(w[REGN[d.p]]||0)+1;const en=new Set([...EN[c.i]]);const hot=new Set();for(const e of en)hot.add(REGN[G.C[e].cap]);let S=0;for(const r in w){if(!hot.has(+r))w[r]*=.15;S+=w[r]}for(const r in w)c.air[r]=w[r]/S}
for(const r in c.air){const base=(c._d||[]).some(d=>!sea(d.p)&&REGN[d.p]==r)||REGN[c.cap]==r||(c._f||[]).some(f=>f.s.car&&ADJ[f.p].some(q=>REGN[q]==r));if(!base)continue;const f=c.st.fgt*c.air[r],s=c.st.stk*c.air[r],m=(1+mod(c,'air'))*c.q*(.4+.6*(c.sh?.[0]??1));(AIRP[r]=AIRP[r]||[]).push([c.i,f*m*({sup:1.2,cas:.9,bmb:.9}[c.airm]||1),s*m*(1+mod(c,'cas'))*({sup:.75,cas:1.3,bmb:.6}[c.airm]||1),f,s])}}
for(const r in AIRP){for(const a of AIRP[r]){let e=0;for(const b of AIRP[r])if(isEn(a[0],b[0]))e+=b[1];let o=0;for(const b of AIRP[r])if(b[0]===a[0]||coBel(a[0],b[0]))o+=b[1];a[5]=e+o>5?(o-e)/(o+e):0;// losses
if(e>0){const c=G.C[a[0]];const k=Math.min(.004,e/(a[1]+1)*.0012);c.st.fgt=Math.max(0,c.st.fgt-a[3]*k*(rnd()*2));c.st.stk=Math.max(0,c.st.stk-a[4]*k*1.2*(rnd()*2))}}}
// strategic bombing
if(G.day%5===0)for(const r in AIRP)for(const a of AIRP[r])if(a[5]>.35&&a[4]>20&&G.C[a[0]].bomb!==false){for(const e of EN[a[0]]){const l=mine(G.C[e]).filter(p=>REGN[p]==r&&G.P.civ[p]+G.P.mil[p]>0);if(l.length){const p=pick(l);G.P.dmg[p]=Math.min(.8,G.P.dmg[p]+Math.min(.3,a[2]*.0011*(1+mod(G.C[a[0]],'bmb'))*({bal:1,sup:.4,cas:.4,bmb:1.8}[G.C[a[0]].airm]||1))/(1+G.P.aa[p]*.4));break}}}}
function airAt(c,p){const l=AIRP[REGN[p]];if(!l)return[0,0];let s=0,sup=0;for(const a of l)if(a[0]===c||coBel(c,a[0])){s+=a[2]*(.5+.5*Math.max(0,a[5]));sup=Math.max(sup,a[5])}return[sup,s]}
// --- land combat & movement
let BAT=new Map();
function landDay(){const atk=new Map();for(const d of G.D){if(d.tr>0){d.tr--;}if(!d.path.length||d.tr>0){continue}const n=d.path[0];if(sea(n))continue;if(enAt(d.c,n)&&!sameBlock(d,n)){(atk.get(n)||atk.set(n,[]).get(n)).push(d)}}
BAT=new Map();const inB=new Set();
for(const[p,A0]of atk){const D0=AT[p].filter(x=>isEn(A0[0].c,x.c));const A=A0.filter(x=>D0.some(y=>isEn(x.c,y.c))&&x.org>2);if(!D0.length||!A.length)continue;const dirs=new Set(A.map(x=>x.p)).size,w=3+2*dirs+mod(G.C[A[0].c],'wid');A.sort((a,b)=>b.org*b.str-a.org*a.str);D0.sort((a,b)=>b.org*b.str-a.org*a.str);const Af=A.slice(0,w),Df=D0.slice(0,w+1);let a=0,ad=0,dd=0,da=0,aa=0,daa=0;
for(const x of Af){const c=G.C[x.c],s=TS(c,x.t),q=qual(c,s)*eff(x,s)*(1+.3*x.xp)*(1-TMOT[TE[p]]*s.mot)*(sea(x.p)?(.4+.45*s.spf):1)*cmdFx(x,s,1,p)*(1+s.eng*.8*(G.P.fort[p]?1:.2))*(G.P.own[x.p]!==x.c&&!sea(x.p)&&isEn(x.c,G.P.own[x.p])?AWAY:1);a+=s.a*q*lerp(TA[TE[p]],1,s.spf*.5);ad+=s.d*q;aa+=s.aa*x.str}
for(const x of Df){const c=G.C[x.c],s=TS(c,x.t),q=qual(c,s)*eff(x,s)*(1+.3*x.xp)*(1+.05*Math.min(6,x.dug/2))*cmdFx(x,s,0,p)*(1+.13*G.P.fort[p]*(1+mod(c,'frt')))*(G.P.own[p]===x.c?HOME*(TE[p]===8?1.2:1)*(p===c.cap?1.25:1):1);dd+=s.d*q;da+=s.a*q;daa+=s.aa*x.str}
if(G.diff!==1){if(Af[0].c===G.me){dd*=.5+G.diff/2}else if(Df[0].c===G.me){a*=.5+G.diff/2}}
const[sa,pa]=airAt(Af[0].c,p),[sd,pd]=airAt(Df[0].c,p);const cas=v=>1+Math.min(.4,v/900);a*=cas(pa/(1+daa/40))*(1+.18*sa);dd*=cas(pd/(1+aa/40))*(1+.18*sd);
const tc=tactic({p,ac:Af[0].c},Af,Df);a*=TAC[tc[0]][1]*TAC[tc[1]][1];dd*=TAC[tc[0]][2]*TAC[tc[1]][2];const r=a/(dd+1);const luck=.8+.4*rnd();const dl=clamp(2.5*Math.pow(r*luck,1.05),.4,12)*Math.min(1.6,Math.max(.6,Af.length/Df.length)),al=clamp(2.5/Math.pow(Math.max(.1,r*luck),.95),.4,12)*Math.min(1.5,Math.max(.6,Df.length/Af.length));
let cdl=0,cal=0;for(const x of Df){x.org-=dl;const l=dl*.0021;x.str-=l;x.xp=Math.min(1,x.xp+.004);loss(x,l);cdl+=l;inB.add(x)}for(const x of Af){x.org-=al;const l=al*.0024;x.str-=l;x.xp=Math.min(1,x.xp+.004);loss(x,l);cal+=l;inB.add(x);x.dug=0}
BAT.set(p,{p,A:Af,D:Df,na:A.length,nd:D0.length,r,ac:Af[0].c,dc:Df[0].c,from:Af[0].p,tc});
for(const x of Af)if(x.org<=3||x.str<.12){x.path=[];x.pr=0;x.rest=5}
for(const x of Df)if(x.org<=2||x.str<.1)retreat(x,p)}
// movement
for(const d of G.D){if(d.gone||d.tr>0)continue;const c=G.C[d.c],s=TS(c,d.t);if(d.path.length){const n=d.path[0];if(!canEnter(d.c,n)){d.path=[];d.pr=0;continue}d._b=inB.has(d)?1:0;if(inB.has(d)&&enAt(d.c,n))continue;if(!sea(n)&&enAt(d.c,n)){continue}d.dug=0;const L=dist(d.p,n);let v=sea(n)&&sea(d.p)?750:sea(n)||sea(d.p)?L/2+40:s.spd*(isEn(d.c,G.P.ctl[n])?PUSH:1)*(.7+.075*G.P.infra[n])/TM[TE[n]]*(s.mot>.3?(.45+.55*(c.sh?.[0]??1)):1);if(!sea(n)){v*=(1+mod(c,'spd'))*(wx(n)===1||wx(n)===2?.72:1)*(cmdOf(c,d)?.tr.includes('mob')?1.15:1);if(friendly(d.c,G.P.ctl[n]))v*=1.7}if(cheat('fast',d.c))v=L;d.pr+=v/L;if(d.pr>=1){d.pr=0;moveTo(d,n,AT);d.path.shift();if(!sea(n))take(d,n)}}
else if(sea(d.p)){const l=ADJ[d.p].filter(q=>!sea(q)&&friendly(d.c,G.P.ctl[q]));if(l.length)d.path=[l[0]];else{const pt=path(d.c,d.p,c.cap);if(pt)d.path=pt}}
// sea losses
if(sea(d.p)){const e=seaDom(d.c,d.p);if(e>.8){const l=Math.min(.2,.03*e);d.str-=l;loss(d,l);if(d.str<.1){kill(d);if(d.c===G.me)UI.note('lost',`${d.n} lost at sea`,d.p)}}}
if(!inB.has(d)){if(!d.path.length)d.dug=Math.min(12,d.dug+.5);if(d.rest)d.rest--;const ok=inSup(d),mo=s.org*(1+mod(c,'org'));if(ok){d.org=Math.min(mo,d.org+supF(d)*(cmdOf(c,d)?.tr.includes('insp')?1.25:1)*(d.path.length?.9:2.4)*(.6+.4*c.uni)*(d.tr>0?.4:1))}else{d.org=Math.min(mo*.4,d.org+.2);d.str-=.004}
if(d.str<1&&(G.day+d.id)%2===0&&ok){let f=.03;for(const k in s.need){const nd=s.need[k]*f;if(c.st[k]<nd)f*=Math.max(0,c.st[k]/nd)}const m=s.men*f;if(c.men<m)f*=Math.max(0,c.men/m);f=Math.min(f,1-d.str);if(f>0){for(const k in s.need)c.st[k]-=s.need[k]*f;c.men-=s.men*f;d.xp=Math.max(0,d.xp-f*.25);d.str+=f}}}else{const ok=inSup(d);if(!ok){d.org-=1;d.str-=.003}}
d.off=!inSup(d);if(d.str<.05)kill(d)}
G.D=G.D.filter(d=>!d.gone)}
const lerp=(a,b,t)=>a+(b-a)*t;
const sameBlock=(d,n)=>false;
const eff=(x,s)=>x.str*(.35+.65*clamp(x.org/s.org,0,1))*(inSup(x)?1:.55)*supF(x);
function loss(x,l){if(cheat('god',x.c)){x.str=1;x.org=TS(G.C[x.c],x.t).org;return}const c=G.C[x.c],m=TS(c,x.t).men*l;c.cas+=m;c._inb=(c._inb||0)+1;c.exh+=m/(c.pop*1000+400)*1.1}
function retreat(x,p){if(cheat('god',x.c))return;const c=G.C[x.c];x.path=[];x.pr=0;let best=null,bv=-1e9;for(const q of LAD[p])if(friendly(x.c,G.P.ctl[q])&&!enAt(x.c,q)){const v=AT[q].length*2-LAD[q].filter(z=>isEn(x.c,G.P.ctl[z])).length*3+(x.org);if(v>bv){bv=v;best=q}}if(best==null||x.str<.1){kill(x);if(x.c===G.me)UI.note('lost',`${x.n} destroyed at ${NAME[p]}`,p);return}x.org=Math.max(1,x.org);moveTo(x,best,AT);x.rest=6}
function take(d,p){const o=G.P.ctl[p];if(!isEn(d.c,o))return;const own=G.P.own[p];let to=d.c;if(own!==d.c&&friendly(d.c,own)&&!isEn(d.c,own)&&!G.C[own].dead)to=own;else if(G.C[d.c].over>=0&&coBel(d.c,G.C[d.c].over))to=d.c;d.rest=Math.max(d.rest||0,G.P.own[p]===to?1:REGROUP);setCtl(p,to);G.P.dmg[p]=Math.min(.6,G.P.dmg[p]+.15);const w=warOf(d.c,o);if(w)w.last=G.day;if(POP[p]>2500||p===G.C[own].cap)if(d.c===G.me||o===G.me||p===G.C[own].cap)log(`${G.C[d.c].name} takes ${NAME[p]}`,'take',p)
const V=G.C[o];if(V.i!==G.me)V.chk=1;else V.chk=1}
// the attacked side calls out militias, again every few months while the heartland is in danger
const HOME=1.5,AWAY=.77,PUSH=.36,REGROUP=8;
function militia(c){if(!c.def||c.dead||(c.mil_||0)>G.day)return;const l=lossFrac(c);const foe=[...EN[c.i]].reduce((s,e)=>s+power(G.C[e]),0);if(foe<power(c)*1.15&&l<.12)return;c.mil_=G.day+60;const pr=c.home.filter(p=>G.P.ctl[p]===c.i&&!enAt(c.i,p));if(!pr.length)return;pr.sort((a,b)=>vpOf(b)-vpOf(a));const t=c.tpl.findIndex(t=>t.n==='Militia');if(t<0)return;const s=TS(c,t);const n=clamp(Math.round(c.home.length*.4+c.rsv*8),3,24);let k=0;const live=G.D.filter(d=>d.c===c.i&&d.mi&&!d.gone).length,room=Math.ceil(c.home.length*.6)+6-live;for(let i=0;i<Math.min(n,room)&&c.men>s.men*.6;i++){c.men-=s.men*.6;const d=addDiv(c,t,pr[i%Math.min(pr.length,6)],{str:.6,org:.8});d.mi=1;k++}if(k){c.st.kit+=k*160;UI.dirty('units');if(c.i===G.me)UI.note('agenda',`${k} militia divisions answer the call`,c.cap)}}
function capCheck(){if(G.day%6===0)for(const c of G.C)if(c.def&&c.war)militia(c);for(const c of G.C)if(c.chk&&!c.dead&&c.war&&!c.pend){c.chk=0;const l=lossFrac(c),cp=isEn(c.i,G.P.ctl[c.cap]);const th=clamp(.56+.38*c.rsv+.15*c.uni-(c.exh*.2)-(cp?.16:0),.25,.92);c.lf=l;c.th=th;if(l>=th||mine(c).filter(p=>G.P.own[p]===c.i).length===0)capitulate(c)}}
// --- navy
function navalDay(){for(const f of G.F){const c=G.C[f.c];if(f.path.length){const n=f.path[0];f.pr+=cheat('fast',f.c)?1:900/Math.max(200,dist(f.p,n));if(f.pr>=1){f.pr=0;moveTo(f,n,FAT);f.path.shift()}}else if(f.hp<1&&(G.day+f.id)%3===0&&ADJ[f.p].some(q=>!sea(q)&&friendly(f.c,G.P.ctl[q])))f.hp=Math.min(1,f.hp+.02)}
seaPow();for(let p=NL;p<NP;p++){const l=FAT[p];if(l.length<2)continue;for(const f of l){let e=0;const en=l.filter(x=>isEn(f.c,x.c));if(!en.length)continue;for(const x of en)e+=fpow(x);const o=fpow(f)+.1;f.dmg=clamp(e/o*.035*(.6+.8*rnd()),.004,.3);f.bat=G.day}}
for(const f of G.F)if(f.dmg&&cheat('god',f.c)){f.dmg=0;f.hp=1}else if(f.dmg){f.hp-=f.dmg;f.dmg=0;if(f.hp<.75){const k=f.hp<.4?.25:.1;const z={sub:0,esc:0,car:0};let sunk=0;for(const t in z){const q=f.s[t]*k,n=Math.floor(q)+(rnd()<q%1?1:0);z[t]=n;f.s[t]-=n;sunk+=n}f.hp=Math.min(1,f.hp+.12);if(sunk&&(f.c===G.me||z.car))log(`${G.C[f.c].name} loses ${sunk} ship${sunk>1?'s':''} in the ${NAME[f.p]}`,'ship',f.p)}if(f.s.sub+f.s.esc+f.s.car<=0||f.hp<=.05)f.gone=1;else if(f.hp<.5&&!f.path.length&&f.c!==G.me){const c=G.C[f.c];const z=SADJ[c.cap][0]??f.p;if(z!==f.p){const pt=path(f.c,f.p,z,{sea:1});if(pt)f.path=pt}}}
const n=G.F.length;G.F=G.F.filter(f=>!f.gone);if(G.F.length!==n){index();UI.dirty('units')}}
