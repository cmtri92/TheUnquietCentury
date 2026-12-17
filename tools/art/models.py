from lib import *
OL=(.17,.19,.10);TAN=(.36,.28,.17);GR=(.30,.34,.37);NV=(.24,.29,.33)
def M():
    return dict(a=mat('arm',OL,.62,.15,.4,scale=3,bump=.06),b=mat('arm2',(.11,.125,.07),.65,.15,.35),t=mat('rub',(.02,.02,.022),.85,0,.3),s=mat('steel',(.28,.29,.30),.35,.9,.25),k=mat('blk',(.025,.027,.03),.5,.4,.2),g=mat('glass',(.02,.05,.07),.05,.6,0),w=mat('wht',(.72,.73,.72),.5,0,.12),o=mat('org',(.85,.17,.04),.5,0,.15),n=mat('navy',NV,.5,.3,.2,scale=2),d=mat('deck',(.10,.11,.12),.8,.1,.3),r=mat('red',(.30,.05,.035),.6,.1,.3),j=mat('jet',(.27,.30,.33),.45,.35,.16,scale=2),y=mat('yel',(.85,.50,.06),.5,0,.15),c=mat('conc',(.40,.39,.37),.9,0,.25,scale=4,bump=.1),br=mat('brick',(.33,.15,.10),.85,0,.3),sk=mat('skin',(.52,.31,.20),.55,0,.08),cl=mat('cloth',(.20,.21,.13),.92,0,.5,scale=11,bump=.2),ve=mat('vest',(.10,.105,.075),.9,0,.4,scale=14,bump=.25),li=mat('lite',(1,.72,.32),.5,0,0,emit=5),rl=mat('rlite',(1,.12,.04),.5,0,0,emit=9),gd=mat('gold',(.95,.58,.14),.25,1,.1),cu=mat('copper',(.75,.33,.14),.3,1,.1),pc=mat('pcb',(.02,.16,.10),.5,.1,.2),bl=mat('blue',(.06,.20,.42),.45,.2,.15),gl=mat('glow',(.25,.85,1),.4,0,0,emit=5),wd=mat('wood',(.26,.15,.07),.75,0,.35,scale=5),tr=mat('tree',(.05,.12,.05),.95,0,.5))
def track(m,y,L=3.6,h=.62,wh=6,z=.38,w=.46):
    prism([(-L/2-.1,z+.02),(-L/2+.2,z-.3),(L/2-.3,z-.3),(L/2+.14,z+.08),(L/2,z+.26),(-L/2,z+.26)],y,w,m['t'],bev=.04)
    for i in range(26):
        x=-L/2+.25+i*(L-.6)/25;box(x,y,z-.31,.07,w+.04,.05,m['k'],bev=.008)
    s=1 if y>0 else -1
    for i in range(wh):cyl(-L/2+.42+i*(L-.95)/(wh-1),y+s*(w/2+.01),z-.06,.22,.1,m['b'],'y',bev=.03);cyl(-L/2+.42+i*(L-.95)/(wh-1),y+s*(w/2+.07),z-.06,.08,.05,m['s'],'y')
def wheel(m,x,y,r=.34,w=.3):
    cyl(x,y,r,r,w,m['t'],'y',bev=.06);s=1 if y>0 else -1;cyl(x,y+s*(w/2),r,r*.55,.06,m['b'],'y',bev=.02);cyl(x,y+s*(w/2+.04),r,r*.2,.05,m['s'],'y')
def tank(m):
    track(m,.82);track(m,-.82)
    prism([(-1.85,.62),(-1.9,.95),(1.15,1.0),(2.0,.72),(1.75,.5),(-1.7,.5)],0,1.3,m['a'],bev=.04)
    for s in(1,-1):
        box(-.1,s*.86,.93,3.5,.56,.07,m['a'],bev=.02)
        for i in range(5):box(-1.35+i*.66,s*1.11,.66,.62,.06,.42,m['a'],bev=.015)
    prism([(-1.0,1.0),(-1.15,1.45),(.35,1.48),(1.0,1.18),(.85,1.0)],0,1.5,m['a'],bev=.06,taper=1)
    for s in(1,-1):box(.25,s*.72,1.22,1.1,.18,.36,m['b'],t=.9,rot=(0,0,s*-9));
    cyl(2.1,0,1.24,.085,2.5,m['b'],'x',bev=.01);cyl(1.75,0,1.24,.13,.4,m['b'],'x');cyl(3.32,0,1.24,.11,.16,m['k'],'x');box(1.0,0,1.24,.3,.5,.3,m['b'])
    cyl(-.35,.38,1.5,.24,.12,m['b']);cyl(-.3,-.36,1.5,.2,.1,m['b']);box(-.25,.38,1.66,.5,.07,.08,m['k']);cyl(.2,.38,1.68,.025,.6,m['k'],'x');box(.35,-.4,1.58,.2,.2,.2,m['b']);box(.455,-.4,1.58,.02,.13,.1,m['g'])
    box(-1.28,0,1.24,.36,1.4,.3,m['k'],bev=.02)
    for i in range(6):box(-1.45,-.6+i*.24,1.24,.06,.03,.34,m['s'],bev=.005)
    for s in(1,-1):
        for i in range(3):cyl(.5-i*.13,s*.86,1.35,.045,.2,m['k'],rot=(s*-50,0,0))
        box(1.72,s*.62,.83,.1,.16,.1,m['li'])
    cyl(-.85,.55,2.1,.012,1.3,m['k']);
    for i in range(5):box(-1.55+i*.1,0,.98,.05,1.1,.05,m['k'],bev=.005)
