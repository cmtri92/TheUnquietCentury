import sys,time
from models import *
SK=[(.62,.38,.25),(.45,.25,.15),(.20,.105,.06),(.72,.47,.34),(.34,.18,.10),(.55,.33,.20)];HR=[(.02,.016,.014),(.10,.05,.025),(.32,.31,.30),(.22,.12,.05),(.015,.015,.017)];UN=[(.12,.14,.075),(.23,.19,.12),(.10,.13,.16),(.14,.135,.12)]
def face(i):
    random.seed(i*31+5);navy=i>=12;reset();m=M();sk=mat('fs',SK[i%6],.48,0,.07,scale=9);h=mat('fh',HR[(i*2+i//5)%5],.8,0,.4,scale=20,bump=.4);u=mat('fu',(.03,.045,.08) if navy else UN[i%4],.85,0,.2,scale=30,bump=.1);fem=i%4==3;g=m['gd'];k=m['k'];j=random.uniform(.92,1.07)
    sph(0,0,0,.5,sk,(.92,.80*j,1.08));sph(.07,0,-.28,.36,sk,(.95,.92*j if not fem else .82,.86));sph(.44,0,-.08,.075,sk,(1.1,.75,1.7),rot=(0,-14,0));sph(.5,0,-.15,.07,sk,(1,1.1,.7))
    for s in(1,-1):
        sph(0,s*.41,-.06,.12,sk,(.65,.4,1.1));sph(.395,s*.155,.03,.072,mat('ew',(.8,.78,.74),.2,0,0),(.6,1.1,.75));sph(.435,s*.15,.03,.033,k,(.5,1,1));box(.43,s*.165,.125,.05,.19,.04,h,rot=(s*(-6 if i%3 else 8),0,0),bev=.018);sph(.385,s*.155,.075,.085,sk,(.6,1.1,.42))
    box(.425,0,-.315,.05,.19 if not fem else .15,.03,mat('lip',tuple(x*.62 for x in SK[i%6]),.5,0,0),bev=.014)
    b=0 if fem else [0,1,0,2,3,0,1,2][i%8]
    if b in(1,3):box(.455,0,-.255,.07,.25,.06,h,bev=.028)
    if b in(2,3):
        for a in range(-80,81,8):q=R(a);sph(.06+math.cos(q)*.33,math.sin(q)*.335,-.36-.10*math.cos(q),.085,h,(1,1,1.2))
    hat=i%3
    if hat!=2:
        cyl(0,0,.30,.485,.2,u,r2=.5,n=40,bev=.02);sph(-.02,0,.46,.64,u,(1,.98,.28),rot=(0,-9,0));cyl(0,0,.25,.492,.07,k if hat else g,n=40);prism([(math.cos(R(a))*.78,math.sin(R(a))*.6) for a in range(-64,65,8)]+[(.2,0)],0,.035,k,ax='z',bev=.01).rotation_euler=(0,R(16),0);bpy.context.collection.objects[-1].location=(0,0,.29);sph(.5,0,.40,.07,g,(.5,1,1.2))
        if fem:sph(-.22,0,-.12,.42,h,(.8,1.0,1.15))
        else:sph(-.12,0,.05,.455,h,(.95,.98,.75))
    else:
        sph(-.07,0,.16,.52,h,(1.0,.93,.92));
        if fem:sph(-.4,0,.1,.24,h)
    if i%5==1:
        for s in(1,-1):
            bpy.ops.mesh.primitive_torus_add(major_radius=.115,minor_radius=.014,location=(.475,s*.16,.02),rotation=(0,R(90),0));fin(bpy.context.object,k,0);limb((.46,s*.27,.04),(.02,s*.43,.04),.011,k)
        limb((.48,.05,.04),(.48,-.05,.04),.012,k)
    cyl(-.04,0,-.62,.23,.5,sk);hull([(-1.75,ring(.78,1.25,n=24)),(-1.05,ring(.62,1.16,n=24)),(-.84,ring(.42,.8,n=24)),(-.66,ring(.27,.30,n=24))],u,sub=1).rotation_euler=(0,R(-90),R(0))
    prism([(.26,-.56),(.05,-.60),(.40,-.86)],.14,.22,m['w']).rotation_euler=(R(-20),0,0);prism([(.26,-.56),(.05,-.60),(.40,-.86)],-.14,.22,m['w']).rotation_euler=(R(20),0,0);box(.46,0,-.98,.06,.1,.5,k,rot=(0,-22,0),bev=.01)
    for s in(1,-1):
        box(.0,s*.70,-.955,.24,.46,.06,g if i%2 else k,rot=(s*-27,0,0),bev=.015)
        for q in range(1+i%3):sph(.02,s*(.60+q*.12),-.86-q*.062,.04,m['w'])
    cam((4.6,-1.75,.18),(.05,0,-.20),70);bpy.context.scene.camera.data.sensor_width=36;light((3.5,-3,2.6),260,1.6,(1,.88,.74),(0,0,0));light((-1.6,2.8,1.4),330,1.2,(.5,.76,1),(0,0,0));light((1,-4,-1),40,2,(1,.6,.4),(0,0,0))
    c=[(.10,.15,.17),(.17,.11,.08),(.10,.14,.09)][i%3] if not navy else (.05,.10,.16);world(c,.9,tuple(x*2.4 for x in c));s=bpy.context.scene;s.render.film_transparent=False;s.render.resolution_x=220;s.render.resolution_y=256;s.cycles.samples=40;shoot('f%02d'%i)
for i in([int(x) for x in sys.argv[1:]] or range(16)):t=time.time();face(i);print('ART',i,round(time.time()-t,1),flush=True)
