import json,math,subprocess,random,base64
import numpy as np, cv2
from scipy import ndimage as nd
random.seed(7);np.random.seed(7)
W,H=4096,1856;K=W/(2*math.pi);LT=78.
mil=lambda la:1.25*math.log(math.tan(math.pi/4+.4*math.radians(la)))
Y0=mil(LT)*K
def P(lo,la):
    la=max(min(la,84),-84);return ((lo+180)/360*W,Y0-mil(la)*K)
def inv(x,y):
    return x/W*360-180, math.degrees(2.5*(math.atan(math.exp((Y0-y)/K/1.25))-math.pi/4)) if 0 else math.degrees((math.atan(math.exp((Y0-y)/K*.8))-math.pi/4)/.4)
D='dl/'
C=json.load(open(D+'ne_50m_admin_0_countries.json'))['features']
REMAP={'KOS':'SRB','MNE':'SRB','SDS':'SDN','SOL':'SOM','CYN':'CYP','KAS':'IND','HKG':'CHN','MAC':'CHN','GRL':'DNK','FRO':'DNK','PRI':'USA','NCL':'FRA','PYF':'FRA','FLK':'GBR','ATF':'FRA','ALD':'FIN','SGS':'GBR','VIR':'USA','GUM':'USA','CUW':'NLD','ABW':'NLD','TCA':'GBR','IMN':'GBR'}
DROP=set('IOT ATC SGS ATF CSI ATA VAT SMR MCO LIE AND NRU TUV KIR MHL FSM PLW TON WSM NIU COK ASM BMU CYM AIA VGB MSR SXM MAF BLM SPM WLF PCN SHN IOA HMD NFK JEY GGY MNP ATG DMA GRD KNA LCA VCT BRB SYC STP'.split())
KEEPSMALL={'SGP':(103.82,1.35),'BHR':(50.55,26.05),'MLT':(14.4,35.9),'MUS':(57.55,-20.25),'CPV':(-23.6,15.05),'COM':(43.35,-11.7),'MDV':(73.5,4.2)}
polys=[];info={}
for f in C:
    p=f['properties'];a=p['ADM0_A3']
    if a in DROP: continue
    t=REMAP.get(a,a)
    if a==t: info[t]=dict(name=p['NAME_LONG'],pop=p['POP_EST'],gdp=p['GDP_MD'],cont=p['SUBREGION'])
    g=f['geometry'];g=g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]
    for q in g:
        polys.append((t,np.array([P(*c[:2]) for c in q[0]],np.float64)))
unk=set(t for t,_ in polys)-set(info);print('unknown',unk)
tags=sorted(info);ti={t:i+1 for i,t in enumerate(tags)}
def area(p):x,y=p[:,0],p[:,1];return abs(np.dot(x,np.roll(y,1))-np.dot(y,np.roll(x,1)))/2
polys.sort(key=lambda a:-area(a[1]))
cm=np.zeros((H,W),np.int32)
for t,p in polys:
    if t in unk: continue
    cv2.fillPoly(cm,[np.round(p*16).astype(np.int32)],ti[t],lineType=8,shift=4)
for t,c in KEEPSMALL.items():
    x,y=P(*c);cv2.circle(cm,(int(x),int(y)),4,ti[t],-1)
# Crimea under Ukraine (2000 borders)
x0,y0=map(int,P(32.3,46.2));x1,y1=map(int,P(36.62,44.2));s=cm[y0:y1,x0:x1];s[s==ti['RUS']]=ti['UKR']
# lakes
lake=np.zeros((H,W),np.uint8)
for f in json.load(open(D+'ne_50m_lakes.json'))['features']:
    g=f['geometry'];
    if not g: continue
    if f['properties']['scalerank']>1: continue
    g=g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]
    for q in g: cv2.fillPoly(lake,[np.round(np.array([P(*c[:2]) for c in q[0]])*16).astype(np.int32)],1,shift=4)
L,n=nd.label(lake);sz=np.bincount(L.ravel());lake=(L>0)&(sz[L]>=40)
cm[lake]=0
# drop specks
L=np.zeros_like(cm);k=0
st=np.ones((3,3))
for t in tags:
    m=cm==ti[t]
    if not m.any(): continue
    l,n=nd.label(m,st);sz=np.bincount(l.ravel())
    big=sz[1:].max();mn=10 if big>10 else 1
    m2=m&(sz[l]<mn);cm[m2]=0