def ifv(m):
    prism([(-1.9,.5),(-1.95,1.12),(1.0,1.15),(1.95,.82),(1.75,.48)],0,1.6,m['a'],bev=.05)
    for x in(-1.35,-.5,.45,1.3):
        for s in(1,-1):wheel(m,x,s*.86)
    for s in(1,-1):box(-.1,s*.86,.98,3.5,.3,.1,m['a']);box(1.73,s*.6,.84,.1,.18,.1,m['li']);box(-.7,s*.83,.82,.9,.06,.26,m['b'])
    prism([(-.6,1.13),(-.7,1.5),(.4,1.5),(.75,1.2),(.65,1.13)],0,1.0,m['b'],bev=.04);cyl(1.2,0,1.33,.05,1.5,m['k'],'x');cyl(1.95,0,1.33,.07,.12,m['k'],'x')
    for s in(1,-1):box(-.05,s*.62,1.42,.8,.16,.2,m['a']);box(.36,s*.62,1.42,.02,.1,.12,m['k'])
    cyl(-.2,.2,1.56,.2,.1,m['b']);box(.2,-.25,1.6,.2,.2,.2,m['b']);box(.305,-.25,1.6,.02,.13,.1,m['g']);box(1.2,.4,1.14,.2,.35,.07,m['g']);cyl(-1.5,.6,1.9,.012,1.5,m['k'])
def soldier(m,x=0,y=0,yaw=0,pose=0,par=None):
    e=bpy.data.objects.new('e',None);bpy.context.collection.objects.link(e);c,v,k,s=m['cl'],m['ve'],m['k'],m['sk'];p=e
    limb((0,.16,.98),(.1,.2,.54),.125,c,.1,p);limb((.1,.2,.54),(.0,.21,.12),.1,c,.075,p);limb((0,-.14,.98),(-.02,-.18,.54),.125,c,.1,p);limb((-.02,-.18,.54),(-.16,-.2,.12),.1,c,.075,p)
    for a,b in((.06,.21),(-.1,-.2)):box(a,b,.06,.34,.14,.14,k,t=.8,par=p)
    sph(.13,.2,.55,.1,k,(.7,1,1.1),p);sph(.02,-.18,.55,.1,k,(.7,1,1.1),p)
    sph(0,0,1.0,.2,c,(.85,1.15,.8),p);sph(.01,0,1.27,.24,c,(.75,1.05,1.25),p);box(.03,0,1.3,.36,.46,.48,v,t=.92,bev=.07,par=p)
    for i in range(3):box(.23,-.15+i*.15,1.17,.08,.12,.17,v,bev=.02,par=p)
    box(.23,.12,1.42,.06,.12,.1,v,bev=.02,par=p);box(-.26,0,1.32,.2,.36,.46,v,bev=.07,par=p);box(0,0,1.07,.38,.46,.08,k,bev=.02,par=p);box(0,.27,1.0,.14,.09,.2,v,bev=.02,par=p)
    sph(.02,.26,1.46,.115,c,par=p);sph(.02,-.26,1.46,.115,c,par=p);limb((.02,.27,1.45),(.2,.3,1.18),.085,c,.07,p);limb((.2,.3,1.18),(.46,.1,1.26),.07,c,.05,p);limb((.02,-.27,1.45),(.1,-.36,1.16),.085,c,.07,p);limb((.1,-.36,1.16),(.28,-.12,1.16),.07,c,.05,p);sph(.48,.08,1.27,.06,k,par=p);sph(.3,-.1,1.16,.06,k,par=p)
    g=[box(.3,-.02,1.24,.46,.06,.12,k,bev=.015,par=p),box(.02,-.04,1.22,.2,.05,.14,k,t=.8,bev=.015,par=p),cyl(.72,-.02,1.26,.018,.5,k,'x',par=p),box(.56,-.02,1.26,.26,.065,.08,k,bev=.01,par=p),box(.34,-.02,1.12,.07,.045,.2,k,rot=(0,-14,0),bev=.01,par=p),cyl(.3,-.02,1.345,.03,.2,k,'x',par=p)]
    cyl(0,0,1.57,.065,.14,s,par=p);sph(.02,0,1.71,.125,s,(1,.86,1.18),p);sph(0,0,1.77,.16,v,(1.08,.95,.92),p);box(.12,0,1.765,.12,.22,.03,v,bev=.012,par=p);box(.13,0,1.72,.06,.2,.07,m['g'],bev=.02,par=p)
    for q in(1,-1):sph(0,q*.13,1.69,.055,k,(1,.6,1.2),p)
    box(.15,0,1.84,.07,.07,.07,k,bev=.01,par=p)
    e.location=(x,y,0);e.rotation_euler=(0,0,R(yaw));return e
def truck(m,cab=1):
    box(0,0,.62,4.3,.9,.16,m['k']);
    for x in(-1.55,-.85,1.5):
        for s in(1,-1):wheel(m,x,s*.6,.36,.3)
    prism([(1.0,.7),(1.0,1.55),(1.75,1.5),(2.1,1.1),(2.15,.6),(1.0,.6)],0,1.35,m['a'],bev=.05);prism([(1.79,1.12),(1.65,1.42),(1.7,1.45),(1.96,1.13)],0,1.14,m['g'],bev=.01)
    for s in(1,-1):box(2.14,s*.5,.8,.06,.18,.12,m['li']);box(1.4,s*.69,1.25,.4,.03,.28,m['g'])
def rocket(m):
    truck(m);e=bpy.data.objects.new('e',None);bpy.context.collection.objects.link(e);box(0,0,0,2.5,1.4,.8,m['a'],par=e)
    for i in range(4):
        for j in range(2):cyl(1.2,-.5+i*.33,-.18+j*.36,.14,.2,m['k'],'x',par=e);cyl(1.31,-.5+i*.33,-.18+j*.36,.11,.02,m['r'],'x',par=e)
    for x in(-.8,0,.8):box(x,0,0,.07,1.44,.84,m['b'],par=e)
    e.location=(-.7,0,1.6);e.rotation_euler=(0,R(-24),0);cyl(-1,0,.9,.4,.4,m['b']);limb((-.2,.3,.8),(.2,.3,1.6),.05,m['s']);limb((-.2,-.3,.8),(.2,-.3,1.6),.05,m['s'])
