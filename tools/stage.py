import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/';os.makedirs(HERE+'build',exist_ok=True)
import bpy, math, random, sys
from mathutils import Vector
random.seed(4)
SC=float(sys.argv[1]);SMP=int(sys.argv[2]);ONLY=sys.argv[3].split(',')
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=SMP;S.cycles.use_denoising=True
S.cycles.max_bounces=4;S.cycles.transparent_max_bounces=24
S.render.resolution_x=1920;S.render.resolution_y=1080;S.render.resolution_percentage=int(SC*100)
S.view_settings.view_transform='AgX';S.render.film_transparent=False
W=bpy.data.worlds.new('w');S.world=W;W.use_nodes=True
bg=W.node_tree.nodes.get('Background') or W.node_tree.nodes.new('ShaderNodeBackground')
out=W.node_tree.nodes.get('World Output') or W.node_tree.nodes.new('ShaderNodeOutputWorld')
W.node_tree.links.new(bg.outputs[0],out.inputs[0]);bg.inputs[0].default_value=(.004,.003,.008,1);bg.inputs[1].default_value=1
def mat(name,col=(.05,.05,.05),rough=.4,metal=0,emit=0,ecol=None):
    m=bpy.data.materials.new(name);m.use_nodes=True;b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
    if emit:b.inputs['Emission Color'].default_value=(*(ecol or col),1);b.inputs['Emission Strength'].default_value=emit
    return m
black=mat('black',(.012,.012,.014),.55);floor=mat('floor',(.025,.024,.03),.18);chrome=mat('chrome',(.75,.75,.8),.18,1)
truss=mat('truss',(.5,.5,.55),.35,1);tolex=mat('tolex',(.02,.02,.022),.7);grille=mat('grille',(.10,.085,.07),.8)
shell=mat('shell',(.5,.02,.03),.15);skin=mat('drumhead',(.8,.78,.72),.5);brass=mat('brass',(.9,.6,.2),.22,1);wood=mat('wood',(.45,.16,.03),.2)
crowdm=mat('crowd',(.006,.005,.009),.9)
G={k:[] for k in('beam','wall','spot','crowd','set')}
cur='set'
def reg(o,m=None):
    if m:o.data.materials.append(m)
    G[cur].append(o);return o
def box(loc,sz,m,rot=(0,0,0),bev=.02):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc,rotation=rot);o=bpy.context.object;o.scale=sz
    bpy.ops.object.transform_apply(location=False,rotation=False)
    if bev:
        b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=2
    return reg(o,m)
def cyl(a,b,r,m,r2=None,v=20):
    a,b=Vector(a),Vector(b);d=b-a
    bpy.ops.mesh.primitive_cone_add(vertices=v,radius1=r,radius2=r if r2 is None else r2,depth=d.length,location=(a+b)/2)
    o=bpy.context.object;o.rotation_mode='QUATERNION';o.rotation_quaternion=d.to_track_quat('Z','Y');bpy.ops.object.shade_smooth();return reg(o,m)
