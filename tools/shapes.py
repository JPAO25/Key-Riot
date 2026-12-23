import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/';os.makedirs(HERE+'build',exist_ok=True)
import re
src=open(HERE+'logo.py').read().split("lamp((-2.5,-2,4)")[0];exec(src)
S.cycles.samples=40
lamp((-4,-6,5),700,2.5);lamp((4.5,-4,1),420,2);lamp((0,4,5),900,3);lamp((0,-5,-4),130,3)
cd=bpy.data.cameras.new('c');cam=bpy.data.objects.new('c',cd);S.collection.objects.link(cam);S.camera=cam;cam.location=(0,-11,.9);cam.rotation_euler=(math.radians(86),0,0);cd.lens=62
objs=[]
def clear():
    for x in objs:bpy.data.objects.remove(x)
    objs.clear()
def fin(o,m,sm=True):
    o.data.materials.append(m);objs.append(o)
    if sm:bpy.ops.object.shade_smooth()
    return o
def box(l,s,m,r=(0,0,0),b=.08):
    bpy.ops.mesh.primitive_cube_add(size=1,location=l,rotation=r);o=bpy.context.object;o.scale=s;bpy.ops.object.transform_apply(location=False,rotation=False)
    if b:q=o.modifiers.new('b','BEVEL');q.width=b;q.segments=3
    return fin(o,m,False)
def con(a,b,r1,r2,m,v=40):
    a,b=Vector(a),Vector(b);d=b-a;bpy.ops.mesh.primitive_cone_add(vertices=v,radius1=r1,radius2=r2,depth=d.length,location=(a+b)/2)
    o=bpy.context.object;o.rotation_mode='QUATERNION';o.rotation_quaternion=d.to_track_quat('Z','Y');return fin(o,m)
def ball(l,r,m,sc=(1,1,1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40,ring_count=24,radius=r,location=l);o=bpy.context.object;o.scale=sc;return fin(o,m)
def tor(l,R,r,m,rot=(math.pi/2,0,0)):
    bpy.ops.mesh.primitive_torus_add(location=l,rotation=rot,major_radius=R,minor_radius=r,major_segments=48);return fin(bpy.context.object,m)
def go(n):
    S.render.resolution_x=640;S.render.resolution_y=480;S.render.filepath=HERE+f'build/b_{n}.png';bpy.ops.render.render(write_still=True)
def horn(x,z,s,m):
    P=[Vector((x,0,z)),Vector((x+s*.35,0,z+.25)),Vector((x+s*.55,-.05,z+.6)),Vector((x+s*.5,-.15,z+1.0))];R=[.2,.16,.1,.01]
    for i in range(3):con(P[i],P[i+1],R[i],R[i+1],m);ball(P[i],R[i],m)
def arm(sx,up,m,m2):
    sh=Vector((sx*1.45,0,.3));el=Vector((sx*2.15,-.1,.55 if up else -.35));ha=Vector((sx*2.25,-.5,1.55) if up else (sx*1.95,-.6,-1.0))
    ball(sh,.27,m2);con(sh,el,.17,.15,m);ball(el,.21,m2);con(el,ha,.15,.2,m);ball(ha,.34,m2)
    for k in(-1,0,1):con(ha,ha+Vector((k*.24,-.15,.5 if up else -.42)),.1,.02,m2)
black=mat((.02,.02,.024),.55);grey=mat((.16,.16,.19),.35,.8);chrome=mat((.8,.8,.85),.16,1);tooth=mat((.95,.9,.8),.3,0,.15);gold=mat(lin('#ffc21a'),.2,1)
red=mat(lin('#d01030'),.3,0,.1);hot=mat((1,.12,.02),.3,0,7);wood=mat((.3,.09,.025),.25);purple=mat(lin('#5a1fb0'),.3,0,.12);ylw=mat((1,.7,.05),.3,0,6);cyan=mat((.05,.8,1),.3,0,6)
def teeth(w,z,n,up,y=-.72):
    for i in range(n):
        x=(i-(n-1)/2)*w/n;con((x,y,z),(x,y-.02,z+(.24 if up else -.24)),.1,.005,tooth,8)
def brow(z,m,y=-.8,a=.42,dx=.62):
    for s in(-1,1):box((s*dx,y,z),(.95,.16,.17),m,(0,s*-a if 0 else s*a*-1,0),.04)