def sam(m):
    truck(m);cyl(-.8,0,.85,.45,.3,m['b']);e=bpy.data.objects.new('e',None);bpy.context.collection.objects.link(e)
    for s in(1,-1):
        for z in(0,.5):
            cyl(0,s*.36,z,.2,2.2,m['a'],'x',par=e);cyl(1.12,s*.36,z,.17,.06,m['k'],'x',par=e)
            for x in(-.8,0,.8):cyl(x,s*.36,z,.22,.08,m['b'],'x',par=e)
    e.location=(-.9,0,1.5);e.rotation_euler=(0,R(-42),0);cyl(.55,0,1.1,.06,.9,m['s']);box(.6,0,1.75,.12,1.0,.7,m['b'],rot=(0,-14,0));
    for i in range(4):box(.675,-.36+i*.24,1.75,.02,.16,.56,m['k'],rot=(0,-14,0),bev=.004)
def drone(m):
    j=m['j'];hull([(-1.9,ring(.1,.1,.02)),(-1.4,ring(.2,.2)),(0,ring(.25,.23)),(1.2,ring(.24,.26,.04)),(1.75,ring(.22,.28,.07)),(2.15,ring(.08,.1,.03))],j,sub=1)
    for s in(1,-1):
        prism([(.45,s*.15),(.25,s*3.5),(-.02,s*3.5),(-.35,s*.15)],.1,.05,j,ax='z',bev=.015);limb((-1.6,s*.06,.1),(-2.05,s*.75,.65),.035,j);prism([(-1.75,0),(-2.1,.72),(-2.3,.72),(-2.15,0)],0,.04,j,bev=.01).rotation_euler=(R(s*-38),0,0)
        for q in(.9,1.5):cyl(.1,s*q,-.1,.05,1.0,m['w'],'x');sph(.62,s*q,-.1,.05,m['k'])
    sph(1.75,0,-.22,.16,m['k']);sph(1.82,0,-.25,.1,m['g']);cyl(-2.0,0,.02,.04,.14,m['k'],'x');box(-2.06,0,.02,.02,.05,1.15,m['k'],rot=(25,0,0),bev=.005)
    for x,y in((1.3,0),(-.3,.45),(-.3,-.45)):limb((x,y*.3,-.2),(x,y,-.72),.025,m['s']);cyl(x,y,-.75,.11,.07,m['t'],'y')
def fighter(m,bomber=0):
    j=m['j'];hull([(-2.3,ring(.36,.2,.02,p=.7)),(-1.6,ring(.46,.27,.03,p=.7)),(0,ring(.46,.3,.03,p=.75)),(.9,ring(.34,.3,.08,p=.85)),(1.8,ring(.24,.24,.08)),(2.6,ring(.12,.12,.02)),(3.1,ring(.015,.015,-.02))],j,sub=1)
    sph(1.35,0,.33,.22,m['g'],(2.5,.82,.85));
    for s in(1,-1):
        prism([(.75,s*.3),(-.75,s*2.15),(-1.25,s*2.15),(-1.35,s*.3)] if not bomber else [(1.0,s*.3),(-1.3,s*2.8),(-1.65,s*2.8),(-1.2,s*.3)],.02,.06,j,ax='z',bev=.02);prism([(1.35,s*.22),(.6,s*.62),(.2,s*.34)],.1,.05,j,ax='z',bev=.015)
        prism([(-1.6,s*.35),(-2.35,s*1.15),(-2.7,s*1.15),(-2.5,s*.35)],.0,.05,j,ax='z',bev=.015)
        q=prism([(-1.2,.15),(-2.0,1.05),(-2.35,1.05),(-2.25,.15)],0,.05,j,bev=.015);q.location=(0,s*.36,0);q.rotation_euler=(R(s*-16),0,0)
        cyl(-2.45,s*.2,.03,.17,.4,m['k'],'x',r2=.21,bev=.01);cyl(-2.66,s*.2,.03,.12,.02,m['o'],'x');box(.55,s*.42,-.06,.9,.2,.3,j,bev=.05);box(1.0,s*.42,-.06,.03,.15,.24,m['k'])
        for yq in((1.0,1.45) if not bomber else (.8,1.3,1.8)):
            cyl(-.35 if yq<1.2 else -.6,s*yq,-.17,.06 if not bomber else .1,1.3,m['w'],'x');sph(.3 if yq<1.2 else .05,s*yq,-.17,.06 if not bomber else .1,m['o'],(2,1,1));box(-.8 if yq<1.2 else -1.05,s*yq,-.17,.2,.3,.02,m['w'],bev=.004)
        cyl(-1.0,s*(2.17 if not bomber else 2.82),.02,.035,1.0,m['w'],'x')
def missile(m):
    e=bpy.data.objects.new('e',None);bpy.context.collection.objects.link(e);w=m['w'];cyl(0,0,0,.24,3.6,w,'x',par=e);hull([(1.8,ring(.24,.24)),(2.15,ring(.2,.2)),(2.45,ring(.1,.1)),(2.6,ring(.01,.01))],m['o'],par=e);cyl(1.1,0,0,.246,.14,m['k'],'x',par=e);cyl(-1.3,0,0,.246,.1,m['o'],'x',par=e);cyl(-1.9,0,0,.17,.3,m['k'],'x',r2=.22,par=e);box(-.5,0,-.28,.9,.2,.2,m['j'],par=e)
    for a in(45,135,225,315):
        q=prism([(-1.2,.2),(-1.75,.7),(-1.95,.7),(-1.8,.2)],0,.04,m['j'],bev=.008,par=e);q.rotation_euler=(R(a),0,0)
    for s in(1,-1):prism([(.35,s*.2),(-.0,s*1.5),(-.22,s*1.5),(-.2,s*.2)],0,.04,m['j'],ax='z',bev=.008,par=e)
    e.rotation_euler=(R(12),R(-24),0)
