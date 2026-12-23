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
def rr(w,r,n=10,ky=.66):
    P=[]
    for k,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        for i in range(n+1):
            a=math.pi/2*(k+i/n);P.append((sx*(w-r)+r*math.cos(a),sy*(w*ky-r)+r*math.sin(a)))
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

el=math.radians(63);cd.type='ORTHO';cd.ortho_scale=2.1;cam.location=Vector((0,-math.cos(el),math.sin(el)))*8+Vector((0,0,.12));cam.rotation_euler=(math.pi/2-el,0,0)
white=mat((1,1,1),.25,0,.55);dark=mat((.012,.012,.018),.3);chrome=mat((.8,.8,.85),.2,1);gold=mat(lin('#ffc21a'),.18,1,.35)
def star(s):return [(s*(1 if i%2==0 else .45)*math.sin(i*math.pi/5),s*(1 if i%2==0 else .45)*math.cos(i*math.pi/5)) for i in range(10)]
Wd,Ht=384,264
for l,h in enumerate(COL):
    c=lin(h);body=mat(c,.22,0,.45);glow=mat(c,.3,0,1.6);dim=mat(tuple(x*.45 for x in c),.35,0,.12);mid=mat(tuple(x*.3 for x in c),.35,0,.1)
    clear();cur(rr(.92,.24),.0,.06,.06,chrome);cur(rr(.84,.2),.15,.06,.07,body);cur(arrow(l,.8),.27,.03,.03,white);go(f'note{l}',Wd,Ht)
    clear();cur(rr(.92,.24),.0,.06,.06,chrome);cur(rr(.84,.2),.15,.06,.07,body);go(f'gem{l}',Wd,Ht)
    clear();cur(rr(.94,.24),.02,.09,.07,gold);cur(rr(.76,.16),.15,.06,.07,body);cur(star(.5),.27,.03,.03,white);go(f'star{l}',Wd,Ht)
    hole=(rr(.79,.17),)
    clear();cur(rr(.94,.24),.02,.04,.045,chrome,hole);cur(rr(.79,.17),-.03,.02,0,dark);cur(arrow(l,.76),.02,.02,.02,dim);go(f'rec{l}',Wd,Ht)
    clear();cur(rr(.94,.24),.02,.04,.045,chrome,hole);cur(rr(.79,.17),-.03,.02,0,mid);go(f'grec{l}',Wd,Ht)
    clear();cur(rr(.94,.24),.0,.03,.045,glow,hole);cur(rr(.79,.17),-.05,.02,0,mat(tuple(x*.35 for x in c),.3,0,.5));cur(arrow(l,.76),-.01,.02,.02,white);go(f'hit{l}',Wd,Ht)
    clear();cur(rr(.94,.24),.0,.03,.045,glow,hole);cur(rr(.79,.17),-.05,.02,0,mat(c,.3,0,1.0));go(f'ghit{l}',Wd,Ht)
clear();red=mat((1,.03,.02),.3,0,1.6);iron=mat((.03,.03,.035),.35,.8)
pts=[(.62*(1 if i%2==0 else .72)*math.cos(i*math.pi/10)*1.25,.62*(1 if i%2==0 else .72)*math.sin(i*math.pi/10)*.98) for i in range(20)]
cur(pts,.05,.08,.03,iron)
def bar(a):
    P=[(-.4,-.085),(.4,-.085),(.4,.085),(-.4,.085)];return [(x*math.cos(a)-y*math.sin(a),x*math.sin(a)+y*math.cos(a)) for x,y in P]
cur(bar(.75),.18,.03,.02,red);cur(bar(-.75),.182,.03,.02,red);go('trap',Wd,Ht)
