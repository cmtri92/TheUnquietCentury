import sys,time
from models import *
def grp(f,m,loc,yaw=0,s=1,pitch=0,roll=0,*a):
    b=set(bpy.context.scene.objects);f(m,*a);e=bpy.data.objects.new('E',None);bpy.context.collection.objects.link(e)
    for o in set(bpy.context.scene.objects)-b:
        if o is not e and not o.parent:o.parent=e
    e.location=loc;e.rotation_euler=(R(roll),R(pitch),R(yaw));e.scale=(s,)*3;return e
def ground(m,size=160,amp=0,seed=0,flat=8,n=120,z=0):
    from mathutils import noise
    v=[];f=[]
    for i in range(n+1):
        for j in range(n+1):
            x=(i/n-.5)*size;y=(j/n-.5)*size;d=max(0,min(1,(math.hypot(x,y)-flat)/22));h=(noise.fractal(Vector((x*.05+seed,y*.05,seed)),1,2,5)*amp+amp*.35)*d+noise.noise(Vector((x*.9,y*.9,seed)))*.05;v.append((x,y,z+h))
    for i in range(n):
        for j in range(n):a=i*(n+1)+j;f.append((a,a+1,a+n+2,a+n+1))
    return fin(mesh(v,f),m,0)
def seaS(size=300,amp=.14,c=(.02,.09,.12)):
    from mathutils import noise
    m=mat('ocean',c,.08,0,.25,scale=.6,bump=.12);n=220;v=[];f=[]
    for i in range(n+1):
        for j in range(n+1):
            x=(i/n-.5)*size*abs(i/n-.5)*2;y=(j/n-.5)*size*abs(j/n-.5)*2;v.append((x,y,noise.fractal(Vector((x*.35,y*.35,1)),1,2,4)*amp))
    for i in range(n):
        for j in range(n):a=i*(n+1)+j;f.append((a,a+1,a+n+2,a+n+1))
    return fin(mesh(v,f),m,0)
def fog(col,dist,power=1.4,start=6):
    for m in bpy.data.materials:
        if not m.use_nodes:continue
        n=m.node_tree.nodes;l=m.node_tree.links;o=next((x for x in n if x.type=='OUTPUT_MATERIAL'),None)
        if not o or not o.inputs[0].links:continue
        s=o.inputs[0].links[0].from_socket;c=n.new('ShaderNodeCameraData');a=n.new('ShaderNodeMath');a.operation='SUBTRACT';a.inputs[1].default_value=start;d=n.new('ShaderNodeMath');d.operation='DIVIDE';d.inputs[1].default_value=dist;d.use_clamp=True;p=n.new('ShaderNodeMath');p.operation='POWER';p.inputs[1].default_value=power;e=n.new('ShaderNodeEmission');e.inputs[0].default_value=tuple(col)+(1,);x=n.new('ShaderNodeMixShader')
        l.new(c.outputs['View Distance'],a.inputs[0]);l.new(a.outputs[0],d.inputs[0]);l.new(d.outputs[0],p.inputs[0]);l.new(p.outputs[0],x.inputs[0]);l.new(s,x.inputs[1]);l.new(e.outputs[0],x.inputs[2]);l.new(x.outputs[0],o.inputs[0])
def smoke(x,y,z,h,r,col=(.03,.03,.032),n=26,lean=.5,seed=1,emit=0):
    random.seed(seed);m=mat('smk%s%s'%(col,emit),col,1,0,.35,scale=1.2,bump=.5,emit=emit)
    for i in range(n):
        t=i/n;q=r*(.35+1.1*t);sph(x+lean*h*t*t+random.uniform(-q,q)*.5,y+random.uniform(-q,q)*.5,z+h*t,q*random.uniform(.7,1.1),m,(1,1,.85))
def fire(x,y,z,r,seed=2):
    random.seed(seed);m=mat('fire',(1,.26,.03),1,0,0,emit=3.2)
    for i in range(12):q=r*random.uniform(.3,.7);sph(x+random.uniform(-r,r)*.7,y+random.uniform(-r,r)*.7,z+random.uniform(0,r*1.2),q,m)