def warhead(m):
    cyl(0,0,.12,1.2,.24,m['c'],bev=.04);cyl(0,0,.3,.95,.14,m['k']);hull([(0,ring(.72,.72)),(.25,ring(.72,.72)),(1.7,ring(.28,.28)),(2.0,ring(.16,.16)),(2.12,ring(.02,.02))],m['w'],par=None).rotation_euler=(0,R(-90),0)
    o=bpy.context.collection.objects[-1];o.location=(0,0,.38)
    for z,r in((.62,.715),(1.2,.515)):cyl(0,0,z,r,.1,m['y'],bev=.01)
    for i in range(8):
        a=i/8*6.283;box(math.cos(a)*1.0,math.sin(a)*1.0,.3,.14,.1,.18,m['y'] if i%2 else m['k'],rot=(0,0,math.degrees(a)))
    for i in range(3):
        a=R(90+i*120-48);prism([(math.cos(a-.45)*.13,math.sin(a-.45)*.13),(math.cos(a-.45)*.36,math.sin(a-.45)*.36),(math.cos(a)*.4,math.sin(a)*.4),(math.cos(a+.45)*.36,math.sin(a+.45)*.36),(math.cos(a+.45)*.13,math.sin(a+.45)*.13)],0,.02,m['k'],ax='z',bev=0)
def shiphull(L,B,m,z=0,h=.9,fl=1.0):
    S=[]
    for t in range(13):
        u=t/12;x=-L/2+u*L;b=B*(1 if u<.62 else max(.02,1-((u-.62)/.38)**2.0))*(.86+.14*min(1,u*4));rise=h*(1+.32*max(0,(u-.6)/.4)**2);k=.62+.1*min(1,u*3)-(.35*max(0,(u-.7)/.3));S.append((x+(0 if t<12 else .25),[(-b*k*.5,z-.25),(b*k*.5,z-.25),(b*.5*fl,z+rise),(-b*.5*fl,z+rise)]))
    return hull(S,m['n'],bev=.02)
def water(m,L,B):
    pass
def escort(m):
    shiphull(8,1.25,m);box(-.2,0,1.22,5.2,1.0,.55,m['n'],t=.95,ty=.82,bev=.04);box(1.2,0,1.8,1.4,.86,.7,m['n'],t=.82,ty=.8,bev=.05);box(1.83,0,1.95,.08,.6,.13,m['g'],rot=(0,-12,0));box(.95,0,2.4,.8,.6,.6,m['n'],t=.6,ty=.6);box(1.2,0,2.42,.1,.34,.36,m['k'],rot=(0,-10,0))
    cyl(.9,0,3.2,.05,1.3,m['k'],r2=.02);box(.9,0,3.15,.08,.8,.05,m['k']);box(.95,0,3.45,.3,.5,.12,m['w']);sph(.5,0,2.75,.2,m['w']);box(-.6,0,1.85,.8,.7,.7,m['n'],t=.75,ty=.7);box(-.6,0,2.22,.45,.4,.1,m['k'])
    box(-2.0,0,1.75,1.4,.9,.6,m['n'],t=.97,ty=.9);box(-2.72,0,1.7,.03,.6,.42,m['k']);box(-3.35,0,1.02,1.15,1.0,.05,m['d']);cyl(-3.35,0,1.06,.36,.01,m['w'])
    box(2.75,0,1.3,.5,.5,.36,m['n'],t=.6,ty=.6);cyl(3.2,0,1.36,.035,.7,m['k'],'x');box(2.1,0,1.2,.6,.7,.12,m['d'])
    for i in range(4):
        for j in range(2):box(1.95+i*.13,-.18+j*.36,1.28,.09,.2,.03,m['k'],bev=.005)
    for s in(1,-1):
        for q in(0,.25):cyl(-1.15+q,s*.12,2.0,.1,.9,m['b'],'y',rot=(s*60,0,0))
    cyl(-1.3,0,2.3,.04,.8,m['k']);box(-1.3,0,2.65,.1,.5,.2,m['w'])
def subm(m):
    k=mat('subk',(.035,.04,.048),.35,.3,.3);hull([(-4,ring(.04,.04)),(-3.3,ring(.28,.28)),(-2.2,ring(.5,.5)),(2.4,ring(.55,.55)),(3.3,ring(.46,.46)),(3.8,ring(.26,.26)),(4,ring(.05,.05))],k,sub=1);hull([(.55,ring(.06,.5,.8,p=.6)),(.8,ring(.17,.5,.8,p=.6)),(1.5,ring(.2,.5,.8,p=.6)),(1.95,ring(.05,.5,.8,p=.6))],k,bev=.02)
    for s in(1,-1):prism([(1.45,0),(1.2,s*.95),(.95,s*.95),(.95,0)],.9,.06,k,ax='z');prism([(-3.1,0),(-3.45,s*.85),(-3.7,s*.85),(-3.65,0)],0,.06,k,ax='z')
    prism([(-3.1,0),(-3.4,.95),(-3.7,.95),(-3.65,-.7),(-3.4,-.7)],0,.06,k);cyl(1.3,0,1.6,.03,.8,m['k']);cyl(1.5,.06,1.5,.02,.6,m['s']);cyl(-4.05,0,0,.35,.08,m['cu'],'x')
    for i in range(9):box(-2+i*.5,0,.53,.3,.35,.02,m['k'],bev=.005)
    box(3.2,0,0,.02,1,.02,m['k'])
