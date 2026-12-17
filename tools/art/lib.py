import bpy,math,random,sys
from mathutils import Vector
R=math.radians
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=40;s.cycles.use_denoising=True
    try:s.cycles.denoiser='OPENIMAGEDENOISE'
    except Exception:pass
    s.cycles.max_bounces=5;s.render.film_transparent=True;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA'
    s.view_settings.view_transform='AgX'
    try:s.view_settings.look='AgX - Medium High Contrast'
    except Exception:pass
    s.render.threads_mode='AUTO';MAT.clear();return s
MAT={}
def mat(name,col,rough=.55,metal=.0,noise=.25,emit=0,scale=6,bump=.0,alpha=1):
    if name in MAT:return MAT[name]
    m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;b=next(x for x in n if x.type=='BSDF_PRINCIPLED')
    b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
    c=tuple(col)+(1,)
    if noise:
        tc=n.new('ShaderNodeTexCoord');t=n.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=scale;t.inputs['Detail'].default_value=8;l.new(tc.outputs['Object'],t.inputs['Vector'])
        r=n.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.3;r.color_ramp.elements[1].position=.72
        r.color_ramp.elements[0].color=tuple(x*(1-noise) for x in col)+(1,);r.color_ramp.elements[1].color=tuple(min(1,x*(1+noise*.7)) for x in col)+(1,)
        l.new(t.outputs['Fac'] if 'Fac' in t.outputs else t.outputs[0],r.inputs['Fac']);l.new(r.outputs['Color'],b.inputs['Base Color'])
        if bump:
            bp=n.new('ShaderNodeBump');bp.inputs['Strength'].default_value=bump;l.new(t.outputs[0],bp.inputs['Height']);l.new(bp.outputs['Normal'],b.inputs['Normal'])
    else:b.inputs['Base Color'].default_value=c
    if emit:b.inputs['Emission Color'].default_value=c;b.inputs['Emission Strength'].default_value=emit
    if alpha<1:b.inputs['Alpha'].default_value=alpha
    MAT[name]=m;return m
def fin(o,m,bev=.03,seg=2,par=None):
    if m:o.data.materials.append(m)
    if bev:
        b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=seg;b.limit_method='ANGLE'
    for p in o.data.polygons:p.use_smooth=True
    try:
        bpy.context.view_layer.objects.active=o
        w=o.modifiers.new('w','WEIGHTED_NORMAL');w.keep_sharp=True
    except Exception:pass
    if par:o.parent=par
    return o
def mesh(v,f):
    me=bpy.data.meshes.new('m');me.from_pydata(v,[],f);me.update(calc_edges=True);o=bpy.data.objects.new('o',me);bpy.context.collection.objects.link(o)
    import bmesh
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free();return o
def box(x,y,z,sx,sy,sz,m,t=1,ty=None,rot=(0,0,0),bev=.03,sh=0,par=None):
    ty=t if ty is None else ty;a,b,c=sx/2,sy/2,sz/2
    v=[(-a,-b,-c),(a,-b,-c),(a,b,-c),(-a,b,-c),(-a*t+sh,-b*ty,c),(a*t+sh,-b*ty,c),(a*t+sh,b*ty,c),(-a*t+sh,b*ty,c)]
    o=mesh(v,[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]);o.location=(x,y,z);o.rotation_euler=[R(q) for q in rot];return fin(o,m,bev,par=par)
def cyl(x,y,z,r,h,m,ax='z',r2=None,n=28,bev=.015,rot=None,par=None):
    r2=r if r2 is None else r2;v=[];f=[]
    for i in range(n):
        a=i/n*2*math.pi;v+=[(math.cos(a)*r,math.sin(a)*r,-h/2),(math.cos(a)*r2,math.sin(a)*r2,h/2)]
    for i in range(n):j=(i+1)%n;f.append((2*i,2*j,2*j+1,2*i+1))
    f+= [tuple(2*i for i in range(n)),tuple(2*i+1 for i in range(n))]
    o=mesh(v,f);o.location=(x,y,z);o.rotation_euler={'z':(0,0,0),'x':(0,R(90),0),'y':(R(-90),0,0)}[ax]
    if rot:o.rotation_euler=[R(q) for q in rot]
    return fin(o,m,bev,par=par)