water=(cm==0)&~lake
l,n=nd.label(water,st);
# wrap join is irrelevant for size
sz=np.bincount(l.ravel());smallw=water&(sz[l]<400);lake|=smallw;water&=~smallw
# fill tiny lakes (<25px) by neighbours
l,n=nd.label(lake,st);sz=np.bincount(l.ravel());tiny=lake&(sz[l]<25)
idx=nd.distance_transform_edt(cm==0,return_distances=False,return_indices=True)
near=cm[idx[0],idx[1]];cm[tiny]=near[tiny];lake&=~tiny
# elevation etc (NASA)
def reproj(img,w,h,interp=cv2.INTER_AREA):
    ih,iw=img.shape[:2];xs=(np.arange(w)+.5)/w*iw-.5
    ys=np.array([(90-inv(0,(j+.5)/h*H)[1])/180*ih-.5 for j in range(h)])
    mx,my=np.meshgrid(xs.astype(np.float32),ys.astype(np.float32));return cv2.remap(img,mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
I=D+'x-three-globe/package/example/img/'
elev=reproj(cv2.imread(I+'earth-topology.png',0),2048,928)
bm=reproj(cv2.imread(I+'earth-blue-marble.jpg'),W,H)
night=reproj(cv2.cvtColor(cv2.imread(I+'earth-night.jpg'),cv2.COLOR_BGR2GRAY),2048,928)
elevF=cv2.resize(elev,(W,H),interpolation=cv2.INTER_LINEAR)
# cities
cities=[]
for f in json.load(open(D+'ne_10m_populated_places_simple.json'))['features']:
    p=f['properties'];x,y=P(p['longitude'],p['latitude']);x,y=int(x)%W,int(y)
    if not(0<=y<H):continue
    cities.append((p['pop_max'] or 0,p['nameascii'] if 0 else p['name'],x,y,p['adm0cap'],p['adm0_a3']))
cities.sort(key=lambda c:-c[0]-(3e7 if c[4] else 0))
# province spacing
SP={}
for t,s in {'RUS':62,'CAN':95,'DNK':60,'USA':44,'CHN':40,'AUS':62,'BRA':52,'KAZ':48,'MNG':50,'DZA':50,'LBY':46,'MLI':48,'NER':46,'TCD':44,'SDN':42,'SAU':42,'IND':33,'IRN':34,'ARG':44,'MRT':46,'COD':42,'EGY':30,'ZAF':38,'IDN':34,'SWE':36,'NOR':36,'FIN':36,'AGO':40,'NAM':42,'BWA':42,'ETH':36,'MEX':36,'PER':36,'BOL':40,'CHL':36,'VNM':21,'KOR':17,'PRK':17,'ISR':11,'PSX':9,'LBN':10,'KWT':12,'QAT':10,'JPN':21,'TWN':14,'IRQ':21,'SYR':20,'JOR':22,'GEO':18,'ARM':16,'AZE':18,'BEL':18,'NLD':18,'CHE':20,'AFG':26,'PAK':30,'MMR':28,'THA':26,'KHM':20,'LAO':24,'PHL':22,'CUB':24,'SRB':18,'BIH':17,'HRV':17,'SVN':18,'MKD':16,'ALB':18,'NPL':24,'BGD':19,'ISL':40}.items():SP[t]=s
EUR={'Eastern Europe','Western Europe','Southern Europe','Northern Europe'}
def spacing(t):return SP.get(t) or (25 if info[t]['cont'] in EUR else 34)
seeds=[];pxs=np.zeros((H,W),bool)
bycity={}
for c in cities:
    t=cm[c[3],c[2]]
    if not t:
        y,x=c[3],c[2];s=cm[max(0,y-4):y+5,max(0,x-4):x+5]
        yy,xx=np.nonzero(s)
        if len(yy)==0: continue
        k=np.argmin((yy-min(4,y))**2+(xx-min(4,x))**2);y,x=max(0,y-4)+yy[k],max(0,x-4)+xx[k];c=(c[0],c[1],x,y,c[4],c[5]);t=cm[y,x]
    bycity.setdefault(int(t),[]).append(c)
comp=np.zeros((H,W),np.int32);ncomp=0
for t in tags:
    i=ti[t];m=cm==i
    if not m.any(): print('gone',t);continue
    r=spacing(t);l,n=nd.label(m,st);sz=np.bincount(l.ravel())
    mine=[]
    latscale=1
    for c in bycity.get(i,[]):
        rr=r*(.62 if c[0]>2.5e6 or c[4] else .85)
        # polar stretch: widen in arctic
        if c[3]<480 and t in('RUS','CAN','USA','DNK'): rr*=1.35
        if t=='RUS' and c[2]<2740: rr*=.55
        if t=='CHN' and c[2]>3290: rr*=.72
        if t=='USA' and c[2]>1000: rr*=.85
        if c[3]<60 or sz[l[c[3],c[2]]]<14 and not c[4]: continue
        if all((c[2]-s[0])**2+(c[3]-s[1])**2>rr*rr for s in mine): mine.append((c[2],c[3],c[1]))
    # fill gaps
    ys,xs=np.nonzero(m&(np.where(sz[l]>r*r*.25,1,0)>0))
    if len(ys):
        pts=np.stack([xs,ys],1).astype(np.float32);d=np.full(len(pts),1e9,np.float32)
        for s in mine:d=np.minimum(d,(pts[:,0]-s[0])**2+(pts[:,1]-s[1])**2)
        g=1.25*r*(1.15 if t in('RUS','CAN') else 1)
        while True:
            # jittered farthest point
            k=int(np.argmax(d*np.random.uniform(.8,1,len(d))))
            if d[k]<g*g: break
            s=(int(pts[k,0]),int(pts[k,1]),None);mine.append(s);d=np.minimum(d,(pts[:,0]-s[0])**2+(pts[:,1]-s[1])**2)
    if not mine:
        yy,xx=np.nonzero(l==1+int(np.argmax(sz[1:])));k=len(yy)//2;mine=[(int(xx[k]),int(yy[k]),None)]
    for s in mine: seeds.append((s[0],s[1],s[2],i))
print('land provinces',len(seeds))
nz=lambda s,a:cv2.resize(np.random.rand(H//s,W//s).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)*a
gx=cv2.Sobel(elevF.astype(np.float32),cv2.CV_32F,1,0);gy=cv2.Sobel(elevF.astype(np.float32),cv2.CV_32F,0,1);slope=np.hypot(gx,gy)
cost=(.6+nz(8,1.6)+nz(3,.7)+np.clip(slope/10,0,3)).clip(.2,8).astype(np.float32)
reg=cm.copy();reg[water]=5000;reg[lake]=6000
lab=np.zeros((H,W),np.int32)
for k,s in enumerate(seeds): lab[s[1],s[0]]=k+1
NL=len(seeds)
# sea seeds
wd=cv2.distanceTransform(water.astype(np.uint8),cv2.DIST_L2,5)
MAN=[(34.5,43.2),(18,42.6),(5,40),(25,38.3),(19,35),(31,33.5),(38,20.5),(48,12.6),(52,26.5),(59.5,24.5),(19,57.5),(20,62.5),(3,56),(-5.5,49.5),(-4.5,53.8),(51,41),(125,37),(133,39.5),(125,30),(113.5,18.5),(112,12),(103,8.5),(120.5,23),(107.5,20),(97,8),(100.5,4),(110,-4.5),(121,3),(128,-6),(-75,14.5),(-90,25),(-68,16),(-82,20),(-2,45.5),(-12,40),(-8,35.5),(150,52),(88,15),(66,17),(-80,30),(-66,38),(-60,47),(-85,59),(-125,42),(-118,27),(37,72),(0,68),(-22,62),(-87,4.5),(-74,-30),(-40,-40),(13,-2),(40,-18),(130,28),(145,37),(148,-15),(160,-32),(130,-38),(108,-30),(140,-11),(-30,30),(-40,45),(-25,15),(-35,-5),(-20,-25),(10,-38),(60,-30),(75,-5),(90,-25),(50,0),(-155,50),(-170,57),(-150,25),(-140,5),(-110,-20),(170,35),(150,15),(175,5),(175,-25),(-150,-40),(-100,-45),(3,3.5)]
ss=[]
for lo,la in MAN:
    x,y=map(int,P(lo,la));y=min(max(y,0),H-1)
    a=max(0,y-12);b=max(0,x-12);s=water[a:y+13,b:x+13];yy,xx=np.nonzero(s)
    if len(yy)==0: print('miss',lo,la);continue
    k=np.argmin((yy+a-y)**2+(xx+b-x)**2);ss.append((int(xx[k]+b),int(yy[k]+a)))
# each big water comp must have a seed
wl,n=nd.label(water,st);hav={wl[y,x] for x,y in ss};szw=np.bincount(wl.ravel())
for k in range(1,n+1):
    if k not in hav:
        m=wl==k;
        if szw[k]<400: continue
        yy,xx=np.nonzero(m&(wd==wd[m].max()));ss.append((int(xx[0]),int(yy[0])))
ys,xs=np.nonzero(water[::8,::8]);pts=np.stack([xs*8,ys*8],1).astype(np.float32);d=np.full(len(pts),1e9)
def dd(s):
    dx=np.abs(pts[:,0]-s[0]);dx=np.minimum(dx,W-dx);return dx**2+(pts[:,1]-s[1])**2
for s in ss:d=np.minimum(d,dd(s))
while d.max()>190**2:
    k=int(np.argmax(d));s=(int(pts[k,0]),int(pts[k,1]));ss.append(s);d=np.minimum(d,dd(s))
for k,s in enumerate(ss): lab[s[1],s[0]]=NL+k+1
cost[water]=(.8+nz(16,.5))[water]
reg.astype(np.int32).tofile('reg.bin');lab.tofile('lab.bin');cost.tofile('cost.bin')
subprocess.check_call(['./grow',str(W),str(H)]);lab=np.fromfile('lab.bin',np.int32).reshape(H,W)
# orphans (islands): nearest province of same country
for t in tags:
    i=ti[t];m=cm==i;o=m&(lab==0)
    if not o.any(): continue
    ix=nd.distance_transform_edt(~(m&(lab>0)),return_distances=False,return_indices=True);q=lab[ix[0],ix[1]];lab[o]=q[o]
print('sea',len(ss),'unl water',int((water&(lab==0)).sum()))
lake|=water&(lab==0);lab[lake]=0
N=NL+len(ss)
# adjacency
from collections import Counter
A=Counter()
for a,b in((lab,np.roll(lab,-1,1)),(lab[:-1],lab[1:])):
    m=(a!=b)&(a>0)&(b>0);lo=np.minimum(a[m],b[m]);hi=np.maximum(a[m],b[m])
    u,c=np.unique(lo.astype(np.int64)*10000+hi,return_counts=True)
    for k,v in zip(u,c):A[int(k)]+=int(v)
adj=[set() for _ in range(N+1)]
for k,v in A.items():
    a,b=divmod(k,10000);sea=(a>NL)+(b>NL)
    if v>=(2 if sea==0 else 3): adj[a].add(b);adj[b].add(a)
def at(lo,la,sea):
    x,y=P(lo,la);best=None
    for R in(6,20,50):
        y0,x0=max(0,int(y)-R),max(0,int(x)-R);s=lab[y0:int(y)+R,x0:int(x)+R];m=(s>NL) if sea else (s>0)&(s<=NL);yy,xx=np.nonzero(m)
        if len(yy):k=np.argmin((yy+y0-y)**2+(xx+x0-x)**2);return int(s[yy[k],xx[k]])
links=[]
for a,b,s in[((29.5,42),(25.5,39),1),((33,32.3),(34.5,26.5),1),((-80,10.5),(-80,7.5),1),((11,57),(11.5,54.5),1),((14,55),(10.5,57.5),1),((-7,36),(-3.5,36),1),((100,4),(105,2),1),((56.8,25.5),(54,26),1),((43,12),(45,12),1),((12.4,55.7),(13.1,55.6),0),((28.8,41.1),(29.5,40.8),0),((11.5,55.4),(10,55.4),0),((140.4,41.4),(140.8,42),0),((130.6,33.8),(131.2,34.1),0),((104.5,-5.4),(106,-6),0),((15.5,38.1),(15.9,38.3),0),((9.5,56),(12,55.5),0),((133.6,34.2),(133.9,34.7),0),((1.3,51.1),(1.9,50.8),0),((103.8,1.35),(103.7,1.8),0),((50.5,26.1),(50,26.4),0),((32.4,30.3),(33.5,30.3),0)]:
    p,q=at(*a,s),at(*b,s)
    if p and q and p!=q: adj[p].add(q);adj[q].add(p);links.append((p,q)) if not s else 0
    print(a,b,p,q)
# tiny isolated: make every coastal island adj sea at least 1
for p in range(1,NL+1):
    if not adj[p]:
        m=nd.binary_dilation(lab==p,iterations=4);v=lab[m];v=v[(v>0)&(v!=p)]
        for q in np.unique(v):adj[p].add(int(q));adj[int(q)].add(p)
        if not adj[p]:print('isolated',p)
# attributes
ids=np.arange(1,N+1);cnt=nd.sum_labels(np.ones_like(lab),lab,ids)
hsv=cv2.cvtColor(cv2.GaussianBlur(bm,(0,0),3),cv2.COLOR_BGR2HSV)
mE=nd.mean(elevF,lab,ids);mS=nd.mean(cv2.GaussianBlur(slope,(0,0),2),lab,ids);hh=nd.mean(hsv[...,0],lab,ids);sa=nd.mean(hsv[...,1],lab,ids);va=nd.mean(hsv[...,2],lab,ids);nl=nd.mean(cv2.resize(night,(W,H)),lab,ids)
cityin={}
for lst in bycity.values():
    for c in lst: cityin.setdefault(int(lab[c[3],c[2]]),[]).append(c)
marine=[]
for f in json.load(open(D+'ne_50m_geography_marine_polys.json'))['features']:
    g=f['geometry'];g=g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]
    nm=f['properties']['name']
    if nm: marine.append((sum(area(np.array([P(*c[:2]) for c in q[0]])) for q in g),nm,[np.array([P(*c[:2]) for c in q[0]],np.float32) for q in g]))
marine.sort(key=lambda m:m[0])
prov=[];used=Counter()
objs=nd.find_objects(lab)
for p in range(1,N+1):
    sl=objs[p-1];sub=lab[sl]==p;edt=cv2.distanceTransform(np.pad(sub,1).astype(np.uint8),cv2.DIST_L2,5)[1:-1,1:-1]
    yy,xx=np.nonzero(sub);cy,cx=yy.mean(),xx.mean();sc=edt[yy,xx]*2.2-np.hypot(yy-cy,xx-cx)*.6;k=int(np.argmax(sc))
    X,Y=int(xx[k]+sl[1].start),int(yy[k]+sl[0].start)
    nb=sorted(adj[p])
    if p>NL:
        sx,sy=ss[p-NL-1];nm=None
        for _,n_,ps in marine:
            if any(cv2.pointPolygonTest(q,(float(X),float(Y)),False)>=0 for q in ps):nm=n_;break
        nm=(nm or 'Open ocean').title() if (nm or '').isupper() else (nm or 'Open ocean');used[nm]+=1
        prov.append([nm,X,Y,0,0,0,nb,0]);continue
    cs=sorted(cityin.get(p,[]),key=lambda c:-c[0]-(3e7 if c[4] else 0));s=seeds[p-1]
    lat=inv(X,Y)[1];km=cnt[p-1]*(40075/W)**2*math.cos(math.radians(lat))**2
    # terrain 1plains 2forest 3hills 4mountain 5desert 6jungle 7tundra 8urban
    e,sv,hu,sat,val=mE[p-1],mS[p-1],hh[p-1],sa[p-1],va[p-1]
    pop=sum(c[0] for c in cs)
    if e>70 and sv>14 or sv>30: te=4
    elif sv>12: te=3
    elif abs(lat)>64: te=7
    elif val>105 and hu<28 and abs(lat)<48: te=5
    elif abs(lat)<17 and val<75: te=6
    elif val<58: te=2
    else: te=1
    if pop>3.5e6 and km<60000: te=8
    cap=any(c[4] and (REMAP.get(c[5],c[5])==tags[seeds[p-1][3]-1]) for c in cs)
    if cs:c0=cs[0];nm=c0[1];X,Y=(c0[2],c0[3]) if edt[c0[3]-sl[0].start,c0[2]-sl[1].start]>=1 else (X,Y)
    else: nm=None
    prov.append([nm,X,Y,s[3]-1,te,int(pop/1000),nb,int(km/100),1 if cap else 0,round(float(nl[p-1]),1)])
# unnamed
dirs=['East','Southeast','South','Southwest','West','Northwest','North','Northeast']
for p in range(1,NL+1):
    q=prov[p-1]
    if q[0]: continue
    b=min((o for o in prov[:NL] if o[3]==q[3] and o[0] and o is not q and not o[0].startswith('~')),key=lambda o:(o[1]-q[1])**2+(o[2]-q[2])**2,default=None)
    if b:q[0]='~'+dirs[int(round(math.atan2(q[2]-b[2],q[1]-b[1])/(math.pi/4)))%8]+' '+b[0]
    else:q[0]=info[tags[q[3]]]['name']
for q in prov:q[0]=q[0].replace('~','')
c=Counter()
for q in prov[NL:]:
    if used[q[0]]>1:c[q[0]]+=1;q[0]+=' %d'%c[q[0]]
nocap=[t for i,t in enumerate(tags) if not any(q[3]==i and len(q)>8 and q[8] for q in prov[:NL])];print('nocap',nocap)
# RLE
out=bytearray()
def vi(v):
    while v>127:out.append(v&127|128);v>>=7
    out.append(v)
fl=lab.ravel();b=np.flatnonzero(np.diff(fl))+1;st_=np.r_[0,b];ln=np.diff(np.r_[st_,len(fl)]);vals=fl[st_]
prev=0
rec=[]
for v,n_ in zip(vals,ln):
    v=int(v)
    k=rec.index(v) if v in rec else -1
    # move-to-front cache of 12
    if k>=0: vi(int(n_)*16+k+1) if 0 else (out.append(k),vi(int(n_)));rec.pop(k)
    else: out.append(255);vi(v);vi(int(n_))
    rec.insert(0,v);del rec[200:]
import zlib
print('rle',len(out),'z',len(zlib.compress(bytes(out),9)))
open('ids.bin','wb').write(out)
# rivers on colour
riv=np.zeros((H*2,W*2),np.uint8)
for f in json.load(open(D+'ne_50m_rivers_lake_centerlines.json'))['features']:
    g=f['geometry']
    if not g or f['properties']['scalerank']>5: continue
    g=g['coordinates'] if g['type']=='MultiLineString' else [g['coordinates']]
    for q in g: cv2.polylines(riv,[np.round(np.array([P(*c[:2]) for c in q])*32).astype(np.int32)],False,255,2,cv2.LINE_AA,shift=4)
riv=cv2.resize(riv,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)[...,None]/255*.85
riv[(lab==0)|(lab>NL)]=0
bm=(bm*(1-riv)+np.array([120,84,48],np.float32)*riv).astype(np.uint8)
# fill ocean in colour map with neighbouring land colour to avoid blue halos, then flat
wm=((lab==0)|(lab>NL)).astype(np.uint8)
ix=nd.distance_transform_edt(cv2.dilate(wm,np.ones((7,7))),return_distances=False,return_indices=True);f2=bm[ix[0],ix[1]]
sea=cv2.GaussianBlur(f2,(0,0),6);far=cv2.distanceTransform(wm,cv2.DIST_L2,5)>14;f2[wm>0]=sea[wm>0];f2[far]=(90,90,90)
cv2.imwrite('color.jpg',f2,[cv2.IMWRITE_JPEG_QUALITY,78]);
el=elev.copy();cv2.imwrite('elev.jpg',el,[cv2.IMWRITE_JPEG_QUALITY,88])
cv2.imwrite('night.jpg',night,[cv2.IMWRITE_JPEG_QUALITY,70])
json.dump(dict(W=W,H=H,NL=NL,tags=tags,info=[info[t] for t in tags],prov=prov,links=links),open('map.json','w'),ensure_ascii=False,separators=(',',':'),default=lambda o:o.item())
pal=np.random.randint(60,255,(N+1,3),np.uint8);pal[0]=0;pal[NL+1:]//=3
cv2.imwrite('prev.png',pal[lab]);print(N)