def carrier(m):
    shiphull(13,2.3,m,h=1.2);prism([(-6.4,-1.5),(-6.4,1.3),(-1,1.75),(3,1.5),(6.6,.95),(6.8,-.8),(2,-1.6),(-2,-1.75)],1.36,.16,m['d'],ax='z',bev=.03)
    for x0,y0,x1,y1 in((-6.2,.2,6.4,.2),(-5.8,-.35,2.6,1.35)):
        a=math.atan2(y1-y0,x1-x0);L=math.hypot(x1-x0,y1-y0);box((x0+x1)/2,(y0+y1)/2,1.447,L,.05,.01,m['w'],rot=(0,0,math.degrees(a)),bev=0)
    for x in(-4.8,-4.2,-3.6):box(x,.1,1.447,.04,1.6,.01,m['y'],bev=0)
    box(.4,-1.35,1.9,1.9,.5,.9,m['n'],t=.92);box(.6,-1.35,2.55,1.2,.46,.5,m['n'],t=.85);box(1.2,-1.35,2.6,.05,.36,.14,m['g']);box(.5,-1.35,3.0,.5,.4,.5,m['n'],t=.7);cyl(.4,-1.35,3.7,.05,1.2,m['k']);box(.4,-1.35,3.6,.1,.7,.25,m['w']);box(.6,-1.07,2.1,.5,.02,.4,m['w'],bev=0)
    for x,y,a in((4.6,.7,200),(3.7,-.7,170),(2.6,-.75,170),(-2,1.2,215),(-3,1.15,215),(-.9,1.3,215),(-5.2,-1,160),(-4.2,-1.1,160),(1.7,.95,195)):
        e=bpy.data.objects.new('e',None);bpy.context.collection.objects.link(e);hull([(-.45,ring(.06,.05,n=8)),(0,ring(.08,.07,n=8)),(.5,ring(.01,.01,n=8))],m['j'],par=e)
        for s in(1,-1):prism([(.12,s*.04),(-.16,s*.36),(-.28,s*.36),(-.24,s*.04)],0,.02,m['j'],ax='z',bev=0,par=e);prism([(-.28,.03),(-.42,.2),(-.48,.2),(-.46,.03)],s*.06,.015,m['j'],bev=0,par=e)
        e.location=(x,y,1.55);e.rotation_euler=(0,0,R(a))
# ---- buildings on a plot
def plot(m,c='c',s=4.2):box(0,0,-.12,s,s,.24,m[c],bev=.06)
GRN=lambda:mat('grass',(.14,.19,.07),.95,0,.5,scale=5,bump=.3)
def tree(m,x,y,h=.8):cyl(x,y,.12,.05,.3,m['wd']);sph(x,y,.2+h*.45,h*.36,m['tr'],(1,1,1.25))
def civ(m):
    m['g_']=GRN();plot(m,'g_')
    for x,y,w,h in((-1,.9,.9,3.4),(.15,1.1,.85,2.5),(1.2,.9,.8,1.9)):
        box(x,y,h/2,w,w*.9,h,m['bl' if x<0 else 'w'],bev=.04)
        for k in range(int(h/.28)):box(x,y,.2+k*.28,w+.03,w*.9+.03,.1,m['li' if (k*7+int(x*3))%4==0 else 'g'],bev=.004)
        box(x+.1,y,h+.08,.3,.3,.16,m['s'])
    box(.2,-.75,.45,2.9,1.3,.9,m['c'])
    for i in range(4):prism([(-1.2+i*.72,.9),(-1.2+i*.72,1.28),(-.55+i*.72,.9)],-.75,1.3,m['s']);box(-1.0+i*.72,-1.41,.45,.4,.03,.45,m['li' if i%2 else 'g'],bev=.01)
    for x,y in((-1.7,-1.5),(-1.7,-.5),(1.85,1.8),(1.9,-1.7),(-1.75,1.8)):tree(m,x,y)
def mil(m):
    plot(m);box(0,.3,.6,3.4,2.2,1.2,m['b'],bev=.05)
    for i in range(4):prism([(-1.7+i*.85,1.2),(-1.7+i*.85,1.7),(-.9+i*.85,1.2)],.3,2.2,m['s'])
    for x in(1.1,1.55):cyl(x,1.1,1.7,.17,2.4,m['br'],r2=.13);cyl(x,1.1,2.75,.15,.16,m['o'])
    box(-.6,-.82,.45,1.2,.06,.9,m['k']);box(-.6,-.86,.45,1.0,.04,.75,m['li'])
    for i in range(3):box(.6+i*.4,-.83,.7,.25,.05,.3,m['li'],bev=.01)
    e0=set(bpy.context.scene.objects);tank(m);e=bpy.data.objects.new('e',None);bpy.context.collection.objects.link(e)
    for o in set(bpy.context.scene.objects)-e0:
        if o is not e and not o.parent:o.parent=e
    e.scale=(.36,)*3;e.location=(.7,-1.45,0);e.rotation_euler=(0,0,R(-12))
    for i in range(3):box(-1.6+i*.35,-1.6,.14,.28,.4,.28,m['wd'])
def yard(m):
    w=mat('wat',(.03,.13,.17),.12,.1,.3,scale=3,bump=.15);plot(m,'c');box(.2,-.9,-.02,3.8,2.0,.1,w,bev=.02)
    e0=set(bpy.context.scene.objects);escort(m);e=bpy.data.objects.new('e',None);bpy.context.collection.objects.link(e)
    for o in set(bpy.context.scene.objects)-e0:
        if o is not e and not o.parent:o.parent=e
    e.scale=(.4,)*3;e.location=(.1,-.9,.12)
    box(-.4,1.2,.6,2.4,1.1,1.2,m['s'],bev=.04);prism([(-1.65,1.2),(-.4,1.6),(.85,1.2)],1.2,1.14,m['b'])
    for x in(-1.5,1.6):
        for y in(-1.95,.35):cyl(x,y,1.35,.06,2.7,m['o'])
        box(x,-.8,2.65,.2,2.6,.2,m['o'])
    box(.05,-.8,2.8,3.5,.3,.22,m['o']);box(.4,-.8,2.6,.4,.4,.2,m['k']);cyl(.4,-.8,2.1,.015,.9,m['k'])