def sph(x,y,z,r,m,s=(1,1,1),par=None,rot=(0,0,0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,radius=r,location=(x,y,z));o=bpy.context.object;o.scale=s;o.rotation_euler=[R(q) for q in rot];return fin(o,m,0,par=par)
def prism(pts,y,w,m,ax='y',bev=.02,par=None,taper=1):
    # pts in xz extruded along y (ax y) or pts in xy extruded along z
    n=len(pts);cx=sum(p[0] for p in pts)/n;cz=sum(p[1] for p in pts)/n;v=[]
    for s in(-1,1):
        for a,b in pts:
            k=taper if s>0 else 1
            q=(cx+(a-cx)*k,cz+(b-cz)*k);v.append((q[0],y+s*w/2,q[1]) if ax=='y' else (q[0],q[1],y+s*w/2))
    f=[tuple(range(n)),tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
    return fin(mesh(v,f),m,bev,par=par)
def hull(stations,m,bev=0,par=None,sub=0):
    # stations: list of (x,[(y,z)...]) loops
    v=[];f=[];n=len(stations[0][1])
    for x,l in stations:v+=[(x,a,b) for a,b in l]
    for i in range(len(stations)-1):
        for j in range(n):k=(j+1)%n;f.append((i*n+j,i*n+k,(i+1)*n+k,(i+1)*n+j))
    f+=[tuple(range(n)),tuple(range((len(stations)-1)*n,len(stations)*n))]
    o=mesh(v,f)
    if sub:
        s=o.modifiers.new('s','SUBSURF');s.levels=s.render_levels=sub
    return fin(o,m,bev,par=par)
def ring(ry,rz,z0=0,n=16,p=1):
    return[(math.copysign(abs(math.cos(a))**p,math.cos(a))*ry,z0+math.copysign(abs(math.sin(a))**p,math.sin(a))*rz) for a in[i/n*2*math.pi for i in range(n)]]
def limb(a,b,r,m,r2=None,par=None):
    a,b=Vector(a),Vector(b);d=b-a;o=cyl(*((a+b)/2),r,d.length,m,r2=r2,bev=0,n=20,par=par);o.rotation_mode='QUATERNION';o.rotation_quaternion=d.to_track_quat('Z','Y');sph(*a,r*1.0,m,par=par);sph(*b,(r2 or r)*1.0,m,par=par);return o
def light(loc,e,size,col,tgt=(0,0,.4)):
    d=bpy.data.lights.new('l','AREA');d.energy=e;d.size=size;d.color=col;o=bpy.data.objects.new('l',d);bpy.context.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
def sun(rot,e,col,ang=3):
    d=bpy.data.lights.new('s','SUN');d.energy=e;d.color=col;d.angle=R(ang);o=bpy.data.objects.new('s',d);bpy.context.collection.objects.link(o);o.rotation_euler=[R(q) for q in rot]
def world(col,e=1,top=None):
    w=bpy.data.worlds.new('w');bpy.context.scene.world=w;w.use_nodes=True;n=w.node_tree.nodes;l=w.node_tree.links;b=next(x for x in n if x.type=='BACKGROUND');b.inputs[1].default_value=e
    if top:
        tc=n.new('ShaderNodeTexCoord');sx=n.new('ShaderNodeSeparateXYZ');r=n.new('ShaderNodeValToRGB');l.new(tc.outputs['Generated'],sx.inputs[0]);l.new(sx.outputs['Z'],r.inputs[0]);l.new(r.outputs[0],b.inputs[0]);e0,e1=r.color_ramp.elements;e0.position=0;e0.color=tuple(col)+(1,);e1.position=.45;e1.color=tuple(top)+(1,)
    else:b.inputs[0].default_value=tuple(col)+(1,)
def cam(loc,tgt,lens=60,ortho=None,dof=None):
    d=bpy.data.cameras.new('c');d.lens=lens;o=bpy.data.objects.new('c',d);bpy.context.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler();bpy.context.scene.camera=o
    if ortho:d.type='ORTHO';d.ortho_scale=ortho
    if dof:d.dof.use_dof=True;d.dof.focus_distance=(Vector(dof[0])-Vector(loc)).length;d.dof.aperture_fstop=dof[1]
    return o
def frame(yaw=-48,pitch=22,pad=1.08,W=420,H=280):
    """fit an orthographic-ish camera to all meshes"""
    s=bpy.context.scene;bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();P=[]
    for o in s.objects:
        if o.type=='MESH':
            e=o.evaluated_get(dg);P+=[e.matrix_world@Vector(c) for c in e.bound_box]
    y,p=R(yaw),R(pitch);back=Vector((math.cos(y)*math.cos(p),math.sin(y)*math.cos(p),math.sin(p)));rt=Vector((-math.sin(y),math.cos(y),0));up=back.cross(rt)
    a=[q.dot(rt) for q in P];b=[q.dot(up) for q in P];cx,cy=(min(a)+max(a))/2,(min(b)+max(b))/2;w,h=max(a)-min(a),max(b)-min(b)
    c=rt*cx+up*cy;sc=max(w,h*W/H)*pad;cam(c+back*40,c,ortho=sc);s.render.resolution_x=W;s.render.resolution_y=H
    # studio light relative to the camera
    k=max(w,h)
    light(c+back*k*1.2+up*k*1.5-rt*k*1.2,95*k*k,k*1.1,(1,.93,.82),c);light(c-back*k*.9+up*k*.9+rt*k*1.3,120*k*k,k*.8,(.55,.78,1),c);light(c+back*k+rt*k*1.6-up*k*.1,22*k*k,k*1.2,(1,.62,.42),c)
    world((.32,.38,.42),.55)
def shoot(name,samples=None):
    s=bpy.context.scene
    if samples:s.cycles.samples=samples
    s.render.filepath=f'out/{name}.png';bpy.ops.render.render(write_still=True)
