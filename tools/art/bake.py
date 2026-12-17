import sys,struct,time,json
import models,lib
from models import *
from mathutils.bvhtree import BVHTree
import numpy as np
models.plot=lambda m,c='c',s=4.2:None
def lone(f):return f
def civ2(m):m['g_']=GRN();civ(m)
L={'tank':(tank,2.0,2600,520),'ifv':(ifv,1.85,2400,480),'kit':(people,1.0,3300,900),'art':(rocket,2.1,2400,520),'sam':(sam,2.1,2400,520),'uav':(drone,2.3,1300,360),'fgt':(fighter,1.9,1700,420),'esc':(escort,2.9,2600,560),'sub':(subm,2.4,1100,320),'car':(carrier,3.7,3600,900),
'b_civ':(civ,2.1,1500,0),'b_mil':(mil,2.2,1700,0),'b_yard':(yard,2.4,1700,0),'b_air':(airb,2.6,1700,0),'b_fort':(fortb,1.7,900,0),'b_pow':(power,2.0,1100,0),'b_hub':(hub,2.0,1300,0),'b_aa':(aab,1.5,900,0),'b_well':(well,1.7,1000,0)}
TEAM={'arm':.42,'arm2':.35,'cloth':.5,'vest':.3,'navy':.42,'jet':.42,'subk':.35,'deck':.12}
random.seed(1);dirs=[]
while len(dirs)<40:
    v=Vector((random.uniform(-1,1),random.uniform(-1,1),random.uniform(-1,1)))
    if .1<v.length<1:dirs.append(v.normalized())
def grab():
    dg=bpy.context.evaluated_depsgraph_get();V=[];F=[];MI=[];cols=[];tn=[]
    for o in bpy.context.scene.objects:
        if o.type!='MESH':continue
        for md in list(o.modifiers):
            if md.type=='BEVEL':md.segments=1
            if md.type=='SUBSURF':md.levels=1;md.render_levels=1
            if md.type=='WEIGHTED_NORMAL':o.modifiers.remove(md)
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
    for o in bpy.context.scene.objects:
        if o.type!='MESH':continue
        e=o.evaluated_get(dg);me=e.to_mesh();mt=o.data.materials[0];n=mt.name;b=next((x for x in mt.node_tree.nodes if x.type=='BSDF_PRINCIPLED'),None)
        c=[k for k,v in MAT.items() if v==mt];c=COL.get(c[0] if c else n,(.4,.4,.4));bi=len(V);V+=[e.matrix_world@v.co for v in me.vertices];me.calc_loop_triangles()
        for t in me.loop_triangles:F.append([bi+i for i in t.vertices]);MI.append((c,TEAM.get(n,0)))
        e.to_mesh_clear()
    return V,F,MI
COL={};_mat=lib.mat
def mat2(name,col,*a,**k):COL[name]=tuple(col);return _mat(name,col,*a,**k)
lib.mat=models.mat=mat2
def reduce(V,F,MI,n):
    me=bpy.data.meshes.new('j');me.from_pydata(V,[],F);ids={};me.update()
    for m_ in MI:
        if m_ not in ids:ids[m_]=len(ids);me.materials.append(None)
    for p,m_ in zip(me.polygons,MI):p.material_index=ids[m_]
    o=bpy.data.objects.new('j',me);bpy.context.collection.objects.link(o)
    if len(F)>n:d=o.modifiers.new('d','DECIMATE');d.ratio=n/len(F)
    bpy.context.view_layer.update();e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());q=e.to_mesh();q.calc_loop_triangles();inv=list(ids);R_=([v.co.copy() for v in q.vertices],[tuple(t.vertices) for t in q.loop_triangles],[inv[t.material_index] for t in q.loop_triangles]);e.to_mesh_clear();bpy.data.objects.remove(o);return R_
def emit(name,V,F,MI,tree,S,off):
    fn=[]
    for f in F:
        n=(V[f[1]]-V[f[0]]).cross(V[f[2]]-V[f[0]]);fn.append(n)
    from collections import defaultdict
    adj=defaultdict(list)
    for i,f in enumerate(F):
        for v in f:adj[v].append(i)
    key={};P=[];I=[];aoC={}
    for i,f in enumerate(F):
        a=fn[i].normalized() if fn[i].length>1e-9 else Vector((0,0,1))
        for v in f:
            n=Vector((0,0,0))
            for j in adj[v]:
                if fn[j].length>1e-9 and fn[j].normalized().dot(a)>.72:n+=fn[j]
            n=n.normalized() if n.length>1e-9 else a;q=tuple(int(round(c*9)) for c in n);c,t=MI[i];k=(v,q,c)
            if k not in key:
                p=V[v];ak=(v,q)
                if ak not in aoC:
                    h=0;w=0;o=p+n*.03
                    for d in dirs:
                        if d.dot(n)<=.05:continue
                        w+=1
                        if tree.ray_cast(o,d,S*.35)[0] is not None or (o.z+d.z*S*.35<off.z and d.z<0):h+=1
                    aoC[ak]=1-h/max(w,1)
                key[k]=len(P);z=(p-off)*(1/S);g=lambda x:int(max(0,min(255,round((max(x,0)**(1/2.2))*255))))
                P.append(struct.pack('<hhhbbbbBBBBBB',*[max(-32767,min(32767,int(round(x/2*32767)))) for x in z],0 if 0 else int(n.x*127),int(n.y*127),int(n.z*127),0,g(c[0]),g(c[1]),g(c[2]),int(t*255),int((.28+.72*aoC[ak])*255),0)+b'\0\0')
            I.append(key[k])
    return P,I
out=bytearray();idx={}
for k in (sys.argv[1:] or L):
    t0=time.time();f,size,hi,lo=L[k];reset();m=M();f(m);V,F,MI=grab()
    if k=='b_yard':pass
    mn=Vector((min(v.x for v in V),min(v.y for v in V),min(v.z for v in V)));mx=Vector((max(v.x for v in V),max(v.y for v in V),max(v.z for v in V)))
    if k in('esc','car','sub'):mn.z=(-.02 if k!='sub' else .12)
    S=max(mx.x-mn.x,mx.y-mn.y)/size;off=Vector(((mn.x+mx.x)/2,(mn.y+mx.y)/2,mn.z if k not in('fgt','uav') else (mn.z+mx.z)/2))
    for lod,n in((0,hi),(1,lo)):
        if not n:continue
        v,fa,mi=reduce(V,F,MI,n);tree=BVHTree.FromPolygons(v,fa);P,I=emit(k,v,fa,mi,tree,S if k not in('fgt','uav') else S,off if k not in('fgt','uav') else off-Vector((0,0,99)))
        idx[k+('_l' if lod else '')]=[len(out),len(P),len(I)];out+=b''.join(P);out+=struct.pack('<%dH'%len(I),*I)
        while len(out)%4:out+=b'\0'
    print('BAKE',k,len(F),'->',idx[k],round(time.time()-t0,1),flush=True)
open('mesh.bin','wb').write(out);json.dump(idx,open('mesh.json','w'));print('BAKE total',len(out)/1e3,'KB')