def infra(m):
    m['g_']=GRN();plot(m,'g_');road=mat('road',(.07,.07,.075),.9,0,.2)
    box(0,-.4,.9,4.3,1.0,.12,road,bev=.01);
    for x in(-1.5,0,1.5):
        for s in(-.75,-.05):cyl(x,s,.45,.1,.9,m['c'])
    for s in(-.9,.1):box(0,s,1.02,4.3,.06,.14,m['s'],bev=.01)
    for i in range(7):box(-1.8+i*.6,-.4,.966,.3,.04,.005,m['w'],bev=0)
    for x,y,c in((-1.1,-.62,'o'),(.5,-.18,'bl'),(1.4,-.62,'w')):box(x,y,1.07,.46,.22,.14,m[c]);box(x-.02,y,1.19,.24,.19,.11,m['g'],t=.8)
    box(0,1.2,.06,4.3,.9,.1,m['c']);
    for s in(1.05,1.35):box(0,s,.15,4.3,.05,.06,m['s'],bev=.005)
    for i in range(3):box(-1.2+i*1.1,1.2,.45,1.0,.42,.5,m['o' if i==2 else 'bl'],bev=.04);
    for x,y in((-1.8,-1.6),(0,-1.7),(1.7,-1.6),(.9,.55),(-1.5,.5)):tree(m,x,y,.7)
def airb(m):
    m['g_']=GRN();plot(m,'g_');road=mat('road',(.07,.07,.075),.9,0,.2);box(0,-.9,.02,4.2,.9,.06,road,bev=0)
    for i in range(7):box(-1.8+i*.6,-.9,.055,.35,.05,.005,m['w'],bev=0)
    for x in(-.9,.55):
        cyl(x,1.0,0,.65,1.5,m['a'],'y',bev=.02);cyl(x,.24,0,.56,.03,m['k'],'y')
    cyl(1.6,.9,.8,.18,1.6,m['w']);cyl(1.6,.9,1.75,.36,.36,m['g'],r2=.42);cyl(1.6,.9,1.97,.42,.08,m['w']);cyl(1.6,.9,2.3,.015,.6,m['rl'])
    for x,y,a in((-1,-.85,8),(.6,-.2,60)):
        e0=set(bpy.context.scene.objects);fighter(m);e=bpy.data.objects.new('e',None);bpy.context.collection.objects.link(e)
        for o in set(bpy.context.scene.objects)-e0:
            if o is not e and not o.parent:o.parent=e
        e.scale=(.24,)*3;e.location=(x,y,.18);e.rotation_euler=(0,0,R(a))
def fortb(m):
    m['g_']=GRN();plot(m,'g_');prism([(math.cos(R(a))*1.35,math.sin(R(a))*1.35) for a in range(22,382,45)],.35,.7,m['c'],ax='z',bev=.06);prism([(math.cos(R(a))*1.45,math.sin(R(a))*1.45) for a in range(22,382,45)],.78,.16,m['c'],ax='z',bev=.05)
    for a in(-45,0,-90):box(math.cos(R(a))*1.26,math.sin(R(a))*1.26,.46,.1,.7,.16,m['k'],rot=(0,0,a))
    cyl(0,0,1.0,.5,.3,m['a'],r2=.4);cyl(.7,-.45,1.05,.06,1.3,m['k'],rot=(0,86,-33))
    for i in range(16):
        a=R(-100+i*9);q=1.9
        for k in range(2):box(math.cos(a)*q,math.sin(a)*q,.08+k*.14,.16,.28,.14,m['wd'],rot=(0,0,math.degrees(a)),bev=.05)
def aab(m):
    m['g_']=GRN();plot(m,'g_');cyl(0,0,.06,1.5,.14,m['c']);cyl(0,0,.35,.6,.5,m['b']);e=bpy.data.objects.new('e',None);bpy.context.collection.objects.link(e)
    for s in(.55,-.55):
        for z in(0,.46):cyl(0,s,z,.2,2.6,m['a'],'x',par=e);cyl(1.32,s,z,.17,.05,m['o'],'x',par=e)
    e.location=(0,0,1.15);e.rotation_euler=(0,R(-40),R(-25));box(-1.4,1.2,.6,.3,.3,1.2,m['s']);sph(-1.4,1.2,1.5,.45,m['w'],(.35,1,1),rot=(0,20,-40))
def well(m):
    plot(m,'c');
    for a in(45,135,225,315):limb((math.cos(R(a))*.95+-.6,math.sin(R(a))*.95,0),(-.6+math.cos(R(a))*.16,math.sin(R(a))*.16,3.3),.05,m['o'])
    for k in range(1,6):
        z=k*.55;q=.95*(1-z/3.9)
        for i in range(4):a,b=R(45+i*90),R(135+i*90);limb((-.6+math.cos(a)*q*1.35/1.35,math.sin(a)*q,z),(-.6+math.cos(b)*q,math.sin(b)*q,z),.03,m['s'])
    box(-.6,0,3.35,.5,.5,.14,m['k']);cyl(-.6,0,1.7,.05,3.3,m['s'])
    for x,y in((1.2,1.0),(1.2,-.4)):cyl(x,y,.55,.6,1.1,m['w'],bev=.04);cyl(x,y,1.12,.62,.06,m['o'])
    limb((1.2,-1.1,.2),(-.6,-1.1,.2),.07,m['s']);limb((1.2,-1.1,.2),(1.2,-1.5,.2),.07,m['s']);cyl(-1.6,1.5,1.0,.04,2,m['s']);sph(-1.6,1.5,2.15,.2,m['li'],(1,1,1.6))
def power(m):
    plot(m,'c')
    for x,y in((-.9,.7),(.75,1.0)):
        hull([(0,ring(.85,.85,n=32)),(.8,ring(.62,.62,n=32)),(1.6,ring(.52,.52,n=32)),(2.3,ring(.6,.6,n=32))],m['c'],bev=.02).rotation_euler=(0,R(-90),0);bpy.context.collection.objects[-1].location=(x,y,0);cyl(x,y,2.1,.585,.16,m['o'],n=32)
    box(.2,-1.1,.5,2.4,1.0,1.0,m['bl'],bev=.04);cyl(1.2,-1.1,1.0,.4,1.0,m['w']);sph(1.2,-1.1,1.5,.4,m['w'])
    for i in range(5):box(-.75+i*.35,-1.61,.6,.2,.03,.35,m['li'],bev=.01)
    for x in(-1.7,):
        limb((x,-1.6,0),(x,-1.6,2.2),.04,m['s']);box(x,-1.6,2.0,.06,1.0,.06,m['s']);box(x,-1.6,1.6,.06,.8,.06,m['s'])
