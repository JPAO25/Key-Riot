import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/';os.makedirs(HERE+'build',exist_ok=True)
import bpy, math
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=48;S.cycles.use_denoising=True
S.render.film_transparent=True;S.view_settings.view_transform='Standard';S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGBA'
W=bpy.data.worlds.new('w');S.world=W;W.use_nodes=True
b=W.node_tree.nodes.get('Background') or W.node_tree.nodes.new('ShaderNodeBackground');o=W.node_tree.nodes.get('World Output') or W.node_tree.nodes.new('ShaderNodeOutputWorld')
W.node_tree.links.new(b.outputs[0],o.inputs[0]);b.inputs[0].default_value=(.25,.25,.3,1);b.inputs[1].default_value=.7
def mat(c,r=.3,me=0,e=0):
    m=bpy.data.materials.new('m');m.use_nodes=True;p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=r;p.inputs['Metallic'].default_value=me
    p.inputs['Coat Weight'].default_value=.6
    if e:p.inputs['Emission Color'].default_value=(*c,1);p.inputs['Emission Strength'].default_value=e
    return m
def lin(h): return tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in(1,3,5))
COL=['#ff2f6d','#1fb6ff','#58e04a','#ffa21f']
def lamp(loc,e,sz):
    d=bpy.data.lights.new('l','AREA');d.energy=e;d.size=sz;l=bpy.data.objects.new('l',d);S.collection.objects.link(l);l.location=loc;l.rotation_euler=(-Vector(loc)).to_track_quat('-Z','Y').to_euler()
lamp((-2.5,-2,4),170,1.6);lamp((2.5,3,3),130,1.2)
cd=bpy.data.cameras.new('c');cam=bpy.data.objects.new('c',cd);S.collection.objects.link(cam);S.camera=cam
def cur(pts,z,ext,bev,m,holes=()):
    c=bpy.data.curves.new('c','CURVE');c.dimensions='2D';c.fill_mode='BOTH';c.extrude=ext;c.bevel_depth=bev;c.bevel_resolution=4
    for P in(pts,*holes):
        s=c.splines.new('POLY');s.points.add(len(P)-1)
        for q,p in zip(s.points,P):q.co=(*p,0,1)
        s.use_cyclic_u=True
    ob=bpy.data.objects.new('o',c);S.collection.objects.link(ob);ob.location.z=z;c.materials.append(m);objs.append(ob);return ob
def rr(w,r,n=10):
    P=[]
    for k,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        for i in range(n+1):
            a=math.pi/2*(k+i/n);P.append((sx*(w-r)+r*math.cos(a),sy*(w-r)+r*math.sin(a)))
    return P
def arrow(lane,s=1):
    P=[(0,.56),(-.56,0),(-.22,0),(-.22,-.5),(.22,-.5),(.22,0),(.56,0)]
    a={0:math.pi/2,1:math.pi,2:0,3:-math.pi/2}[lane]
    return [(s*(x*math.cos(a)-y*math.sin(a)),s*(x*math.sin(a)+y*math.cos(a))) for x,y in P]
objs=[]
def clear():
    for x in objs:bpy.data.objects.remove(x)
    objs.clear()
def go(n,w,h):
    S.render.resolution_x=w;S.render.resolution_y=h;S.render.filepath=HERE+f'build/n_{n}.png';bpy.ops.render.render(write_still=True)
el=math.radians(44);cd.type='ORTHO';cd.ortho_scale=2.3;cam.location=Vector((0,-math.cos(el),math.sin(el)))*8+Vector((0,0,.1));cam.rotation_euler=(math.pi/2-el,0,0)
white=mat((1,1,1),.25,0,.55);dark=mat((.012,.012,.018),.3);chrome=mat((.8,.8,.85),.2,1);steel=mat((.2,.2,.24),.35,1)
clear()
f=bpy.data.fonts.load(HERE+'build/dela.ttf')
def txt(s,loc,size,ms,ext=.16):
    c=bpy.data.curves.new('t','FONT');c.body=s;c.font=f;c.size=size;c.align_x='CENTER';c.extrude=ext;c.bevel_depth=.022;c.bevel_resolution=3
    for m in ms:c.materials.append(m)
    ob=bpy.data.objects.new('t',c);S.collection.objects.link(ob);ob.location=loc;ob.rotation_euler=(math.radians(80),0,0);objs.append(ob);return ob
cd.type='PERSP';cd.lens=40;cam.location=(0,-9,-.9);cam.rotation_euler=(math.radians(95.5),0,0)
lamp((-4,-6,5),900,3);lamp((4,-5,-3),260,3)
txt('KEY RIOT',(0,0,-.62),1.55,[mat(lin('#ffd43a'),.25,0,.25)])
txt('KEY RIOT',(0,.32,-.66),1.57,[mat(lin('#ff2f6d'),.3,0,.15)],.2)
go('logo',1500,430)