def ball(loc,r,m,sc=(1,1,1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12,radius=r,location=loc);o=bpy.context.object;o.scale=sc;bpy.ops.object.shade_smooth();return reg(o,m)
# stage
box((0,4,.6),(22,10,1.2),floor);box((0,-1.05,.62),(22,.06,1.1),black)
for i in range(-5,6): box((i*2,-1.1,.6),(.05,.05,1.1),truss)
box((0,9.3,5),(26,.2,11),black);box((0,6.6,1.5),(6,3.2,.6),floor)
# trusses
def tr(a,b,w=.22):
    a,b=Vector(a),Vector(b);d=(b-a);n=max(2,int(d.length/.55));u=Vector((0,1,0));v=d.normalized().cross(u);c=[(u*x+v*y)*w for x in(-1,1) for y in(-1,1)]
    for q in c: cyl(a+q,b+q,.035,truss,v=8)
    for i in range(n):
        p,q=a+d*i/n,a+d*(i+1)/n
        for x,y in((0,1),(1,3),(3,2),(2,0)): cyl(p+c[x],q+c[y],.016,truss,v=6)
tr((-9.6,1,8.6),(9.6,1,8.6));tr((-9.6,6,8.9),(9.6,6,8.9));tr((-9.6,1,1.2),(-9.6,1,8.6));tr((9.6,1,1.2),(9.6,1,8.6))
# LED wall: glowing equaliser columns + frame
cur='wall'
led=mat('led',(1,1,1),.5,0,3.2)
for i in range(33):
    x=(i-16)*.4;h=1+int(11*(.42+.65*abs(math.sin(i*.55)*math.cos(i*.23+.5)))*(1-.35*abs(i-16)/16))
    for j in range(h): box((x,9.1,3.1+j*.42),(.3,.05,.3),led,bev=0)
cur='set'
for i in range(33):
    for j in range(11): box(((i-16)*.4,9.14,3.1+j*.42),(.3,.03,.3),black,bev=0)
box((0,9.1,2.7),(14,.2,.12),truss);box((0,9.1,8),(14,.2,.12),truss);box((-7,9.1,5.35),(.12,.2,5.4),truss);box((7,9.1,5.35),(.12,.2,5.4),truss)
# amps
def stack(x,y,rz):
    for j in range(2):
        z=1.2+.62+j*1.22
        box((x,y,z),(1.25,.6,1.2),tolex,(0,0,rz),.04)
        f=Vector((math.sin(rz),-math.cos(rz),0));p=Vector((x,y,z))+f*.31
        box(p,(1.1,.03,1.05),grille,(0,0,rz),.01)
        r=Vector((math.cos(rz),math.sin(rz),0))
        for dx in(-.27,.27):
            for dz in(-.27,.27):
                q=p+r*dx+Vector((0,0,dz));cyl(q+f*.012,q+f*.03,.23,tolex);cyl(q+f*.03,q+f*.04,.09,black)
    z=1.2+2.62;box((x,y,z),(1.2,.45,.42),tolex,(0,0,rz),.04);p=Vector((x,y,z))+f*.24;box(p,(1.05,.02,.16),brass,(0,0,rz),.005)
for x in(-7.7,-6.3,-4.9): stack(x,6.3,.12)
for x in(4.9,6.3,7.7): stack(x,6.3,-.12)
# PA line arrays
for sx in(-1,1):
    for j in range(7):
        a=.04+j*.055;box((sx*11.3,-.2-j*j*.012,8.2-j*.72),(1.5,.9,.66),tolex,(a,0,-sx*.1),.04);box((sx*11.3,-.67-j*j*.012,8.2-j*.72),(1.36,.03,.56),grille,(a,0,-sx*.1),0)
    for j in range(3): box((sx*11.3,-.4,.7+j*1.25),(1.6,1.2,1.2),tolex,(0,0,-sx*.1),.05);cyl((sx*11.3,-1.02,.7+j*1.25),(sx*11.3,-1.06,.7+j*1.25),.5,grille)
# drums on riser
def drum(a,b,r):
    cyl(a,b,r,shell,v=40);a,b=Vector(a),Vector(b);d=(b-a).normalized()
    for p,s in((a,-1),(b,1)):
        cyl(p-d*.03,p+d*.03,r*1.05,chrome,v=40);cyl(p,p+d*.035*s,r*.98,skin,v=40)
Z=1.8
drum((0,5.6,Z+.58),(0,6.3,Z+.58),.58);drum((-.42,5.85,Z+1.3),(-.38,5.95,Z+1.62),.28);drum((.42,5.85,Z+1.3),(.38,5.95,Z+1.62),.31)
drum((1.25,6.1,Z+.25),(1.22,6.12,Z+.85),.42);drum((-1.15,6,Z+.65),(-1.13,6.03,Z+.88),.36)
for x,y,z,r,t in((-1.7,5.7,2.15,.5,.25),(1.75,5.7,2.25,.55,-.25),(-1.75,6.3,1.15,.38,0),(.95,6.6,2.5,.42,-.15)):
    cyl((x,y,Z),(x,y,Z+z),.022,chrome,v=8);n=Vector((t,-.25,1)).normalized();p=Vector((x,y,Z+z));cyl(p,p+n*.04,r,brass,r2=.05,v=40)
# mic stands and monitors, guitars
def mic(x,y): cyl((x,y,1.2),(x,y,1.24),.24,black);cyl((x,y,1.2),(x,y,2.7),.02,chrome,v=8);cyl((x,y,2.7),(x+.02,y-.25,2.82),.025,black);ball((x+.02,y-.29,2.84),.06,chrome)
for x in(-3.4,0,3.4): mic(x,1.6);box((x,-.2,1.42),(1.05,.55,.42),tolex,(-.5,0,0),.05)
def guitar(x,y,rz,m):
    n0=len(G['set']);
    for dx,dz,r in((-.0,.35,.27),(.0,.72,.2)): cyl((dx,0,dz),(dx,.09,dz),r,m,v=32)
    box((-.13,.045,.92),(.1,.08,.3),m,(0,-.35,0),.03);box((.13,.045,.9),(.1,.08,.26),m,(0,.35,0),.03)
    box((0,0,1.25),(.07,.06,1.0),wood,bev=.01);box((0,0,1.84),(.13,.05,.24),black);box((0,-.02,.5),(.16,.04,.05),chrome);box((0,-.02,.65),(.16,.04,.05),chrome)
    from mathutils import Matrix
    M=Matrix.Translation((x,y,1.25))@Matrix.Rotation(rz,4,'Z')@Matrix.Rotation(-.18,4,'X')@Matrix.Scale(1.15,4)
    bpy.context.view_layer.update()
    for o in G['set'][n0:]: o.matrix_world=M@o.matrix_world
guitar(-3.9,3.6,.2,mat('g1',(.02,.12,.6),.12));guitar(3.9,3.6,-.2,mat('g2',(.75,.35,.02),.12))
# keyboard
box((-6.6,3.2,2.25),(1.9,.45,.13),black,(0,0,.25));box((-6.62,3.02,2.33),(1.75,.2,.03),skin,(0,0,.25),0)
cyl((-7.2,3.0,1.2),(-6.1,3.4,2.2),.03,chrome,v=8);cyl((-6.1,3.3,1.2),(-7.2,3.1,2.2),.03,chrome,v=8)
# moving heads + beams
def beammat(name,st):
    m=bpy.data.materials.new(name);m.use_nodes=True;t=m.node_tree;t.nodes.clear();L=t.links
    o=t.nodes.new('ShaderNodeOutputMaterial');mx=t.nodes.new('ShaderNodeMixShader');tr_=t.nodes.new('ShaderNodeBsdfTransparent');e=t.nodes.new('ShaderNodeEmission');e.inputs[1].default_value=st
    tc=t.nodes.new('ShaderNodeTexCoord');sp=t.nodes.new('ShaderNodeSeparateXYZ');lw=t.nodes.new('ShaderNodeLayerWeight');lw.inputs[0].default_value=.5
    inv=t.nodes.new('ShaderNodeMath');inv.operation='SUBTRACT';inv.inputs[0].default_value=1
    p=t.nodes.new('ShaderNodeMath');p.operation='POWER';p.inputs[1].default_value=2.2
    q=t.nodes.new('ShaderNodeMath');q.operation='POWER';q.inputs[1].default_value=1.7
    mu=t.nodes.new('ShaderNodeMath');mu.operation='MULTIPLY';k=t.nodes.new('ShaderNodeMath');k.operation='MULTIPLY';k.inputs[1].default_value=.5
    L.new(tc.outputs['Generated'],sp.inputs[0]);L.new(lw.outputs['Facing'],inv.inputs[1]);L.new(inv.outputs[0],p.inputs[0]);L.new(sp.outputs['Z'],q.inputs[0])
    L.new(p.outputs[0],mu.inputs[0]);L.new(q.outputs[0],mu.inputs[1]);L.new(mu.outputs[0],k.inputs[0]);L.new(k.outputs[0],mx.inputs[0])
    L.new(tr_.outputs[0],mx.inputs[1]);L.new(e.outputs[0],mx.inputs[2]);L.new(mx.outputs[0],o.inputs[0]);return m
bm=beammat('beam',1.9);bm2=beammat('beam2',1.7);lens=mat('lens',(1,1,1),.3,0,14)
def head(pos,tgt,grp,bmat,rad,power):
    global cur
    cur='set';p=Vector(pos);d=(Vector(tgt)-p).normalized();cyl(p-d*.25,p+d*.2,.17,black);box(p+Vector((0,0,.3)),(.42,.3,.12),black)
    cur=grp;cyl(p+d*.2,p+d*.23,.13,lens);e=Vector(tgt);o=cyl(e,p+d*.24,rad,bmat,r2=.13,v=48)
    # open the cone ends
    import bmesh
    b=bmesh.new();b.from_mesh(o.data);bmesh.ops.delete(b,geom=[f for f in b.faces if len(f.verts)>4],context='FACES');b.to_mesh(o.data);b.free()
    o.visible_shadow=False;o.visible_diffuse=False
    ld=bpy.data.lights.new('l','SPOT');ld.energy=power;ld.spot_size=2*math.atan(rad/(e-p).length)*1.25;ld.spot_blend=.6;ld.shadow_soft_size=.12
    l=bpy.data.objects.new('l',ld);S.collection.objects.link(l);l.location=p+d*.3;l.rotation_mode='QUATERNION';l.rotation_quaternion=d.to_track_quat('-Z','Y');G[cur].append(l)
for i,x in enumerate((-8.4,-6,-3.6,-1.2,1.2,3.6,6,8.4)): head((x,1,8.2),(x*1.45+(1.5 if i%2 else -1.5),-3.2,.2),'beam',bm,.85,1500)
for i,x in enumerate((-7.2,-4.8,-2.4,0,2.4,4.8,7.2)): head((x,6,8.5),(-x*.55,3.2,1.2),'spot',bm2,.8,1900)
for i,x in enumerate((-9,-7.8,7.8,9)): head((x,7.8,1.5),(x*1.5,5,11.5),'spot',bm2,1.1,200)
# crowd
cur='crowd'
for row in range(5):
    y=-4.4-row*1.15
    for i in range(30):
        x=(i-14.5)*.86+random.uniform(-.25,.25)+(row%2)*.4
        if abs(x)<.4: continue
        h=1.55+random.uniform(-.12,.2)
        ball((x,y,h),.145,crowdm,(.9,1,1.2));ball((x,y,h-.48),.27,crowdm,(1.05,.6,1.1));cyl((x,y,0),(x,y,h-.4),.22,crowdm,v=10)
        r=random.random()
        for sx in((-1,1) if r<.3 else (random.choice((-1,1)),) if r<.68 else ()):
            sh=Vector((x+sx*.25,y,h-.28));el=sh+Vector((sx*random.uniform(.05,.2),-.05,.27));ha=el+Vector((sx*random.uniform(-.12,.1),0,.36))
            cyl(sh,el,.06,crowdm,v=8);cyl(el,ha,.048,crowdm,v=8);ball(ha,.075,crowdm,(.8,.6,1.2))
# fixed dim fill
def area(loc,rot,sz,e,c,grp):
    ld=bpy.data.lights.new('a','AREA');ld.energy=e;ld.size=sz;ld.color=c;l=bpy.data.objects.new('a',ld);S.collection.objects.link(l);l.location=loc;l.rotation_euler=rot;G[grp].append(l)
G['fill']=[];area((0,-6,9),(.9,0,0),9,260,(.75,.8,1),'fill');area((0,3,9.5),(.35,0,0),12,420,(.8,.8,1),'fill')
cd=bpy.data.cameras.new('c');cam=bpy.data.objects.new('c',cd);S.collection.objects.link(cam);S.camera=cam;cam.location=(0,-16.5,11.5);cd.lens=25
cam.rotation_euler=(Vector((0,3.2,2.9))-cam.location).to_track_quat('-Z','Y').to_euler()
def show(vis,hold=()):
    for k,v in G.items():
        for o in v:o.hide_render=k not in vis;o.is_holdout=k in hold
def rend(n,rgba=False,ex=0):
    if ONLY!=['all'] and n not in ONLY:return
    S.view_settings.exposure=ex
    S.render.film_transparent=rgba;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGBA' if rgba else 'RGB'
    S.render.filepath=HERE+f'build/r_{n}.png';bpy.ops.render.render(write_still=True)
show(('set','fill'));rend('base',ex=1.5)
bg.inputs[1].default_value=0
for g in('beam','wall','spot'): show(('set',g));rend(g)
show(('crowd','fill'),());G['fill'][0].hide_render=True;area((0,3,7),(-1.2,0,0),10,900,(1,1,1),'fill');rend('crowd',True)