def hub(m):
    plot(m,'c')
    for i in range(3):
        for j in range(3):
            for k in range(2+(i+j)%2):box(-1.35+i*.62,.2+j*.6,.24+k*.46,.56,.5,.44,m[['a','o','bl','wd'][(i+j*2+k)%4]],bev=.025)
    box(1.15,1.0,.6,1.4,1.5,1.2,m['s'],bev=.04);box(1.15,.23,.45,.8,.03,.8,m['li'])
    e0=set(bpy.context.scene.objects);truck(m);box(-.7,0,1.25,2.3,1.35,1.1,m['cl'],bev=.18);e=bpy.data.objects.new('e',None);bpy.context.collection.objects.link(e)
    for o in set(bpy.context.scene.objects)-e0:
        if o is not e and not o.parent:o.parent=e
    e.scale=(.5,)*3;e.location=(.1,-1.2,0);e.rotation_euler=(0,0,R(-8))
# ---- resource and status icons
def cash(m):
    for i in range(3):
        for j in range(2-(i==2)*0):
            if i==2 and j:continue
            prism([(-.62,0),(-.48,.34),(.48,.34),(.62,0)],(-.42+j*.84) if i<2 else 0,.0+.72,m['gd'],bev=.04).location=((-.7+i*1.4) if i<2 else 0,0,0 if i<2 else .36)
    for k in range(6):cyl(1.2,-1.15,.06+k*.11,.4,.1,m['gd'],bev=.02)
    for k in range(3):cyl(.35,-1.4,.06+k*.11,.4,.1,m['gd'],bev=.02)
def mand(m):
    box(0,0,.12,2.0,2.0,.24,m['wd'],bev=.06);e=bpy.data.objects.new('e',None);bpy.context.collection.objects.link(e);cyl(0,0,0,.42,1.1,m['wd'],'x',bev=.05,par=e)
    for x in(-.42,.42):cyl(x,0,0,.47,.12,m['gd'],'x',bev=.03,par=e)
    limb((0,0,-.2),(0,0,-2.0),.1,m['wd'],par=e);e.location=(-.1,0,.95);e.rotation_euler=(0,R(16),R(30));e.rotation_euler[1]=R(-58);e.location=(.2,-.1,1.0);cyl(0,0,.3,.7,.14,m['gd'],bev=.03)
def oilr(m):
    for x,y,c in((0,0,'o'),(1.05,.35,'k'),(.35,-1.0,'bl')):
        cyl(x,y,.75,.5,1.5,m[c],bev=.04)
        for z in(.05,.5,1.0,1.45):cyl(x,y,z,.53,.07,m['s'],bev=.02)
        cyl(x+.2,y,1.53,.09,.06,m['s'])
def steelr(m):
    for k in range(3):
        for i in range(3-k):
            y=-.8+i*.8+k*.4;z=.35+k*.72
            for zz in(-.3,.3):box(0,y,z+zz,3.0,.62,.09,m['s'],bev=.01)
            box(0,y,z,3.0,.09,.6,m['s'],bev=.01)
def chipr(m):
    box(0,0,0,2.6,2.6,.1,m['pc'],bev=.03);box(0,0,.14,1.5,1.5,.2,m['k'],bev=.04);box(0,0,.25,.95,.95,.03,m['s'],bev=.02);box(0,0,.27,.5,.5,.01,m['gl'],bev=0)
    for i in range(9):
        for s in(1,-1):box(-.6+i*.15,s*.95,.08,.06,.45,.05,m['gd'],bev=.01);box(s*.95,-.6+i*.15,.08,.45,.06,.05,m['gd'],bev=.01)
    for x,y in((-1.1,-1.1),(1.1,1.1),(-1.1,1.1),(1.1,-1.1)):cyl(x,y,.15,.1,.2,m['cu'])
def flagg(m):
    cyl(0,0,1.6,.05,3.3,m['s']);sph(0,0,3.3,.12,m['gd']);cyl(0,0,.1,.5,.2,m['wd'],bev=.04);v=[];f=[];n=24
    for i in range(n+1):
        for j in(0,1):v.append((i/n*2.4,math.sin(i/n*7)*.18*(i/n+.25),3.1-j*1.5-i/n*.12))
    for i in range(n):f.append((2*i,2*i+1,2*i+3,2*i+2))
    o=mesh(v,f);fin(o,m['o'],0);s=o.modifiers.new('s','SOLIDIFY');s.thickness=.03
def radarg(m):
    sph(0,0,0,1.2,mat('sea',(.04,.18,.30),.35,.1,.3,scale=2));g=mat('land',(.20,.30,.12),.8,0,.4,scale=4)
    random.seed(4)
    for i in range(16):
        a,b=random.uniform(0,6.28),random.uniform(-.9,.9);q=math.cos(b);sph(math.cos(a)*q*.93,math.sin(a)*q*.93,math.sin(b)*.93,random.uniform(.25,.42),g)
    for a,c in((20,'o'),(-35,'gd')):
        bpy.ops.mesh.primitive_torus_add(major_radius=1.55,minor_radius=.04,major_segments=64,rotation=(R(70),R(a),0));fin(bpy.context.object,m[c],0)