def skyline(m,x0,x1,y,n,h0=3,h1=12,seed=3,lit=.35,c='k'):
    random.seed(seed)
    for i in range(n):
        x=x0+(x1-x0)*(i+random.random()*.6)/n;w=random.uniform(1.2,2.6);h=random.uniform(h0,h1);yy=y+random.uniform(-4,4);box(x,yy,h/2,w,w,h,m[random.choice([c,'j','bl',c])],bev=.03)
        for k in range(int(h/.45)):
            for q in range(int(w/.4)):
                if random.random()<lit:box(x-w/2+.25+q*.4,yy-w/2-.01,.4+k*.45,.2,.03,.22,m['li'],bev=0)
        if random.random()<.3:cyl(x,yy,h+.8,.05,1.6,m['s'],n=8);sph(x,yy,h+1.6,.1,m['rl'])
def done(W,H,s=48):
    sc=bpy.context.scene;sc.render.resolution_x=W;sc.render.resolution_y=H;sc.render.film_transparent=False;sc.cycles.samples=s
def jet(m,loc,yaw,s=1,pitch=0,roll=0,b=0):return grp(lambda q:fighter(q,b),m,loc,yaw,s,pitch,roll)
W_=dict(W=960,H=400)
def title(m):
    seaS(400,.2,(.03,.10,.13));world((1,.36,.13),.9,(.06,.16,.28));sun((76,0,62),5,(1,.52,.25),2)
    sand=mat('sand',(.17,.13,.08),.95,0,.45,scale=.8,bump=.4);g=ground(sand,90,1.6,3,10,120,0);g.location=(0,-30,-.4)
    grp(tank,m,(-3.2,-9,.5),14,1.1);grp(tank,m,(3.4,-5,.45),8,1.0);grp(ifv,m,(-9,-3,.45),6,1.0);grp(rocket,m,(9,-9.6,.5),28,1.0)
    for i,(x,y) in enumerate(((.6,-11.4),(1.5,-11.0),(2.0,-12.2),(-6.2,-10.8))):soldier(m,x,y,[60,40,80,30][i]).location.z=.2
    grp(carrier,m,(14,46,0),200,2.0);grp(escort,m,(-16,40,0),190,2.0);grp(escort,m,(36,62,0),200,2.0)
    for p,y,r in(((-2,10,8.5),20,-24),((-7,16,9.5),20,-20),((5,18,11),20,-26)):jet(m,p,y,1.15,-6,r)
    fire(-26,60,1,3);smoke(-26,60,2,26,4,(.05,.035,.03),30,.6);fog((.85,.36,.17),150,1.1,16);cam((2.5,-21,2.6),(0.2,0,4.0),32);done(1600,900,56)
def eco(m):
    world((.95,.50,.26),.8,(.10,.20,.34));sun((70,0,-50),4,(1,.62,.35));skyline(m,-22,24,22,26,5,17,5,.4);w=mat('wat',(.02,.08,.11),.08,0,.2,scale=1,bump=.08);box(0,0,-.1,120,24,.1,w,bev=0)
    grp(infra,m,(0,9,-.2),0,2.4);grp(civ,m,(-9,10,-.2),10,2.2);grp(civ,m,(10,11,-.2),-20,2.3);grp(power,m,(19,13,-.2),-10,1.8);grp(hub,m,(-17,10,-.2),0,1.8);fog((.80,.45,.28),62,1.3,14);cam((-2,-13,4.2),(0,9,4.2),34);done(**W_)
