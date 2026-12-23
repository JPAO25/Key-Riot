import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/';os.makedirs(HERE+'build',exist_ok=True)
import bpy,sys,math,random
import numpy as np
from mathutils import Vector
sys.path.insert(0,HERE);from human import *
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.use_denoising=True;S.cycles.max_bounces=6;S.cycles.transparent_max_bounces=16
S.render.film_transparent=True;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGBA'
WD=bpy.data.worlds.new('w');S.world=WD;WD.use_nodes=True
_b=WD.node_tree.nodes.get('Background') or WD.node_tree.nodes.new('ShaderNodeBackground');_o=WD.node_tree.nodes.get('World Output') or WD.node_tree.nodes.new('ShaderNodeOutputWorld');WD.node_tree.links.new(_b.outputs[0],_o.inputs[0]);_b.inputs[0].default_value=(.05,.055,.075,1);_b.inputs[1].default_value=1
def lin(h): return tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in(1,3,5))
def pm(name='m',col='#808080',rough=.5,metal=0,**kw):
    m=bpy.data.materials.new(name);m.use_nodes=True;p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED');p.inputs['Base Color'].default_value=(*(lin(col) if isinstance(col,str) else col),1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
    for k,v in kw.items():p.inputs[k.replace('_',' ')].default_value=v
    return m
class N:                                   # tiny node helper
    def __init__(s,m):s.t=m.node_tree;s.p=next(n for n in s.t.nodes if n.type=='BSDF_PRINCIPLED')
    def a(s,k,**kw):
        n=s.t.nodes.new('ShaderNode'+k)
        for q,v in kw.items():
            if q.startswith('i_'):n.inputs[int(q[2:]) if q[2:].isdigit() else q[2:].replace('_',' ')].default_value=v
            else:setattr(n,q,v)
        return n
    def l(s,a,b):s.t.links.new(a,b)
    def noise(s,sc,det=4,rough=.55,dist=0):
        n=s.a('TexNoise');n.inputs['Scale'].default_value=sc;n.inputs['Detail'].default_value=det;n.inputs['Roughness'].default_value=rough;n.inputs['Distortion'].default_value=dist;c=s.a('TexCoord');s.l(c.outputs['Object'],n.inputs['Vector']);return n
    def ramp(s,src,stops):
        r=s.a('ValToRGB');e=r.color_ramp.elements
        while len(e)<len(stops):e.new(.5)
        for q,(p,c) in zip(e,stops):q.position=p;q.color=(c,c,c,1) if np.isscalar(c) else (*c,1)
        s.l(src,r.inputs[0]);return r
    def bump(s,src,st,dist=.002,nxt=None):
        b=s.a('Bump');b.inputs['Strength'].default_value=st;b.inputs['Distance'].default_value=dist;s.l(src,b.inputs['Height'])
        if nxt:s.l(nxt.outputs[0],b.inputs['Normal'])
        s.l(b.outputs[0],s.p.inputs['Normal']);return b
OBJ=[]
def mesh(name,v,faces,m,uv=None,sub=0,smooth=True,solid=0):
    used=sorted({i for f in faces for i,_ in f});ix={a:b for b,a in enumerate(used)};me=bpy.data.meshes.new(name);me.from_pydata([tuple(v[i]) for i in used],[],[[ix[i] for i,_ in f] for f in faces]);me.update()
    if uv is not None:
        u=me.uv_layers.new(name='UVMap');k=0
        for f in faces:
            for _,t in f:u.data[k].uv=uv[t];k+=1
    if smooth:me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    o=bpy.data.objects.new(name,me);S.collection.objects.link(o);me.materials.append(m);OBJ.append(o)
    if solid:
        q=o.modifiers.new('s','SOLIDIFY');q.thickness=solid;q.offset=1
    if sub:q=o.modifiers.new('sub','SUBSURF');q.levels=q.render_levels=sub
    return o
def skinmat(tone,lip,red='#a03a28',rough=.42):
    m=pm('skin',tone,rough);n=N(m);p=n.p;p.inputs['Subsurface Weight'].default_value=.18;p.inputs['Subsurface Radius'].default_value=(1,.35,.18);p.inputs['Subsurface Scale'].default_value=.012;p.inputs['Specular IOR Level'].default_value=.45
    a=n.noise(9,5);b=n.noise(70,3);r=n.ramp(a.outputs[0],[(.3,0),(.75,1)])
    mx=n.a('Mix',data_type='RGBA');mx.inputs[6].default_value=(*lin(tone),1);t=np.array(lin(tone));mx.inputs[7].default_value=(*(t*.62+np.array(lin(red))*.22),1);sc=n.a('Math',operation='MULTIPLY');sc.inputs[1].default_value=.42;n.l(r.outputs[0],sc.inputs[0]);n.l(sc.outputs[0],mx.inputs[0])
    tx=n.a('TexImage');tx.image=bpy.data.images.load(D+'textures/mpfb_lips.jpg');tx.image.colorspace_settings.name='Non-Color';uv=n.a('UVMap');n.l(uv.outputs[0],tx.inputs[0])
    m2=n.a('Mix',data_type='RGBA');m2.inputs[7].default_value=(*lin(lip),1);k=n.a('Math',operation='MULTIPLY');k.inputs[1].default_value=.8;n.l(tx.outputs[0],k.inputs[0]);n.l(k.outputs[0],m2.inputs[0]);n.l(mx.outputs[2],m2.inputs[6]);n.l(m2.outputs[2],p.inputs['Base Color'])
    rr=n.a('MapRange');rr.inputs[3].default_value=rough-.08;rr.inputs[4].default_value=rough+.12;n.l(b.outputs[0],rr.inputs[0]);n.l(rr.outputs[0],p.inputs['Roughness'])
    f=n.noise(900,2);b1=n.bump(f.outputs[0],.12,.0006);n.bump(a.outputs[0],.1,.002,b1);return m