def lab(m):
    g=mat('gls',(.75,.9,.95),.04,0,0,alpha=.28);gl=m['gl'];hull([(0,ring(.95,.95,n=32)),(.2,ring(1.0,1.0,n=32)),(1.2,ring(.35,.35,n=32)),(1.9,ring(.3,.3,n=32)),(2.0,ring(.38,.38,n=32))],g,bev=0).rotation_euler=(0,R(-90),0);hull([(0.05,ring(.9,.9,n=32)),(.2,ring(.92,.92,n=32)),(.75,ring(.6,.6,n=32))],gl,bev=0).rotation_euler=(0,R(-90),0)
    cyl(1.35,-.5,.7,.24,1.4,g);cyl(1.35,-.5,.45,.2,.8,mat('liq',(1,.25,.05),.4,0,0,emit=3));box(.4,-.1,-.08,3.4,2.4,.16,m['s'])
def eyeg(m):
    e=bpy.data.objects.new('e',None);bpy.context.collection.objects.link(e)
    for s in(1,-1):cyl(0,s*.5,0,.42,1.5,m['k'],'x',bev=.05,par=e);cyl(.8,s*.5,0,.52,.3,m['k'],'x',bev=.05,par=e);cyl(.93,s*.5,0,.42,.06,m['gl' if 0 else 'g'],'x',par=e);cyl(.95,s*.5,0,.44,.02,m['bl'],'x',bev=0,par=e);cyl(-.8,s*.5,0,.3,.3,m['t'],'x',par=e);cyl(.3,s*.5,0,.44,.2,m['o'],'x',par=e)
    box(0,0,.1,.6,.5,.2,m['k'],par=e);cyl(.1,0,.25,.14,.3,m['s'],par=e);e.rotation_euler=(0,R(8),0)
def gearg(m):
    v=[]
    for i in range(48):
        a=i/48*6.283;q=1.25 if (i//2)%2==0 else 1.0;v.append((math.cos(a)*q,math.sin(a)*q))
    prism(v,0,.4,m['s'],ax='z',bev=.03);cyl(0,0,.05,.6,.5,m['k']);cyl(0,0,.1,.28,.6,m['o'])
    v=[(x*.62+1.55,y*.62+.85) for x,y in v];prism(v,.02,.34,m['gd'],ax='z',bev=.02);cyl(1.55,.85,.05,.2,.5,m['k'])
def medal(m):
    for s in(1,-1):prism([(s*.1,1.0),(s*.75,2.6),(s*.25,2.6),(-s*.25,1.0)],s*.02,.06,m['o' if s>0 else 'bl'])
    v=[(math.cos(R(90+i*36))*(1.0 if i%2==0 else .5),math.sin(R(90+i*36))*(1.0 if i%2==0 else .5)) for i in range(10)];prism(v,0,.22,m['gd'],bev=.05);cyl(0,0,0,.42,.3,m['r'],'y',bev=.05);cyl(0,0,0,.28,.36,m['gd'],'y',bev=.05)
def tower(m):
    cyl(0,0,.15,1.0,.3,m['c']);cyl(0,0,1.5,.16,2.6,m['w'],r2=.1);e=sph(0,0,2.9,.95,m['w'],(.4,1,1),rot=(0,30,0));limb((0,0,2.9),(.9,0,3.35),.05,m['s']);sph(.92,0,3.36,.12,m['rl'])
def hands(m):
    for s,c in((1,'bl'),(-1,'o')):
        box(s*1.5,0,0,1.5,.8,.8,m[c],bev=.22);box(s*.85,0,0,.2,.74,.74,m['w'],bev=.18)
    box(.22,0,0,1.3,.62,.5,m['sk'],bev=.2);box(-.3,0,.02,1.0,.6,.52,mat('sk2',(.20,.10,.06),.5,0,.1),bev=.2)
    for i in range(4):limb((-.35,-.31,.2-i*.13),(.25,-.34,.2-i*.13),.085,MAT['sk2'])
    limb((-.2,-.1,.3),(.25,-.22,.36),.1,m['sk'])
def bolt(m):prism([(.2,2),(-.9,.5),(-.15,.5),(-.4,-1),(.9,.85),(.1,.85),(.75,2)],0,.35,m['gl' if 0 else 'y'],bev=.06)
def crate(m):hub(m)
def people(m):
    for x,y,a in((0,0,-60),(-.55,.6,-60),(-.6,-.6,-60)):soldier(m,x,y,a)
def heart(m):
    for s,c in((0,'bl'),(120,'o'),(240,'gd')):
        bpy.ops.mesh.primitive_torus_add(major_radius=.85,minor_radius=.16,major_segments=64,minor_segments=20,location=(math.cos(R(s+90))*.6,0,math.sin(R(s+90))*.6),rotation=(R(90+(-12 if s else 12)),R(8 if s==120 else -8),0));fin(bpy.context.object,m[c],0)
def fist(m):
    limb((0,0,-1),(0,0,.35),.34,m['cl'],.3);box(0,0,.7,.72,.62,.6,m['sk'],bev=.18)
    for i in range(4):limb((.3,-.24+i*.16,.95),(.36,-.24+i*.16,.6),.105,m['sk'])
    limb((.2,-.32,.6),(.4,.05,.55),.11,m['sk'])
def alarmg(m):
    cyl(0,0,.15,.95,.3,m['k'],bev=.05);cyl(0,0,.75,.68,.9,mat('rg',(1,.08,.03),.15,0,0,emit=2.4));sph(0,0,1.2,.68,MAT['rg']);cyl(0,0,.35,.8,.12,m['s'])
def swords(m):
    for s in(1,-1):
        e=bpy.data.objects.new('e',None);bpy.context.collection.objects.link(e);box(0,0,.35,.2,.07,.3,m['k'],bev=.02,par=e);box(0,0,.9,.62,.1,.12,m['k'],par=e);box(0,0,1.0,.3,.12,.7,m['b'],par=e);cyl(0,0,1.9,.05,1.5,m['k'],par=e);box(0,0,.0,.24,.1,.6,m['b'],t=.8,par=e);box(-.22*s,0,.85,.14,.08,.5,m['k'],rot=(0,12*s,0),par=e);e.location=(s*-.85,s*.06,-.5);e.rotation_euler=(0,R(s*38),0)
