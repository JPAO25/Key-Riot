import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/';os.makedirs(HERE+'build',exist_ok=True)
import sys,random
src=open(HERE+'shapes.py').read().split("black=mat(")[0].split("lamp((-4,-6,5),700")[0];exec(src)
ONLY=[]
S.cycles.samples=48;S.render.film_transparent=False;S.render.image_settings.color_mode='RGB'
cd=bpy.data.cameras.new('c');cam=bpy.data.objects.new('c',cd);S.collection.objects.link(cam);S.camera=cam;cd.lens=50
body=open(HERE+'shapes.py').read();exec("objs=[]\n"+body[body.index("def clear():"):body.index("def go(n):")])
L=[]
def light(loc,e,sz,c=(1,1,1),tgt=(0,0,0)):
    d=bpy.data.lights.new('l','AREA');d.energy=e;d.size=sz;d.color=c;l=bpy.data.objects.new('l',d);S.collection.objects.link(l);l.location=loc;l.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler();L.append(l)
def H(h,r=.35,me=0,e=0): return mat(lin(h),r,me,e)
def scene(camloc,tgt):
    clear()
    for l in L:bpy.data.objects.remove(l)
    L.clear();cam.location=camloc;cam.rotation_euler=(Vector(tgt)-Vector(camloc)).to_track_quat('-Z','Y').to_euler()
def sky(stops,y=14,z=0,size=40):
    m=bpy.data.materials.new('sky');m.use_nodes=True;t=m.node_tree;t.nodes.clear();o=t.nodes.new('ShaderNodeOutputMaterial');e=t.nodes.new('ShaderNodeEmission');r=t.nodes.new('ShaderNodeValToRGB');c=t.nodes.new('ShaderNodeTexCoord');s=t.nodes.new('ShaderNodeSeparateXYZ')
    el=r.color_ramp.elements
    while len(el)<len(stops):el.new(.5)
    for q,(p,h) in zip(el,stops):q.position=p;q.color=(*lin(h),1)
    t.links.new(c.outputs['Generated'],s.inputs[0]);t.links.new(s.outputs['Y'],r.inputs[0]);t.links.new(r.outputs[0],e.inputs[0]);t.links.new(e.outputs[0],o.inputs[0])
    bpy.ops.mesh.primitive_plane_add(size=size,location=(0,y,z),rotation=(math.pi/2,0,0));fin(bpy.context.object,m,False)
def shoot(n):
    if ONLY and n not in ONLY:return
    S.render.resolution_x=S.render.resolution_y=720;S.render.filepath=HERE+f'build/c_{n}.png';bpy.ops.render.render(write_still=True)
def flat(pts,y,depth,m,bev=.03):
    c=bpy.data.curves.new('c','CURVE');c.dimensions='2D';c.fill_mode='BOTH';c.extrude=depth;c.bevel_depth=bev;c.bevel_resolution=3;s=c.splines.new('POLY');s.points.add(len(pts)-1)
    for q,p in zip(s.points,pts):q.co=(*p,0,1)
    s.use_cyclic_u=True;o=bpy.data.objects.new('o',c);S.collection.objects.link(o);o.location.y=y;o.rotation_euler=(math.pi/2,0,0);c.materials.append(m);objs.append(o);return o
def group(n0,loc,rot,sc=1):
    from mathutils import Matrix,Euler
    bpy.context.view_layer.update();M=Matrix.Translation(loc)@Euler(rot).to_matrix().to_4x4()@Matrix.Scale(sc,4)
    for o in objs[n0:]:o.matrix_world=M@o.matrix_world
blk=H('#141018',.5);chrome=mat((.85,.85,.9),.14,1);gold=H('#ffc21a',.2,1);white=H('#fff4e0',.3)

S.render.film_transparent=True;S.render.image_settings.color_mode='RGBA';S.cycles.samples=36;cd.type='ORTHO'
light((-3.5,-6,5),620,2.5,(1,.95,.9),(0,0,1.3));light((4.5,-4,2),330,2,(.75,.8,1),(0,0,1.3));light((0,4,5),600,3,(1,1,1),(0,0,1.3))
# badge coin
clear();cam.location=(0,-9,0);cam.rotation_euler=(math.pi/2,0,0);cd.ortho_scale=2.3;con((0,-.12,0),(0,.12,0),1,1,gold,96);tor((0,-.12,0),.9,.09,gold);con((0,-.14,0),(0,-.12,0),.8,.8,H('#ffd95a',.35,.7),96)
for i in range(24):a=2*math.pi*i/24;ball((math.cos(a)*.9,-.2,math.sin(a)*.9),.035,H('#fff0b0',.2,1))
S.render.resolution_x=S.render.resolution_y=240;S.render.filepath=HERE+'build/h_coin.png';bpy.ops.render.render(write_still=True)