def hairmat(col,rough=.42,tip=None,vary=.35):
    m=pm('hair',col,rough,Specular_IOR_Level=.35,Anisotropic=.6);n=N(m);t=n.t;c=t.nodes.new('ShaderNodeHairInfo');r=t.nodes.new('ShaderNodeValToRGB');e=r.color_ramp.elements;b=np.array(lin(col));e[0].color=(*(b*(1-vary)),1);e[1].color=(*np.minimum(b*(1+vary),1),1);n.l(c.outputs['Random'],r.inputs[0]);src=r.outputs[0]
    if tip:
        q=t.nodes.new('ShaderNodeValToRGB');q.color_ramp.elements[0].position=.4;q.color_ramp.elements[1].position=.8;q.color_ramp.elements[0].color=(0,0,0,1);q.color_ramp.elements[1].color=(1,1,1,1);n.l(c.outputs['Intercept'],q.inputs[0]);x=n.a('Mix',data_type='RGBA');x.inputs[7].default_value=(*lin(tip),1);n.l(q.outputs[0],x.inputs[0]);n.l(src,x.inputs[6]);src=x.outputs[2]
    n.l(src,n.p.inputs['Base Color']);return m
def strands(P,m,r0=.00009,r1=.00003):        # P: strands x points x 3
    P=np.asarray(P,np.float32);n,k,_=P.shape;c=bpy.data.hair_curves.new('h');c.add_curves([k]*n);c.attributes['position'].data.foreach_set('vector',P.reshape(-1));a=c.attributes.new('radius','FLOAT','POINT') if 'radius' not in c.attributes else c.attributes['radius'];a.data.foreach_set('value',np.tile(np.linspace(r0,r1,k,dtype=np.float32),n))
    o=bpy.data.objects.new('h',c);S.collection.objects.link(o);c.materials.append(m);OBJ.append(o);return o
def light(loc,e,sz,c,tgt):
    d=bpy.data.lights.new('l','AREA');d.energy=e;d.size=sz;d.color=c;l=bpy.data.objects.new('l',d);S.collection.objects.link(l);l.location=loc;l.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler();return l
def surf(v,faces,n,rng,keep=None):           # random points on faces, with normals
    T=[];
    for f in faces:
        i=[a for a,_ in f];T.append((i[0],i[1],i[2]))
        if len(i)>3:T.append((i[0],i[2],i[3]))
    T=np.array(T);a,b,c=v[T[:,0]],v[T[:,1]],v[T[:,2]];nr=np.cross(b-a,c-a);ar=np.linalg.norm(nr,axis=1)
    if keep is not None:ar=ar*keep((a+b+c)/3)
    k=rng.choice(len(T),n,p=ar/ar.sum());u,w=rng.random((2,n,1));q=u+w>1;u=np.where(q,1-u,u);w=np.where(q,1-w,w);nr=nr[k]/np.linalg.norm(nr[k],axis=1,keepdims=True);return a[k]+u*(b[k]-a[k])+w*(c[k]-a[k]),nr
def eyemat(c1,c2):
    m=pm('eye','#e8e2dc',.08,**{'Coat_Weight':1.0});n=N(m);g=n.a('NewGeometry');tc=n.a('TexCoord');v=n.a('VectorMath',operation='NORMALIZE');n.l(tc.outputs['Object'],v.inputs[0]);d=n.a('VectorMath',operation='DOT_PRODUCT');d.inputs[1].default_value=(0,-1,0);n.l(v.outputs[0],d.inputs[0]);ac=n.a('Math',operation='ARCCOSINE');n.l(d.outputs['Value'],ac.inputs[0])
    r=n.ramp(ac.outputs[0],[(0,(0,0,0)),(.185,(.002,.002,.002)),(.2,lin(c1)),(.36,lin(c2)),(.455,tuple(x*.35 for x in lin(c2))),(.5,(.62,.55,.5)),(1.,(.7,.6,.56))]);n.l(r.outputs[0],n.p.inputs['Base Color']);return m
def ellip(p,r,m,seg=32):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=seg//2,radius=1,location=p);o=bpy.context.object;o.scale=r if not np.isscalar(r) else (r,)*3;bpy.ops.object.shade_smooth();o.data.materials.append(m);OBJ.append(o);return o
cd=bpy.data.cameras.new('c');cam=bpy.data.objects.new('c',cd);S.collection.objects.link(cam);S.camera=cam
def look(p,t,lens):cam.location=p;cam.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler();cd.lens=lens
def render(path,w,h,smp):S.render.resolution_x=w;S.render.resolution_y=h;S.cycles.samples=smp;S.render.filepath=path;bpy.ops.render.render(write_still=True)