def arms(m):
    world((.10,.13,.16),.8);fl=mat('floor',(.14,.145,.15),.28,.1,.3,scale=2);box(0,0,-.1,70,50,.2,fl,bev=0);box(0,17,6,70,.4,14,m['j'],bev=0)
    for i in range(8):box(-21+i*6,16.7,7.5,3.6,.2,3.2,m['li'],bev=0);cyl(-21+i*6,14,5,.2,11,m['s']);box(-21+i*6,2,10.6,.5,30,.5,m['k'])
    for x in range(-2,3):light((x*7,0,9),900,3,(1,.86,.68),(x*7,0,0))
    for i in range(6):grp(tank if i%3 else ifv,m,(-13+i*5.6,3.2,0),-62,1.15)
    for i in range(6):grp(tank,m,(-16+i*5.8,10,0),-62,1.15)
    box(0,6.4,8.2,50,.8,.8,m['y']);box(3,6.4,7.2,1.4,1.2,1.2,m['k']);cyl(3,6.4,5.4,.05,3,m['k']);box(0,-.6,.02,60,.18,.02,m['y'],bev=0);box(0,6.6,.02,60,.18,.02,m['y'],bev=0)
    for x,y in((-6.2,.6),(-1,.2),(5.8,.5)):soldier(m,x,y,80)
    for i in range(9):box(9.5+i%3*.9,-1+i//3*.0,.35+(i//3)*.7,.8,.8,.65,m[['wd','o','a'][i%3]])
    fog((.30,.22,.16),48,1.6,10);cam((-5,-9.5,3.6),(0,5,2.4),30);done(**W_)
def build(m):
    world((.55,.72,.86),1.0,(.12,.28,.48));sun((52,0,-38),4.5,(1,.86,.66));g=ground(GRN(),140,2,2,26,90);skyline(m,-30,34,44,22,4,14,8,.05,'w')
    grp(civ,m,(-8,10,0),0,2);grp(mil,m,(3,9,0),0,2);grp(well,m,(13,11,0),0,2)
    box(-1,20,4,6,5,8,m['c'],bev=.02)
    for k in range(4):box(-1,20,1.5+k*2,6.3,5.3,.25,m['s'])
    for x in range(-3,4,2):cyl(x-1,17.3,8.8,.08,2,m['o'])
    for x,y,h,a in((-5,20,14,20),(9,24,17,-30)):
        for d in((-.4,-.4),(.4,-.4),(.4,.4),(-.4,.4)):cyl(x+d[0],y+d[1],h/2,.08,h,m['y'],n=8)
        for k in range(int(h)):limb((x-.4,y-.4,k),(x+.4,y-.4,k+1),.05,m['y'])
        e=bpy.data.objects.new('e',None);bpy.context.collection.objects.link(e);box(4,0,0,12,.4,.4,m['y'],par=e);box(-3,0,-.5,1.4,1,1.2,m['c'],par=e);cyl(7,0,-2.5,.03,5,m['k'],par=e);limb((0,0,2.4),(7,0,.2),.04,m['k'],par=e);limb((0,0,2.4),(-3,0,.2),.04,m['k'],par=e);e.location=(x,y,h);e.rotation_euler=(0,0,R(a))
    grp(truck,m,(-2.5,3,0),12,1.1);fog((.60,.72,.80),110,1.2,14);cam((-1,-11,4.4),(1,10,4.6),33);done(**W_)
def labs(m):
    world((.02,.05,.07),.6);fl=mat('floor',(.05,.07,.08),.12,.2,.1);box(0,0,-.1,60,60,.2,fl,bev=0);gl=m['gl']
    for i in range(9):
        x=-14+i*3.5
        box(x,11,3,2.8,1,6,m['k']);
        for k in range(12):box(x,10.47,.6+k*.44,2.2,.03,.07,gl if (i+k)%3 else m['o'],bev=0)
    cyl(0,4,.3,2.6,.6,m['j'],bev=.08);cyl(0,4,.65,2.2,.1,gl);sph(0,4,2.9,1.0,gl)
    for a in(0,60,120):
        bpy.ops.mesh.primitive_torus_add(major_radius=1.9,minor_radius=.07,major_segments=72,location=(0,4,2.9),rotation=(R(80),R(a*.4),R(a)));fin(bpy.context.object,m['gd'],0)
    for s in(1,-1):
        box(s*6.5,2,1,3.6,1.6,.16,m['w']);box(s*6.5,2,.5,3.2,1.2,.9,m['j']);box(s*6.5,2.5,2,1.7,.1,1.1,m['k']);box(s*6.5,2.43,2,1.5,.02,.9,m['bl']);grp(lab,m,(s*5.3,1.8,1.16),0,.32)
        for k in range(4):box(s*6.5-.5+k*.3,2.41,1.8+k*.1,.16,.01,.2+k*.14,gl,bev=0)
    light((0,4,8),700,4,(.5,.85,1),(0,4,0));light((-8,-6,6),400,4,(1,.6,.35),(0,4,2));grp(drone,m,(0,9,5.6),200,1.1);fog((.04,.14,.17),36,1.5,10);cam((-1.5,-8,3.2),(0,5,2.7),30);done(**W_)
def war(m):
    world((.95,.42,.17),.75,(.16,.14,.15));sun((74,0,48),5,(1,.50,.24));g=ground(mat('mud',(.12,.085,.05),.9,0,.5,scale=.7,bump=.5),140,3,7,12,120)
    for x,y,a,s in((-4,-1,-24,1.2),(2.4,4,-20,1.15),(8.5,9,-22,1.1),(-10,9,-26,1.1)):grp(tank,m,(x,y,.0),a,s)
    grp(ifv,m,(-12,2,0),-30,1.1);fire(16,30,0,2.4);smoke(16,30,1,22,3,(.04,.03,.028),30,-.4,3);fire(-18,36,0,2);smoke(-18,36,1,20,3,(.05,.035,.03),28,.4,5);smoke(2,52,0,24,4,(.06,.04,.035),28,.2,9)
    random.seed(1)
    for i in range(9):box(-22+i*6,46+random.uniform(-4,4),random.uniform(1,3.5),3,3,random.uniform(3,7),m['br' if i%2 else 'c'],t=.97,rot=(0,random.uniform(-6,6),random.uniform(0,40)))
    for i in range(5):soldier(m,-1.2+i*1.15,-2.6-(i%2)*.8,120)
    fire(5.9,2.6,1.5,.4);jet(m,(-5,20,11),150,1.2,0,30);fog((.62,.28,.14),78,1.2,10);cam((1,-10.5,2.1),(0,4,2.7),30);done(**W_)
def army(m):
    world((.95,.62,.36),.8,(.20,.32,.44));sun((72,0,-58),5,(1,.68,.40));ground(mat('sand',(.24,.18,.10),.95,0,.4,scale=.8,bump=.4),140,7,4,16,120)
    random.seed(5)
    for r in range(3):
        for i in range(9):
            soldier(m,-6.2+i*1.5+r*.4,r*2.2,-84+random.uniform(-6,6))
    grp(ifv,m,(-8,9,0),-70,1.2);grp(tank,m,(0,10,0),-74,1.2);grp(rocket,m,(8,10,0),-70,1.15);grp(flagg,m,(-5.2,6.4,0),0,1.6);grp(flagg,m,(5.4,6.4,0),0,1.6);fog((.80,.55,.36),80,1.2,12);cam((-1.2,-7,1.7),(0,4,1.9),30);done(**W_)
def air(m):
    world((.75,.80,.86),1,(.05,.18,.42));sun((56,0,-40),5,(1,.86,.68));c=mat('cloud',(.92,.93,.95),1,0,.05,scale=.4)
    random.seed(8)
    for i in range(170):
        y=random.uniform(6,90);x=random.uniform(-.9,.9)*(16+y);q=random.uniform(2,5.5);sph(x,y,-9+random.uniform(-1.5,1.2),q,c,(1.5,1.3,.62))
    jet(m,(-2.2,3,.2),-128,1.25,-4,14);jet(m,(4.4,8,1.6),-128,1.25,-4,10);jet(m,(-9.5,12,2.2),-128,1.25,-4,18);jet(m,(11,20,4),-128,1.4,-4,8,1);grp(drone,m,(-16,30,7),-120,1.6);fog((.70,.80,.90),110,1.2,18);cam((1,-10,2.0),(0,6,.6),32);done(**W_)
def navys(m):
    seaS(420,.26);world((.80,.62,.48),.9,(.14,.28,.42));sun((72,0,-66),5,(1,.66,.42));w=mat('foam',(.75,.82,.84),.9,0,.3,scale=2)
    grp(carrier,m,(1,15,0),-28,1.7);grp(escort,m,(-9,6,0),-24,1.3);grp(escort,m,(17,30,0),-28,1.6);grp(escort,m,(-20,34,0),-28,1.6);grp(subm,m,(7.5,2.2,-.28),-30,.85)
    for x,y,a,L in((-13.6,8.1,-24,5),(4.6,3.9,-30,4)):
        for s in(1,-1):box(x,y+s*.3,.12,L,.16,.06,w,rot=(0,0,a+s*5))
    jet(m,(-4,16,9.5),-40,1.2,-10,-12);jet(m,(3,22,11),-40,1.2,-10,-12);fog((.72,.58,.48),120,1.2,16);cam((-1,-13,3.4),(0,9,2.6),30);done(**W_)
def spy(m):
    world((.02,.035,.05),.7);box(0,0,-.1,40,40,.2,mat('floor',(.05,.05,.055),.2,.1,.2),bev=0);gl=m['gl']
    random.seed(9)
    for r in range(2):
        for i in range(5):
            x=-6.6+i*3.3;z=2.2+r*2.1;box(x,8,z,3.0,.2,1.85,m['k']);box(x,7.88,z,2.8,.02,1.66,mat('scr%d'%((i+r)%3),[(.04,.22,.28),(.03,.12,.20),(.22,.09,.03)][(i+r)%3],.4,0,.2,emit=1.1))
            for k in range(7):box(x-1.1+k*.36,7.86,z-.6+random.uniform(.1,.9)*.5,.2,.01,random.uniform(.1,1.0),gl if (i+r)%3<2 else m['o'],bev=0)
    for i in range(3):
        x=-5+i*5;box(x,4,1.0,3.6,1.3,.12,m['wd']);box(x,4,.5,.2,1,1,m['k']);box(x-.5,4.1,1.55,1.1,.08,.75,m['k'],rot=(-8,0,0));box(x+.75,4.1,1.55,1.1,.08,.75,m['k'],rot=(-8,0,8))
        # seated figure from behind
        sph(x,2.6,1.35,.42,m['k' if i%2 else 'bl'],(.95,.6,1.15));sph(x,2.6,2.02,.2,m['sk'],(.9,1,1.15));sph(x,2.55,2.1,.215,m['k'],(.95,1,1));box(x,2.3,1.1,.9,.16,1.2,m['t'],bev=.1)
        cyl(x+1.4,3.9,1.15,.08,.18,m['o'])
    light((0,6.5,4),260,6,(.35,.8,1),(0,2,1));light((-9,0,5),150,2,(1,.5,.25),(0,3,1));fog((.02,.07,.09),30,1.5,8);cam((-.8,-4.6,2.5),(0,5,2.2),30);done(**W_)
def dipl(m):
    world((.55,.48,.40),.9);mb=mat('marb',(.62,.58,.52),.15,0,.18,scale=1);box(0,0,-.1,50,50,.2,mb,bev=0);cols=['o','bl','y','r','w','gd','a']
    for i in range(9):cyl(-14+i*3.5,12,4,.5,8,m['w']);box(-14+i*3.5,12,.2,1.4,1.4,.4,m['w'])
    box(0,14,4,40,.4,9,mat('wall',(.30,.12,.08),.8,0,.2));grp(radarg,m,(0,13.2,5.0),0,1.4)
    random.seed(2)
    for i in range(10):
        x=-11.2+i*2.5
        if abs(x)<2:continue
        cyl(x,10,2,.04,4,m['gd']);prism([(x,3.9),(x+.75,3.5),(x+.6,1.6),(x,1.9)],10,.08,m[cols[i%7]])
    prism([(math.cos(a)*6.5,math.sin(a)*2.4+3.2) for a in[k/40*6.283 for k in range(40)]],1.0,.22,m['wd'],ax='z',bev=.05);prism([(math.cos(a)*5.6,math.sin(a)*1.8+3.2) for a in[k/40*6.283 for k in range(40)]],.5,.9,m['wd'],ax='z')
    for k in range(13):
        a=R(-8+k*196/12);x,y=math.cos(a)*7.2,math.sin(a)*3.1+3.4;c=m[['k','bl','j'][k%3]];sph(x,y,1.3,.45,c,(1,.65,1.15));sph(x,y,2.02,.21,m['sk' if k%3 else 'wd'],(.9,1,1.15));sph(x,y+.04,2.1,.22,m['k' if k%2 else 's'],(.95,1,1))
        box(math.cos(a)*5.4,math.sin(a)*1.9+3.2,1.14,.4,.3,.03,m['w'],bev=0)
    light((0,0,10),1500,6,(1,.85,.65),(0,4,0));light((-10,-4,6),600,4,(.6,.8,1),(0,4,1));fog((.40,.28,.20),50,1.5,14);cam((-1,-7.5,4.0),(0,6,2.4),30);done(**W_)
def worlds(m):
    world((.02,.05,.07),.8);box(0,0,-.1,60,60,.2,mat('floor',(.04,.05,.055),.15,.2,.2),bev=0);cyl(0,4,.5,4.4,1.0,m['k'],bev=.1,n=48);cyl(0,4,1.02,4.1,.06,m['gl'],n=48);grp(radarg,m,(0,4,3.6),0,1.75)
    for k in range(9):
        a=R(k*40+10);x,y=math.cos(a)*6.2,math.sin(a)*5+4
        if y<.5:continue
        soldier(m,x,y,math.degrees(a)+180)
    for i in range(7):box(-12+i*4,14,4,3.6,.2,2.6,mat('scr%d'%(i%2),[(.04,.22,.28),(.22,.08,.03)][i%2],.4,0,.4,scale=3,emit=1.3))
    light((0,4,10),900,4,(.5,.85,1),(0,4,0));light((9,-4,5),500,3,(1,.55,.3),(0,4,2));fog((.03,.10,.12),40,1.5,12);cam((-1,-9,4.0),(0,5,2.9),32);done(**W_)
def nukes(m):
    world((.75,.25,.09),.7,(.06,.04,.05));ground(mat('ash',(.09,.06,.045),1,0,.5,scale=.7,bump=.4),300,5,3,50,120);g1=mat('blz',(1,.34,.07),1,0,.5,scale=.25,emit=3.2);g2=mat('blz2',(.42,.13,.06),1,0,.6,scale=.3,bump=.6)
    random.seed(4)
    for i in range(60):t=i/60;q=3.2-1.4*math.sin(t*3.14);a=random.uniform(0,6.28);sph(math.cos(a)*q*.6,70+math.sin(a)*q*.6,t*25,q*random.uniform(.7,1),g1 if i%3 else g2)
    for i in range(150):
        a=random.uniform(0,6.28);b=random.uniform(-.5,1.2);q=11*math.cos(b*.9);sph(math.cos(a)*q,70+math.sin(a)*q,29+math.sin(b)*7,random.uniform(2.2,4.2),g1 if b<.15 and i%2 else g2)
    for i in range(60):a=i/60*6.28;sph(math.cos(a)*18,70+math.sin(a)*18,1.2,random.uniform(2,3.4),g2,(1,1,.7))
    skyline(m,-46,46,40,34,2,9,6,0);light((0,66,30),90000,10,(1,.5,.2),(0,0,0));fog((.50,.17,.07),190,1.3,20);cam((0,-12,3.5),(0,60,17.5),30);done(**W_)
def crowd(m):
    world((.45,.42,.48),.9,(.10,.14,.24));sun((66,0,40),3,(1,.70,.48));box(0,0,-.1,90,90,.2,mat('cob',(.16,.15,.14),.6,0,.4,scale=6,bump=.2),bev=0);skyline(m,-24,24,32,18,6,12,4,.3,'br');random.seed(6)
    cs=[mat('p%d'%i,c,.9,0,.2) for i,c in enumerate(((.22,.07,.05),(.05,.10,.18),(.10,.11,.10),(.30,.24,.15),(.08,.16,.10),(.32,.30,.28)))]
    for i in range(210):
        y=random.uniform(.5,26);x=random.uniform(-.75,.75)*(6+y);c=random.choice(cs);h=random.uniform(.92,1.08);sph(x,y,1.0*h,.28,c,(.95,.7,2.1));sph(x,y,1.72*h,.155,m['sk' if i%3 else 'wd'],(.9,1,1.15));sph(x,y+.03,1.79*h,.16,random.choice([m['k'],m['wd'],m['k']]),(1,1,.95))
        if i%3==0:limb((x+.2,y,1.35*h),(x+.36,y-.05,2.05*h),.065,c,.05)
        if i%9==0:cyl(x+.4,y,2.3,.025,1.6,m['wd'],n=8);box(x+.4,y,3.0,1.2,.04,.7,m[random.choice(['w','o','y'])],rot=(0,random.uniform(-9,9),0),bev=.01)
        if i%26==0:grp(flagg,m,(x,y,.9),0,.85)
    fire(6,20,0,.5);smoke(6,20,.6,7,.8,(.12,.10,.10),18,.3);fog((.34,.30,.32),56,1.2,8);cam((0,-5.2,2.9),(0,8,2.2),30);done(**W_)
def disas(m):
    seaS(260,.75,(.03,.11,.13));world((.35,.42,.45),.9,(.08,.12,.16));sun((60,0,30),1.8,(.8,.9,1));random.seed(3);w=mat('foam',(.7,.78,.8),.9,0,.2)
    for i in range(16):
        x=-18+i*2.5;y=18+random.uniform(-5,9);h=random.uniform(2,7);box(x,y,h/2-.8,2.1,2.1,h,m[random.choice(['c','br','w'])],rot=(random.uniform(-14,14),random.uniform(-14,14),random.uniform(0,40)),bev=.03)
    for i in range(26):box(random.uniform(-9,9),random.uniform(1,15),.12,random.uniform(.6,2),random.uniform(.15,.5),.12,m['wd'],rot=(random.uniform(-8,8),random.uniform(-8,8),random.uniform(0,180)))
    for i in range(130):t=i/130;sph(-34+t*68,34+math.sin(t*9)*1.5,2+random.uniform(0,3),random.uniform(1.2,2.2),w if i%2 else mat('ocean',(.03,.11,.13)),(1.2,1,.9))
    grp(escort,m,(-5,9,.1),30,.8,0,12);fog((.32,.40,.43),60,1.2,8);cam((0,-8,2.8),(0,12,2.2),32);done(**W_)
def crash(m):
    world((.10,.05,.05),.8,(.02,.03,.05));skyline(m,-26,26,24,26,5,16,12,.22);box(0,0,-.1,90,60,.2,mat('wet',(.04,.04,.05),.08,.1,.2,scale=2),bev=0)
    P=[(-11,8.2),(-7.6,9.3),(-5,7.4),(-2,8.0),(.8,4.8),(3.2,5.6),(6,2.6),(9.5,1.2)];r=mat('rl2',(1,.10,.03),.4,0,0,emit=6)
    for a,b in zip(P,P[1:]):limb((a[0],8,a[1]),(b[0],8,b[1]),.16,r)
    cyl(9.6,8,1.1,.5,.9,r,r2=.02,rot=(180,35,0));grp(cash,m,(-4,2.6,0),20,1.0);grp(cash,m,(3.6,3.2,0),-14,.8,0,0)
    light((0,0,9),500,5,(1,.55,.35),(0,5,0));fog((.16,.06,.05),44,1.4,12);cam((0,-9,3.2),(0,8,4.2),32);done(**W_)
S=dict(title=title,eco=eco,arms=arms,build=build,lab=labs,war=war,army=army,air=air,navy=navys,spy=spy,dip=dipl,world=worlds,nuk=nukes,pro=crowd,dis=disas,crash=crash)
for k in sys.argv[1:] or list(S):
    t=time.time();reset();m=M();S[k](m);shoot('s_'+k);print('ART',k,round(time.time()-t,1),flush=True)
