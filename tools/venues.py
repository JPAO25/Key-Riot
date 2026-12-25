"""The ten World Tour stages. usage: venues.py NAME|crowd [scale samples [layers]]
Each venue renders as four pictures the game adds together: base (set and sky), beam and spot (moving lights, on alternate beats)
and wall (everything that glows by itself). album.py also builds a venue behind a hero, by setting BACKDROP first."""
import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/';os.makedirs(HERE+'build',exist_ok=True)
import bpy,math,random,sys
from mathutils import Vector,Matrix
VN=globals().get('BACKDROP') or sys.argv[1];COVER='BACKDROP' in globals()
if not COVER:
    SC=float(sys.argv[2]) if len(sys.argv)>2 else .8334;SMP=int(sys.argv[3]) if len(sys.argv)>3 else 24;ONLY=sys.argv[4].split(',') if len(sys.argv)>4 else ['base','beam','wall','spot']
    bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=SMP;S.cycles.use_denoising=True;S.cycles.max_bounces=4;S.cycles.transparent_max_bounces=24
    S.render.resolution_x=1920;S.render.resolution_y=1080;S.render.resolution_percentage=int(SC*100+.5);S.view_settings.view_transform='AgX'
    WV=bpy.data.worlds.new('w');S.world=WV;WV.use_nodes=True;vbg=WV.node_tree.nodes.get('Background') or WV.node_tree.nodes.new('ShaderNodeBackground');vo_=WV.node_tree.nodes.get('World Output') or WV.node_tree.nodes.new('ShaderNodeOutputWorld');WV.node_tree.links.new(vbg.outputs[0],vo_.inputs[0]);vbg.inputs[0].default_value=(.02,.02,.035,1);vbg.inputs[1].default_value=1
VR=random.Random(11);VG={k:[] for k in('set','beam','wall','spot','crowd','fill')};vcur='set'
def vlin(h):return tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in(1,3,5))
_vm={}
def M(col,rough=.6,metal=0,emit=0):
    k=(col,rough,metal,emit)
    if k not in _vm:
        m=bpy.data.materials.new('v');m.use_nodes=True;b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED');b.inputs['Base Color'].default_value=(*vlin(col),1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
        if emit:b.inputs['Emission Color'].default_value=(*vlin(col),1);b.inputs['Emission Strength'].default_value=emit
        _vm[k]=m
    return _vm[k]
def tex(col,col2,kind='noise',scale=4,rough=.8,bump=.3,stretch=(1,1,1),**kw):
    """Planks, bricks, plaster and concrete."""
    m=bpy.data.materials.new('t');m.use_nodes=True;t=m.node_tree;b=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED');N_=t.nodes.new;L=t.links;c=N_('ShaderNodeTexCoord');mp=N_('ShaderNodeMapping');mp.inputs['Scale'].default_value=stretch;L.new(c.outputs['Object'],mp.inputs[0])
    if kind=='brick':
        q=N_('ShaderNodeTexBrick');q.inputs['Scale'].default_value=scale;q.inputs['Color1'].default_value=(*vlin(col),1);q.inputs['Color2'].default_value=(*vlin(col2),1);q.inputs['Mortar'].default_value=(*[x*.35 for x in vlin(col2)],1);mp.inputs['Rotation'].default_value=(math.pi/2,0,0);L.new(mp.outputs[0],q.inputs['Vector']);src=q.outputs['Color'];h=q.outputs['Fac']
    else:
        q=N_('ShaderNodeTexWave' if kind=='wood' else 'ShaderNodeTexNoise');q.inputs['Scale'].default_value=scale;q.inputs['Detail'].default_value=5
        if kind=='wood':q.inputs['Distortion'].default_value=5
        L.new(mp.outputs[0],q.inputs['Vector']);r=N_('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.3;r.color_ramp.elements[1].position=.7;r.color_ramp.elements[0].color=(*vlin(col),1);r.color_ramp.elements[1].color=(*vlin(col2),1);L.new(q.outputs[0],r.inputs[0]);src=r.outputs[0];h=q.outputs[0]
    L.new(src,b.inputs['Base Color']);b.inputs['Roughness'].default_value=rough;u=N_('ShaderNodeBump');u.inputs['Strength'].default_value=bump;u.inputs['Distance'].default_value=.03;L.new(h,u.inputs['Height']);L.new(u.outputs[0],b.inputs['Normal']);return m
def vreg(o,m=None):
    if m:o.data.materials.append(m)
    VG[vcur].append(o);return o
def B(loc,sz,m,rot=(0,0,0),bev=.02):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc,rotation=rot);o=bpy.context.object;o.scale=sz;bpy.ops.object.transform_apply(location=False,rotation=False)
    if bev:q=o.modifiers.new('b','BEVEL');q.width=bev;q.segments=2
    return vreg(o,m)
def Cy(a,b,r,m,r2=None,v=20):
    a,b=Vector(a),Vector(b);d=b-a;bpy.ops.mesh.primitive_cone_add(vertices=v,radius1=r,radius2=r if r2 is None else r2,depth=d.length,location=(a+b)/2);o=bpy.context.object;o.rotation_mode='QUATERNION';o.rotation_quaternion=d.to_track_quat('Z','Y');bpy.ops.object.shade_smooth();return vreg(o,m)
def Ba(loc,r,m,sc=(1,1,1),seg=20):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=seg*3//5,radius=r,location=loc);o=bpy.context.object;o.scale=sc;bpy.ops.object.shade_smooth();return vreg(o,m)
def To(loc,R,r,m,rot=(math.pi/2,0,0),seg=64):
    bpy.ops.mesh.primitive_torus_add(location=loc,rotation=rot,major_radius=R,minor_radius=r,major_segments=seg,minor_segments=10);bpy.ops.object.shade_smooth();return vreg(bpy.context.object,m)
def Tu(pts,r,m,cyc=False,taper=None):
    c=bpy.data.curves.new('t','CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=3;s_=c.splines.new('POLY');s_.points.add(len(pts)-1)
    for i,(q,p) in enumerate(zip(s_.points,pts)):q.co=(*map(float,p),1);q.radius=taper(i/(len(pts)-1)) if taper else 1
    s_.use_cyclic_u=cyc;o=bpy.data.objects.new('t',c);S.collection.objects.link(o);return vreg(o,m)
def Me(V,Fc,m,sm=False):
    me=bpy.data.meshes.new('m');me.from_pydata([tuple(map(float,v)) for v in V],[],Fc);o=bpy.data.objects.new('m',me);S.collection.objects.link(o)
    if sm:me.polygons.foreach_set('use_smooth',[True]*len(Fc))
    return vreg(o,m)
def quads(Q,m):                                             # many little upright panes in one mesh: (x,y,z,w,h)
    V=[];Fc=[]
    for x,y,z,w,h in Q:n=len(V);V+=[(x-w/2,y,z-h/2),(x+w/2,y,z-h/2),(x+w/2,y,z+h/2),(x-w/2,y,z+h/2)];Fc.append((n,n+1,n+2,n+3))
    return Me(V,Fc,m) if V else None
def Pl(O,y,th,m,holes=()):                                  # flat cut-out in the x-z plane
    c=bpy.data.curves.new('p','CURVE');c.dimensions='2D';c.fill_mode='BOTH';c.extrude=th;c.bevel_depth=.01
    for pts in(O,*holes):
        s_=c.splines.new('POLY');s_.points.add(len(pts)-1);s_.use_cyclic_u=True
        for q,p in zip(s_.points,pts):q.co=(*p,0,1)
    o=bpy.data.objects.new('p',c);S.collection.objects.link(o);o.rotation_euler=(math.pi/2,0,0);o.location=(0,y,0);return vreg(o,m)
def arch(cx,z0,w,h,n=14):return [(cx-w/2,z0),(cx-w/2,z0+h-w/2)]+[(cx-math.cos(a)*w/2,z0+h-w/2+math.sin(a)*w/2) for a in [math.pi*i/n for i in range(1,n)]]+[(cx+w/2,z0+h-w/2),(cx+w/2,z0)]
def sky(stops,y=70,size=190,z=20):
    m=bpy.data.materials.new('sky');m.use_nodes=True;t=m.node_tree;t.nodes.clear();N_=t.nodes.new;o=N_('ShaderNodeOutputMaterial');e=N_('ShaderNodeEmission');r=N_('ShaderNodeValToRGB');c=N_('ShaderNodeTexCoord');s=N_('ShaderNodeSeparateXYZ');el=r.color_ramp.elements;r.color_ramp.interpolation='EASE'
    while len(el)<len(stops):el.new(.5)
    for q,(p,h) in zip(el,stops):q.position=p;q.color=(*vlin(h),1)
    t.links.new(c.outputs['UV'],s.inputs[0]);t.links.new(s.outputs['Y'],r.inputs[0]);t.links.new(r.outputs[0],e.inputs[0]);t.links.new(e.outputs[0],o.inputs[0]);bpy.ops.mesh.primitive_plane_add(size=size,location=(0,y,z),rotation=(math.pi/2,0,0));o=vreg(bpy.context.object,m);o.visible_shadow=False;return o
def stars(n,y=68,z0=16,z1=60):quads([(VR.uniform(-75,75),y,VR.uniform(z0,z1),.12,.12) for _ in range(n)],M('#dfe6ff',.5,0,3))
black=M('#0c0c0e',.55);chrome=M('#c8c8d0',.18,1);trs=M('#85858c',.35,1);tol=M('#101012',.7);gri=M('#2a2622',.85);skinm=M('#d8d2c6',.5);brs=M('#d9a24a',.25,1)
def truss(a,b,w=.2,m=None):
    m=m or trs;a,b=Vector(a),Vector(b);d=b-a;n=max(2,int(d.length/.6));u=Vector((0,1,0));v=d.normalized().cross(u);c=[(u*x+v*y)*w for x in(-1,1) for y in(-1,1)]
    for q in c:Cy(a+q,b+q,.035,m,v=6)
    for i in range(n):
        p,q=a+d*i/n,a+d*(i+1)/n
        for x,y in((0,1),(1,3),(3,2),(2,0)):Cy(p+c[x],q+c[y],.016,m,v=5)
def amps(x,y,rz,n=2,col=tol,plate_=None):
    f=Vector((math.sin(rz),-math.cos(rz),0));r=Vector((math.cos(rz),math.sin(rz),0))
    for j in range(n):
        z=1.82+j*1.22;B((x,y,z),(1.25,.6,1.2),col,(0,0,rz),.04);p=Vector((x,y,z))+f*.31;B(p,(1.1,.03,1.05),gri,(0,0,rz),.01)
        for dx in(-.27,.27):
            for dz in(-.27,.27):q=p+r*dx+Vector((0,0,dz));Cy(q+f*.012,q+f*.03,.23,tol);Cy(q+f*.03,q+f*.04,.09,black)
    z=1.2+n*1.22+.2;B((x,y,z),(1.2,.45,.42),col,(0,0,rz),.04);B(Vector((x,y,z))+f*.24,(1.05,.02,.16),plate_ or brs,(0,0,rz),.005)
def drums(shell,Z=1.8,y0=5.2,riser=black,trim=None):
    B((0,y0+.9,1.5),(5.4,3.0,.6),riser)
    if trim:B((0,y0-.62,1.76),(5.4,.05,.07),trim,bev=0)
    def dr(a,b,r):
        Cy(a,b,r,shell,v=36);a,b=Vector(a),Vector(b);d=(b-a).normalized()
        for p,s in((a,-1),(b,1)):Cy(p-d*.03,p+d*.03,r*1.05,chrome,v=36);Cy(p,p+d*.035*s,r*.98,skinm,v=36)
    y=y0-.4;dr((0,y+.4,Z+.58),(0,y+1.1,Z+.58),.58);dr((-.42,y+.65,Z+1.3),(-.38,y+.75,Z+1.62),.28);dr((.42,y+.65,Z+1.3),(.38,y+.75,Z+1.62),.31);dr((1.25,y+.9,Z+.25),(1.22,y+.92,Z+.85),.42);dr((-1.15,y+.8,Z+.65),(-1.13,y+.83,Z+.88),.36)
    for x,yy,z,r,t in((-1.7,.5,2.0,.5,.25),(1.75,.5,2.1,.55,-.25),(-1.75,1.1,1.15,.38,0),(.95,1.4,2.3,.42,-.15)):Cy((x,y+yy,Z),(x,y+yy,Z+z),.022,chrome,v=8);n=Vector((t,-.25,1)).normalized();p=Vector((x,y+yy,Z+z));Cy(p,p+n*.04,r,brs,r2=.05,v=36)
def monitors():
    for x in(-5.2,-2.6,2.6,5.2):B((x,-.45,1.38),(1.0,.5,.38),tol,(-.5,0,0),.05)
def deck(floor,front,w=24):B((0,4,.6),(w,10,1.2),floor);B((0,-1.05,.62),(w,.08,1.1),front)
def pa(y=0):
    for sx in(-1,1):
        for j in range(6):a=.04+j*.055;B((sx*12.4,y-j*j*.012,8.4-j*.72),(1.5,.9,.66),tol,(a,0,-sx*.1),.04);B((sx*12.4,y-.47-j*j*.012,8.4-j*.72),(1.36,.03,.56),gri,(a,0,-sx*.1),0)
def bmat(col,st):
    m=bpy.data.materials.new('beam');m.use_nodes=True;t=m.node_tree;t.nodes.clear();L=t.links;N_=t.nodes.new;o=N_('ShaderNodeOutputMaterial');mx=N_('ShaderNodeMixShader');tr_=N_('ShaderNodeBsdfTransparent');e=N_('ShaderNodeEmission');e.inputs[0].default_value=(*vlin(col),1);e.inputs[1].default_value=st;tc=N_('ShaderNodeTexCoord');sp=N_('ShaderNodeSeparateXYZ');lw=N_('ShaderNodeLayerWeight');lw.inputs[0].default_value=.5
    def mt(op,a,b):
        q=N_('ShaderNodeMath');q.operation=op
        for i,v in enumerate((a,b)):L.new(v,q.inputs[i]) if hasattr(v,'node') else setattr(q.inputs[i],'default_value',v)
        return q.outputs[0]
    f=mt('MULTIPLY',mt('MULTIPLY',mt('POWER',mt('SUBTRACT',1,lw.outputs['Facing']),2.2),mt('POWER',sp.outputs['Z'],1.7)),.5);L.new(tc.outputs['Generated'],sp.inputs[0]);L.new(f,mx.inputs[0]);L.new(tr_.outputs[0],mx.inputs[1]);L.new(e.outputs[0],mx.inputs[2]);L.new(mx.outputs[0],o.inputs[0]);return m
def head(pos,tgt,grp,col,rad=.85,power=1500,st=1.9,body=True):
    """A moving light: its housing belongs to the set, its beam and pool of light to a layer."""
    global vcur
    keep=vcur;p=Vector(pos);e=Vector(tgt);d=(e-p).normalized();vcur='set'
    if body:Cy(p-d*.25,p+d*.2,.17,black)
    vcur=grp;Cy(p+d*.2,p+d*.23,.13,M(col,.3,0,12));k=(col,st)
    if k not in _vm:_vm[k]=bmat(col,st)
    o=Cy(e,p+d*.24,rad,_vm[k],r2=.13,v=40)
    import bmesh
    b=bmesh.new();b.from_mesh(o.data);bmesh.ops.delete(b,geom=[f for f in b.faces if len(f.verts)>4],context='FACES');b.to_mesh(o.data);b.free();o.visible_shadow=o.visible_diffuse=o.visible_glossy=False
    ld=bpy.data.lights.new('l','SPOT');ld.energy=power;ld.color=vlin(col);ld.spot_size=2*math.atan(rad/(e-p).length)*1.3;ld.spot_blend=.6;ld.shadow_soft_size=.12;l=bpy.data.objects.new('l',ld);S.collection.objects.link(l);l.location=p+d*.3;l.rotation_mode='QUATERNION';l.rotation_quaternion=d.to_track_quat('-Z','Y');VG[grp].append(l);vcur=keep
def lamp(loc,e,col,sz=.3,grp=None):
    ld=bpy.data.lights.new('p','POINT');ld.energy=e;ld.color=vlin(col);ld.shadow_soft_size=sz;l=bpy.data.objects.new('p',ld);S.collection.objects.link(l);l.location=loc;VG[grp or vcur].append(l)
def area(loc,tgt,sz,e,col,grp='fill'):
    ld=bpy.data.lights.new('a','AREA');ld.energy=e;ld.size=sz;ld.color=vlin(col);l=bpy.data.objects.new('a',ld);S.collection.objects.link(l);l.location=loc;l.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler();VG[grp].append(l)
def rig(c1,c2,z=8.7,y=1.2,n=8,c3=None):
    """The standard pattern of moving lights, in the venue's colours."""
    for i in range(n):x=(i-(n-1)/2)*18/n;head((x,y,z-.4),(x*1.35+(1.5 if i%2 else -1.5),-2.4,1.2),'beam',c1 if i%2 else (c3 or c1),.85,1500)
    for i in range(n-1):x=(i-(n-2)/2)*17/n;head((x,6.4,z-.2),(-x*.6,2.4,1.2),'spot',c2,.8,1700)
def bulbs(P,col,r=.055,e=14,wire=True):
    """Festoon lights: the wire is part of the set, the bulbs glow in the wall layer."""
    global vcur
    keep=vcur
    if wire:vcur='set';Tu(P,.012,black)
    vcur='wall';V=[];Fc=[];o0=[(1,0,0),(0,1,0),(-1,0,0),(0,-1,0),(0,0,1),(0,0,-1)];f0=[(0,1,4),(1,2,4),(2,3,4),(3,0,4),(1,0,5),(2,1,5),(3,2,5),(0,3,5)]
    for p in P:n=len(V);V+=[(p[0]+a*r,p[1]+b*r,p[2]-r*1.4+c*r*1.3) for a,b,c in o0];Fc+=[tuple(n+i for i in f) for f in f0]
    Me(V,Fc,M(col,.5,0,e));vcur=keep
def swag(a,b,drop,n):a,b=Vector(a),Vector(b);return [tuple(a.lerp(b,i/n)-Vector((0,0,drop*4*(i/n)*(1-i/n)))) for i in range(n+1)]
def flame(p,s=1,col='#ff8a2a'):
    global vcur
    keep=vcur;vcur='wall';Ba((p[0],p[1],p[2]+.16*s),.13*s,M('#ffb04a',.5,0,14),(1,1,1.9),12);Ba((p[0],p[1],p[2]+.10*s),.16*s,M(col,.5,0,6),(1,1,1.3),12);lamp((p[0],p[1]-.3,p[2]+.4),70*s,col);vcur=keep
def neon(P,col,r=.045,e=9,y=None):
    global vcur
    keep=vcur;vcur='wall';Tu([(p[0],y,p[1]) if y is not None else p for p in P],r,M(col,.5,0,e));vcur=keep
def skyline(y,n,hm,dens,seed,step=3.4,cols=('#ffc46a','#ffdca0','#a8c8ff'),base=-6,gap=0,body='#0b0d14'):
    global vcur
    R_=random.Random(seed);Q=[[] for _ in cols];keep=vcur
    for i in range(n):
        w=R_.uniform(.62,1.1)*step;x=(i-n/2+.5)*step+R_.uniform(-.2,.2)*step;h=R_.uniform(.35,1)*hm
        if abs(x)<gap:continue
        vcur='set';B((x,y,h/2+base),(w,2.5,h),M(body,.7),bev=0);k=step/8
        for a in range(int((w-.3)/k)):
            for b in range(int((h-.6)/(k*1.4))):
                if R_.random()<dens:Q[R_.randrange(len(cols))].append((x-w/2+.25+a*k+k*.3,y-1.27,base+.5+b*k*1.4,k*.55,k*.75))
    vcur='wall'
    for c,q in zip(cols,Q):quads(q,M(c,.5,0,2.6))
    vcur=keep
def palm(x,y,h,lean,s,z=0):
    tr_=M('#2a1a10',.9);lf=M('#143020',.55);Q=[Vector((x+lean*t**1.7,y,z+h*t)) for t in [i/20 for i in range(21)]];Tu(Q,.14*s,tr_,taper=lambda t:1-.45*t);top=Q[-1];V=[];Fc=[]
    for i in range(15):
        a=i*2*math.pi/15+VR.uniform(-.15,.15);R=VR.uniform(1.9,2.6)*s;up=VR.uniform(.25,.75);P_=[top+Vector((math.cos(a)*R*t,math.sin(a)*R*t,(up*math.sin(t*2.4)-1.15*t*t)*s)) for t in [q/25 for q in range(26)]];Tu(P_,.016*s,lf)
        for j in range(2,25):
            t=j/25;d=(P_[j]-P_[j-1]).normalized();side=d.cross(Vector((0,0,1))).normalized()
            for sg in(-1,1):L_=.62*s*max(.01,math.sin(math.pi*min(1,t*.9+.12)))**.7;n=len(V);V+=[P_[j]-d*.03,P_[j]+d*.035,P_[j]+side*sg*L_*.8+d*L_*.45+Vector((0,0,-L_*.38))];Fc.append((n,n+1,n+2))
    Me(V,Fc,lf)
def flag(P,cols,w=.5,h=.42,wall=False):
    """Bunting along a line: cut paper with holes."""
    for i,p in enumerate(P):
        c=cols[i%len(cols)];x,y,z=p;O=[(x-w*.45,z)]+[(x-w*.45+w*.9*k/6,z-h*(1 if k%2 else .84)) for k in range(7)]+[(x+w*.45,z)];H=[[(x+dx*w+math.cos(a)*.055*w*1.3,z-h*.42+dz*h+math.sin(a)*.055*w*1.3) for a in [q*math.pi/3 for q in range(6)]] for dx,dz in((-.22,0),(.22,0),(0,.16),(0,-.16),(0,0))];Pl(O,y,.002,M(c,.7,0,.05),H)
# ---------------------------------------------------------------- the stops
def honolulu():
    sky([(0,'#0a2830'),(.395,'#ff6a24'),(.42,'#ffb25a'),(.47,'#e8705a'),(.56,'#7a4a7c'),(.72,'#22264e'),(1,'#0a0e24')]);m=tex('#04262c','#0c4a50',scale=.5,rough=.14,bump=.9,stretch=(1,3,1));bpy.ops.mesh.primitive_plane_add(size=160,location=(0,86,.2));vreg(bpy.context.object,m)
    global vcur
    vcur='wall';Cy((9,66,5.2),(9,65.8,5.2),4.2,M('#ffc070',.5,0,3),v=64);vcur='set'
    Pl([(-60,0),(-46,5),(-36,9.5),(-30,8.6),(-22,11),(-15,6),(-6,2.4),(2,0)],62,.2,M('#1a1a30',.9))
    wd=tex('#6a4426','#3e2412','wood',.9,.45,.3,(.3,3,1));deck(wd,tex('#7a5a34','#4a3218','wood',3,.8,.4,(1,1,.2)));bam=tex('#a88848','#6a4c20','noise',3,.5,.2)
    for x in(-10.4,10.4):[Cy((x+d,1.2,1.2),(x+d,1.2,9),.12,bam,v=12) for d in(-.28,0,.28)];[To((x,1.2,z),.42,.04,M('#3a2814',.9),(0,0,0)) for z in(2,4.4,6.8,8.6)]
    for z in(8.7,9.0,9.3):Cy((-11.4,1.2,z),(11.4,1.2,z),.12,bam,v=12)
    th=tex('#8a6a34','#4a3414','wood',5,.95,1.,(2,1,.3))                           # thatched fringe
    for i in range(46):x=(i-22.5)*.5;B((x,1.05,8.55-.12*(i%3)),(.52,.12,1.0+.16*(i%2)),th,(.12,0,VR.uniform(-.1,.1)),.02)
    for i,(x,c,c2) in enumerate(((-7.9,'#e8462a','#ffd23f'),(-6.9,'#1fa8a0','#f4efe0'),(6.9,'#ffb01f','#d8386a'),(7.9,'#2a6ad8','#f4efe0'))):O=[(x+.36*math.sin(t)*(1-.12*math.cos(t)),3.15+1.9*math.cos(t)) for t in [q*math.pi/16 for q in range(32)]];Pl(O,6.4+i%2*.1,.04,M(c,.25));Pl([(x+(p-x)*.28,3.15+(q-3.15)*.94) for p,q in O],6.34+i%2*.1,.005,M(c2,.3))
    drums(M('#0f8a86',.2),riser=wd,trim=bam)
    for x,y in((-9.4,-.3),(9.4,-.3),(-4.6,7.8),(4.6,7.8),(-9.2,6),(9.2,6)):Cy((x,y,1.2),(x,y,3.5),.05,bam,v=8);Cy((x,y,3.5),(x,y,3.8),.10,M('#2a1a0c',.8),.17);flame((x,y,3.8),1.3)
    for a,b in(((-10.4,1.2,8.6),(0,5.5,7.6)),((10.4,1.2,8.6),(0,5.5,7.6)),((-10.4,1.2,7.9),(-3,8,6.6)),((10.4,1.2,7.9),(3,8,6.6))):bulbs(swag(a,b,1.1,22),'#ffc46a')
    for x,y,h,l,s in((-13,8,11,2.4,2),(13.5,9,12,-2.6,2.1),(-17,16,13,3,2.3),(18,18,14,-2,2.4),(-8.5,24,10,-1.6,2)):palm(x,y,h,l,s)
    rig('#ff8a4a','#20c8b8',c3='#ff4f7a');area((0,-9,8),(0,3,3),9,480,'#ffd0a0');area((0,20,9),(0,3,2),12,900,'#ff8a4a')
def nashville():
    pk=tex('#6a3a1e','#33190b','wood',.55,.75,.5,(3.4,1,.12));sky([(0,'#0a0a18'),(.42,'#4a2450'),(.55,'#1a1a3c'),(1,'#05060f')]);stars(160);deck(tex('#5a3a22','#2e1c0e','wood',.9,.35,.3,(.3,3,1)),pk)
    global vcur
    Me([(-13,9.6,0),(13,9.6,0),(13,9.6,8),(0,9.6,13.5),(-13,9.6,8)],[(0,1,2,3,4)],pk)          # barn end wall
    for i in range(27):B(((i-13)*1.0,9.5,4.2),(.05,.08,8.4),M('#1c0e06',.9),bev=0)
    for sx in(-1,1):B((sx*6.6,9.3,11.0),(14.8,.5,.45),M('#d8cbb8',.8),(0,sx*.399,0));B((sx*12.8,9.2,4),(.5,.6,8),M('#3a2010',.8));B((sx*8.2,9.35,3.2),(4.4,.2,.28),M('#d8cbb8',.8),(0,sx*.75,0));B((sx*8.2,9.35,3.2),(4.4,.2,.28),M('#d8cbb8',.8),(0,-sx*.75,0));[B((sx*8.2+q,9.32,3.2),(.26,.22,4),M('#d8cbb8',.8)) for q in(-1.9,1.9)];[B((sx*8.2,9.32,3.2+q),(4,.22,.26),M('#d8cbb8',.8)) for q in(-1.9,1.9)]
    # neon guitar and star
    B((0,9.2,7.3),(7.8,.2,5.0),M('#120a10',.6));O=[(-1.9,5.5),(-2.4,6.2),(-2.1,7.0),(-1.5,7.1),(-1.2,7.5),(-.8,7.9),(-.2,7.6),(-.1,7.0),(-.5,6.6),(-.45,6.1),(-.9,5.5),(-1.9,5.5)];neon(O,'#ff3a5a',.06,9,9.0);neon([(-.45,7.35),(2.0,9.1),(2.35,9.0),(2.5,9.35),(2.0,9.6),(1.75,9.4),(-.65,7.65)],'#ffb52e',.055,9,9.0);To((-1.35,9.0,6.4),.34,.045,M('#ffd070',.5,0,9));VG['wall'].append(VG['set'].pop())
    neon([(1.7+(.95 if i%2==0 else .40)*math.sin(i*math.pi/5),6.6+(.95 if i%2==0 else .40)*math.cos(i*math.pi/5)) for i in range(11)],'#4fc8ff',.055,9,9.0)
    bulbs([(x,9.05,z) for z in(4.8,9.8) for x in [(-3.9+i*.39) for i in range(21)]]+[(x,9.05,4.8+i*.42) for x in(-3.9,3.9) for i in range(1,12)],'#ffd890',.07,10,False)
    hay=tex('#c09a48','#7a5a20','wood',7,.95,1.,(1,1,2))
    for x,y,z,r in((-8.6,6.6,1.65,.1),(-7.0,7.0,1.65,-.1),(-7.9,6.8,2.55,.0),(8.6,6.6,1.65,-.1),(7.0,7.0,1.65,.1),(7.9,6.8,2.55,.05),(-10.2,1.2,1.65,.3),(10.2,1.2,1.65,-.3)):B((x,y,z),(1.55,.9,.88),hay,(0,0,r),.06)
    for sx in(-1,1):
        x=sx*5.0;To((x,7.2,2.55),1.3,.085,M('#3a2412',.8));Ba((x,7.2,2.55),.22,M('#5a3a1c',.7));[Cy((x,7.2,2.55),(x+math.cos(a)*1.3,7.2,2.55+math.sin(a)*1.3),.05,M('#4a2e16',.8),v=8) for a in [q*math.pi/6 for q in range(12)]]
    drums(M('#7a1a18',.2),riser=pk);amps(-3.6,6.4,.1,1,M('#c8a468',.8));amps(3.6,6.4,-.1,1,M('#c8a468',.8));monitors()
    for i in range(6):y=8.8-i*1.7;bulbs(swag((-12,y,8.3),(12,y,8.3),1.4,30),'#ffcf80')
    for x in(-11.5,11.5):truss((x,1,1.2),(x,1,9.2))
    truss((-11.5,1,9.2),(11.5,1,9.2));rig('#ffb050','#ff5a3a',9.2,c3='#ffe0b0');area((0,-9,8),(0,4,4),9,620,'#ffd8a8')
def neworleans():
    sky([(0,'#0a0818'),(.4,'#3a1a5a'),(.6,'#141034'),(1,'#04040e')]);stars(120);global vcur
    deck(tex('#241c30','#120e1a','noise',2,.22,.1),M('#1a1024',.6),24);cols=[('#7a3a34','#5a2824'),('#3a5a62','#284048'),('#8a6a3a','#6a4c26')];ir=M('#0c0c10',.45,.6)
    for (cx,w),(a,b) in zip(((-9,8.2),(0,9.6),(9,8.2)),cols):
        B((cx,10,5),(w,.6,11.4),tex(a,b,'brick',1.4,.85,.4));B((cx,9.6,10.6),(w+.1,.7,.4),M('#b8a894',.7))
        n=4 if w>9 else 3
        for f in(0,1):
            z0=1.3+f*4.3
            for i in range(n):
                x=cx+(i-(n-1)/2)*w/n;O=arch(x,z0+.2,1.15,2.9);vcur='set';Pl([(p+(p-x)*.16,q+(.12 if q>z0+.3 else 0)) for p,q in O],9.62,.05,M('#c8b8a0',.7));vcur='wall';Pl(O,9.54,.01,M(('#ffb04a','#ff9a3a','#c87aff')[(i+f)%3],.5,0,.7));vcur='set';B((x,9.48,z0+1.6),(.06,.04,2.9),ir,bev=0);[B((x,9.48,z0+q),(1.15,.04,.05),ir,bev=0) for q in(.9,1.7,2.4)]
                for sg in(-1,1):B((x+sg*.86,9.5,z0+1.55),(.46,.07,2.5),M('#1e4a3e',.7),bev=.01);[B((x+sg*.86,9.45,z0+.5+q*.24),(.40,.03,.05),M('#123028',.8),(.4,0,0),0) for q in range(10)]
            if f:                                                 # iron lace balcony
                z=z0;B((cx,8.6,z-.1),(w,2.0,.16),M('#2a2226',.8));B((cx,7.62,z+1.15),(w,.07,.07),ir,bev=0);B((cx,7.62,z+.12),(w,.07,.07),ir,bev=0);k=int(w/.42)
                for i in range(k):
                    x=cx-w/2+(i+.5)*w/k;To((x,7.62,z+.64),.17,.022,ir,seg=20);To((x,7.62,z+.98),.09,.018,ir,seg=16);To((x,7.62,z+.30),.09,.018,ir,seg=16);Cy((x+w/k/2,7.62,z+.1),(x+w/k/2,7.62,z+1.15),.018,ir,v=6)
                for x in(cx-w/2+.15,cx+w/2-.15):Cy((x,7.62,1.2),(x,7.62,z+3.6),.06,ir,v=10)
                B((cx,7.62,z+3.5),(w,.08,.24),ir)
                for i in range(int(w/.9)):x=cx-w/2+.5+i*.9;Ba((x,7.5,z+.02),.26,M('#2f6a3a',.8),(1,.8,1.1),10)
                for i,s0 in enumerate((-.25,.25)):
                    for q in range(5):p=swag((cx-w/2,7.5,z+1.1),(cx+w/2,7.5,z+1.1),.5+.2*q,40);[Ba(v,.045,M(('#6a1ab0','#d9a21a','#1a8a3a')[(j+q)%3],.15,.6),seg=8) for j,v in enumerate(p) if j%2==i and q<2]
    for x in(-10.6,-5.2,5.2,10.6):
        Cy((x,.6 if abs(x)>8 else 7.0,1.2),(x,.6 if abs(x)>8 else 7.0,4.6),.06,ir,v=10);y=.6 if abs(x)>8 else 7.0;B((x,y,4.72),(.42,.42,.08),ir);B((x,y,5.42),(.46,.46,.1),ir);Cy((x,y,5.46),(x,y,5.75),.22,ir,.02);[Cy((x+a*.18,y+b*.18,4.7),(x+a*.20,y+b*.20,5.4),.02,ir,v=6) for a in(-1,1) for b in(-1,1)];flame((x,y,4.75),1.2,'#ffa040')
    drums(M('#4a1470',.2),riser=M('#1a1024',.4),trim=brs)
    for x,s in((-3.7,1),(3.7,-1)):                                 # upright basses and a piano
        Pl([(x+s*(a*.62),1.35+b*.62) for a,b in((-.9,.2),(-.75,-.0),(.75,0),(.9,.2),(.95,.9),(.55,1.35),(.55,1.7),(.75,2.2),(.4,2.9),(.12,3.2),(-.12,3.2),(-.4,2.9),(-.75,2.2),(-.55,1.7),(-.55,1.35),(-.95,.9))],6.8,.14,M('#7a3a14',.2));B((x,6.6,4.0),(.13,.1,2.4),M('#140c08',.4));To((x,6.62,5.3),.14,.05,M('#5a2a10',.3))
    B((-7.4,4.4,1.95),(2.4,1.0,1.5),M('#0c0a0c',.12));B((-7.4,3.8,2.0),(2.2,.4,.12),skinm);monitors()
    for x in(-11.6,11.6):truss((x,1.2,1.2),(x,1.2,9.4),m=ir)
    truss((-11.6,1.2,9.4),(11.6,1.2,9.4),m=ir);rig('#b060ff','#ffc040',9.4,c3='#40e080');area((0,-9,8),(0,5,5),9,520,'#d8c0ff')
def mexico():
    sky([(0,'#1a0818'),(.39,'#ff5a3a'),(.46,'#c83a6a'),(.58,'#4a1a5a'),(.8,'#140a2a'),(1,'#06040f')]);global vcur
    ad=tex('#b86a3a','#8a4524','noise',1.2,.9,.4);tr_=M('#e8d8b8',.8);deck(tex('#8a4a2a','#5a2c18','brick',.8,.6,.2),tex('#c06030','#8a3a1c','noise',3,.8,.3))
    B((0,11.5,5),(9,1.2,9.4),ad);Pl([(-3.6,9.6),(-3.6,10.6),(-2.4,11.0),(-1.5,12.2),(0,12.9),(1.5,12.2),(2.4,11.0),(3.6,10.6),(3.6,9.6)],11.4,.5,ad);To((0,10.8,11.2),.62,.10,tr_)
    for sx in(-1,1):
        x=sx*6.6;B((x,11.6,5.6),(4.2,2.4,11.2),ad);B((x,11.4,9.2),(4.5,2.6,.3),tr_);B((x,11.4,12.4),(3.0,2.2,3.0),ad);Pl(arch(x,11.2,1.3,2.2),10.2,.05,M('#1a0810',.9));Ba((x,11.4,14.0),1.45,tex('#2a6a8a','#c8902a','noise',2,.4,.1),(1,1,.9));Cy((x,11.4,15.2),(x,11.4,16.4),.06,brs);B((x,11.4,16.05),(.6,.06,.08),brs);To((x,10.25,12.75),.0001,.0001,tr_)
        vcur='wall';Pl(arch(x,3.6,1.2,2.6),10.35,.01,M('#ffa040',.5,0,1.6));Pl(arch(x,11.35,1.1,1.9),10.12,.01,M('#ff7a2a',.5,0,1.0));vcur='set'
    # stepped altar with candles and a sugar skull
    for i in range(4):B((0,8.6+i*.5,1.5+i*.62),(8.6-i*1.5,1.2,.64),M(('#c01a5a','#e06a1a','#6a1a8a','#1a8a8a')[i],.8));[B(((q-4)*(8.2-i*1.5)/8,7.98+i*.5,1.74+i*.62),((8.2-i*1.5)/8*.92,.02,.10),M('#f8e8c0',.8),bev=0) for q in range(9)]
    CD=[]
    for i in range(4):
        w=8.0-i*1.5
        for q in range(13-i*2):x=(q/(12-i*2)-.5)*w;h=VR.uniform(.16,.42);Cy((x,8.35+i*.5,1.8+i*.62),(x,8.35+i*.5,1.8+i*.62+h),.055,M('#f4e4c4',.6),v=8);CD.append((x,8.35+i*.5,1.95+i*.62+h))
    vcur='wall';[Ba(p,.06,M('#ffb84a',.5,0,22),(1,1,2),8) for p in CD];[lamp((x,7.4,3.2),130,'#ff9a3a') for x in(-3,0,3)];vcur='set'
    sk=M('#f4ece0',.5);Ba((0,10.0,5.6),1.25,sk,(1,.9,.95),32);B((0,9.75,4.55),(1.5,1.2,.9),sk,bev=.25)
    for sg in(-1,1):Ba((sg*.46,8.98,5.55),.36,M('#120608',.8),(1,.45,1.05));vcur='wall';To((sg*.46,8.86,5.55),.42,.05,M('#ff4a9a',.5,0,5));vcur='set';Ba((sg*.85,9.1,4.85),.16,M('#e01a6a',.5),(1,.4,1))
    Pl([(0,5.25),(-.18,4.85),(.18,4.85)],8.82,.02,M('#120608',.8));[B((q*.22,9.12,4.38),(.04,.04,.5),M('#120608',.8),bev=0) for q in range(-3,4)]
    mg=[M(c,.8,0,.03) for c in('#ff8a0a','#ffb21a','#f0560a')]
    for i in range(120):a=math.pi*i/119;[Ba((math.cos(a)*(8.9+VR.uniform(-.35,.35)),7.0+VR.uniform(-.3,.3),1.4+math.sin(a)*(7.4+VR.uniform(-.35,.35))),VR.uniform(.20,.34),VR.choice(mg),(1,.8,1),10) for _ in(0,1)]
    for i in range(60):Ba((VR.choice((-1,1))*VR.uniform(6,11.4),VR.uniform(-.7,-.1),1.3),VR.uniform(.12,.2),VR.choice(mg),(1,1,.7),8)
    cc=['#ff2f7d','#12b0a8','#ffc21a','#7a2ad0','#ff6a1a','#2ac04a']
    for y,z,d in((-.2,9.6,1.0),(2.6,9.9,1.2),(5.2,10.1,1.3)):P_=swag((-13,y,z),(13,y,z),d,34);Tu(P_,.012,black);flag(P_[1:-1],cc,.70,.62)
    drums(M('#0f7a80',.2),riser=M('#5a1a3a',.7),trim=brs);amps(-4.4,6.6,.1,1,M('#a03020',.7));amps(4.4,6.6,-.1,1,M('#a03020',.7));monitors()
    rig('#ff4a8a','#ffb020',10,c3='#20d0c0');area((0,-9,8),(0,6,5),9,640,'#ffd0a8')
def newyork():
    sky([(0,'#1a1626'),(.4,'#4a3a68'),(.52,'#1e2448'),(.8,'#080c1c'),(1,'#04060f')]);global vcur
    skyline(48,24,30,.34,3,4.0);skyline(30,14,17,.30,8,3.8,gap=5)
    deck(tex('#2a2a30','#17171c','noise',2,.3,.3),tex('#5a2e26','#3e1e18','brick',1.2,.85,.4))
    # clock tower
    tw=tex('#8a7a68','#6a5a4a','brick',.7,.85,.3);B((0,14,5),(7.4,3,18),tw);B((0,13.8,13.6),(8.2,3.4,.5),M('#a89880',.7));[B((sx*3.3,12.4,6),(.6,.3,15),M('#a89880',.7)) for sx in(-1,1)];Pl([(-3.9,13.8),(0,19),(3.9,13.8)],14,1.2,M('#2a4a44',.6))
    vcur='wall';Cy((0,12.45,8.6),(0,12.40,8.6),2.75,M('#ffdca0',.5,0,1.5),v=64);vcur='set';To((0,12.35,8.6),2.85,.17,brs);To((0,12.33,8.6),2.0,.03,black)
    for i in range(12):a=i*math.pi/6;B((math.sin(a)*2.35,12.32,8.6+math.cos(a)*2.35),(.12 if i%3 else .20,.05,.5),black,(0,a,0),bev=0)
    Tu([(0,12.25,8.6),(-.95,12.25,9.7)],.10,black);Tu([(0,12.22,8.6),(1.0,12.22,10.55)],.07,black);Ba((0,12.2,8.6),.2,brs)
    wt=tex('#5a3a22','#33200f','wood',2,.85,.5,(3,3,.1))                       # water towers
    for x,y,s in((-9.2,9.5,1),(10.2,12,1.15)):Cy((x,y,5.4*s),(x,y,8.4*s),1.5*s,wt,v=28);Cy((x,y,8.4*s),(x,y,9.5*s),1.65*s,M('#1c1c22',.6),.05,28);[To((x,y,z*s),1.52*s,.04,black,(0,0,0)) for z in(5.8,6.6,7.4,8.1)];[Cy((x+a*s,y+b*s,1),(x+a*s*.9,y+b*s*.9,5.4*s),.09,black,v=8) for a in(-1.1,1.1) for b in(-1.1,1.1)];[Cy((x-1.1*s,y-1.1*s,q),(x+1.0*s,y-1.0*s,q+1.8*s),.04,black,v=6) for q in(1.4,3.2)]
    B((0,9.0,1.75),(24,.4,1.3),tex('#6a342a','#46211a','brick',1.4,.85,.4));B((0,9.0,2.45),(24,.6,.14),M('#5a5a62',.7))
    for x in(-6,-4.4,4.4,6):B((x,8.2,1.9),(1.2,1.0,1.4),M('#70747c',.5,.6));Cy((x,7.68,1.95),(x,7.66,1.95),.44,black);[Cy((x-.42,7.62,1.6+q*.12),(x+.42,7.62,1.6+q*.12),.012,trs,v=5) for q in range(7)]
    for sx in(-1,1):                                               # giant boombox stacks
        x=sx*7.9;B((x,6.2,2.35),(3.6,1.0,2.2),M('#26272c',.4,.3),(0,0,-sx*.12));[Cy((x+q,5.62+q*sx*-.12,2.2),(x+q,5.56+q*sx*-.12,2.2),.74,trs,v=40) or Cy((x+q,5.56+q*sx*-.12,2.2),(x+q,5.52+q*sx*-.12,2.2),.62,black,.2,40) for q in(-.95,.95)];vcur='wall';[quads([(x-1.4+i*.2,5.60-(-1.4+i*.2)*sx*.12,3.2,.14,.10+.14*abs(math.sin(i*1.3))) ],M('#ffb02a',.5,0,6)) for i in range(15)];vcur='set'
    drums(M('#c08a1a',.2),riser=black,trim=brs);monitors()
    for a,b in(((-11.6,1,9.2),(0,7.4,7.4)),((11.6,1,9.2),(0,7.4,7.4)),((-11.6,1,8.6),(-3,8.4,5)),((11.6,1,8.6),(3,8.4,5))):bulbs(swag(a,b,1.2,24),'#ffc878')
    for x in(-11.6,11.6):truss((x,1,1.2),(x,1,9.3))
    truss((-11.6,1,9.3),(11.6,1,9.3));rig('#ffb040','#5a8aff',9.3);area((0,-9,8),(0,6,5),9,520,'#c8d0ff')
def london():
    sky([(0,'#120a0c'),(.4,'#5a1a14'),(.5,'#2a1218'),(.75,'#0e0a14'),(1,'#050409')]);global vcur
    bk=tex('#5a2a22','#3a1914','brick',1.1,.85,.5);cr=tex('#b8ac9c','#8a7e70','noise',1,.85,.2);deck(tex('#26262a','#141416','noise',3,.3,.4),M('#1a1a1e',.4,.8))
    B((0,14,5),(22,2,9.5),bk);B((0,13,9.9),(22.4,2.4,.5),cr)
    for sx in(-1,1):
        for x in(sx*9.3,sx*5.4):B((x,14.2 if abs(x)>8 else 17,6.6),(3.0,3.0,13),bk);[B((x,12.68 if abs(x)>8 else 15.4,6+q*0),(.24,.2,12.4),M('#6a3228',.85)) for q in(0,)];B((x,14.2 if abs(x)>8 else 17,13.2),(3.3,3.3,.5),cr);Cy((x,14.2 if abs(x)>8 else 17,13.3),(x,14.2 if abs(x)>8 else 17,21),1.12,cr,.86,32);[To((x,14.2 if abs(x)>8 else 17,z),1.0-(z-14)*.02,.07,M('#6a6056',.8),(0,0,0)) for z in(15,17,19,20.6)]
    for i in range(7):                                             # furnace mouths
        x=(i-3)*2.45;O=arch(x,1.4,1.5,4.2);Pl([(p+(p-x)*.2,q+(.16 if q>2 else 0)) for p,q in O],12.92,.12,M('#2a2a2e',.5,.7));vcur='wall';Pl(O,12.74,.01,M('#ff5a14',.5,0,2.4));lamp((x,11.6,2.6),160,'#ff5a1a');vcur='set';[B((x+q,12.62,3.4),(.07,.07,4.2),black,bev=0) for q in(-.45,0,.45)];[B((x,12.6,z),(1.5,.07,.08),black,bev=0) for z in(2.6,3.8,4.8)]
    for x in(-8.3,-7.0,-5.7,-4.4,4.4,5.7,7.0,8.3):amps(x,7.4+abs(x)*.05,.0,3,plate_=M('#c8c8d0',.25,1))
    def chainv(x,y,z0,z1):
        for i in range(int((z1-z0)/.26)):To((x,y,z0+i*.26),.13,.035,trs,(math.pi/2,0,0) if i%2 else (math.pi/2,0,math.pi/2),14)
    for x,z in((-10.4,3),(-3.2,6.4),(3.2,6.4),(10.4,3)):chainv(x,4.6,z,9.6)
    To((0,8.6,7.2),1.9,.20,trs);[B((math.cos(a)*1.9,8.6,7.2+math.sin(a)*1.9),(.6,.42,.42),trs,(0,-a,0),.03) for a in [i*math.pi/6 for i in range(12)]];To((0,8.5,7.2),1.35,.05,M('#ff4a18',.5,0,6));VG['wall'].append(VG['set'].pop());Cy((0,8.7,7.2),(0,8.5,7.2),1.25,black,.9,48);Ba((0,8.45,7.2),.42,trs,(1,.4,1))
    for x,y in((-9.9,0),(9.9,0),(-3.4,7.6),(3.4,7.6)):Cy((x,y,1.2),(x,y,2.1),.12,black);Cy((x,y,2.1),(x,y,2.5),.28,M('#2a2a2e',.5,.7),.52,24);[flame((x+a,y+b,2.45),1.7+c) for a,b,c in((-.18,0,0),(.16,.05,.3),(0,-.1,.8))]
    drums(M('#8a0a0a',.2),riser=M('#1a1a1e',.4,.8),trim=M('#c8c8d0',.25,1));monitors()
    for x in(-11.6,11.6):truss((x,1,1.2),(x,1,9.6))
    truss((-11.6,1,9.6),(11.6,1,9.6));truss((-11.6,6.2,9.8),(11.6,6.2,9.8));rig('#ff4020','#ffd0a0',9.6,c3='#ffffff');area((0,-9,8),(0,6,5),9,560,'#ffd0c0')
def paris():
    gd=M('#c8963a',.28,1);wl=M('#e4d8c4',.7);sky([(0,'#0c1030'),(.4,'#3a3a7a'),(.6,'#141a44'),(1,'#050818')]);global vcur;stars(90,z0=5,z1=30)
    deck(tex('#5a3818','#2e1a0a','wood',.8,.10,.05,(2,2,1)),M('#d8ccb4',.6))
    OW=[(-13.5,.5),(-13.5,11),(13.5,11),(13.5,.5)];XS=[(i-3)*3.55 for i in range(7)];Pl(OW,9.6,.35,wl,[arch(x,1.6 if x else 1.3,2.5 if x else 3.0,7.0 if x else 8.0) for x in XS])
    mi=M('#c8ccd8',.03,1)
    for x in XS:
        w,h=(2.5,7.0) if x else (3.0,8.0);O=arch(x,1.6 if x else 1.3,w,h);Tu([(p,9.18,q) for p,q in O],.10,gd,True);To((x,9.15,(8.9 if x else 9.75)),.28,.08,gd);Ba((x,9.1,(8.9 if x else 9.75)),.18,gd)
        if x:
            Pl(O,9.75,.01,mi);[B((x+q,9.62,4.6),(.05,.05,6),gd,bev=0) for q in(-.42,.42)];[B((x,9.62,z),(2.5,.05,.05),gd,bev=0) for z in(2.8,4.2,5.6,7.0)]
    for x in [(i-3.5)*3.55 for i in range(8)]:B((x,9.05,5.2),(.62,.35,8.6),tex('#8a3a3a','#c8948a','noise',2,.25,.05));B((x,9.0,9.6),(.85,.5,.4),gd);B((x,9.0,1.2),(.85,.5,.5),gd)
    B((0,9.0,10.3),(27.5,.7,.35),gd);B((0,9.0,11.0),(27.5,.5,.12),gd)
    e=M('#4a3a34',.6,.3)                                            # the Eiffel Tower through the middle arch
    pr=lambda z:.18+3.1*max(0,1-z/17)**2.3
    for sg in(-1,1):Tu([(sg*pr(z),34,z+.8) for z in [i*17/40 for i in range(41)]],.20,e,taper=lambda t:1-.6*t);Tu([(sg*pr(z)*.55,34,z+.8) for z in [i*17/40 for i in range(18)]],.12,e)
    for z in(3.4,7.2,15):B((0,34,z+.8),(2*pr(z)+.9,1.2,.42),e)
    bulbs([(sg*pr(z),33.6,z+.8) for z in [i*.38 for i in range(45)] for sg in(-1,1)]+[(sg*pr(z)*VR.uniform(-.9,.9),33.6,z+.8) for z in [i*.2 for i in range(80)] for sg in(1,)],'#ffd488',.075,9,False)
    def chand(x,y,z,s):
        Cy((x,y,z+.9*s),(x,y,11.4),.03,gd,v=8);[To((x,y,z+d*s),r*s,.035*s,gd,(0,0,0)) for d,r in((0,.95),(.5,.6),(.85,.3))];P_=[(x+math.cos(a)*r*s,y+math.sin(a)*r*s,z+(d+.26)*s) for d,r,n in((0,.95,14),(.5,.6,9)) for a in [q*2*math.pi/n for q in range(n)]];[Cy((p[0],p[1],p[2]-.26*s),(p[0],p[1],p[2]-.08*s),.03*s,skinm,v=6) for p in P_];bulbs(P_,'#ffdfa0',.06*s,24,False);[Ba((x+math.cos(a)*r*s,y+math.sin(a)*r*s,z-.18*s-(1-r)*.4*s),.05*s,M('#dfe6f4',.02,.6),(1,1,1.8),8) for r in(.95,.7,.45,.2) for a in [q*2*math.pi/16 for q in range(16)]]
        lamp((x,y-.4,z-.2),260*s,'#ffcf90',grp='wall')
    for x,y in((-8.6,3.4),(8.6,3.4),(-4.6,7),(4.6,7)):chand(x,y,7.2,1.25)
    TM=[]                                                           # mirror ball
    c=Vector((0,4.6,8.3));R=1.35;Ba(tuple(c),R*.98,black,seg=40);T_=[M(q,.22,.8) for q in('#f0f0fa','#c8c0e0','#ffd8a8')];V=[[],[],[]];Fc=[[],[],[]];n=30
    for i in range(1,n):
        th=math.pi*i/n;k=max(4,int(2*n*math.sin(th)))
        for j in range(k):
            ph=2*math.pi*j/k;d=Vector((math.sin(th)*math.cos(ph),math.sin(th)*math.sin(ph),math.cos(th)));d2=(d+Vector([VR.gauss(0,.03) for _ in range(3)])).normalized();u=d2.cross(Vector((0,0,1))).normalized();v=d2.cross(u);w=R*math.pi/n*.45;q=VR.randrange(3);o=len(V[q]);V[q]+=[c+d*R+u*a*w+v*b*w for a,b in((-1,-1),(1,-1),(1,1),(-1,1))];Fc[q].append((o,o+1,o+2,o+3))
    [Me(V[q],Fc[q],T_[q]) for q in range(3)];Cy(tuple(c+Vector((0,0,R))),(0,4.6,12),.04,trs,v=8)
    vcur='wall';Q=[]
    for i in range(170):x=VR.uniform(-13,13);z=VR.uniform(1.6,10.8);Q.append((x,8.95,z,.16,.16))
    quads(Q,M('#ffb0e0',.5,0,1.0));vcur='set'
    drums(M('#b03cff',.2),riser=M('#e4d8c4',.5),trim=gd);monitors();rig('#ff5ac0','#8a5aff',10.6,c3='#ffc860');area((0,-9,8),(0,6,5),9,560,'#ffe4d0')
def berlin():
    cn=tex('#5a5c60','#3c3e42','noise',1.2,.9,.4);sky([(0,'#060a0c'),(.42,'#10302c'),(.6,'#081418'),(1,'#020406')]);global vcur;stars(60)
    deck(tex('#303236','#1c1e22','noise',2,.18,.2),cn);skyline(46,20,12,.16,5,4.4,('#c8ffe0','#80ffc0'),gap=4)
    # television tower
    Cy((-13.5,44,-2),(-13.5,44,24),1.1,cn,.6,24);Ba((-13.5,44,25),2.7,M('#a8b0b8',.25,.8),seg=32);Cy((-13.5,44,27),(-13.5,44,40),.5,M('#c8c8d0',.5),.06,12);bulbs([(-13.5+2.72*math.cos(a),44+2.72*math.sin(a),25.2) for a in [q*math.pi/14 for q in range(28)]],'#60ffb0',.16,8,False);[Cy((-13.5,44,z),(-13.5,44,z+1),.5,M('#e02a2a',.5)) for z in(30,33,36)]
    for x in(-12.2,-8.6,8.6,12.2):B((x,8.6,5.4),(1.3,1.3,11),cn);[B((x,7.93,z),(1.0,.03,.5),M('#c8a020',.8),bev=0) for z in(1.7,)]
    B((0,8.8,10.6),(27,1.8,1.0),cn);[Cy((-13,8.0+q*.4,9.7-q*.2),(13,8.0+q*.4,9.7-q*.2),.16,M('#80848a',.4,.8),v=16) for q in range(3)]
    R_=random.Random(3);cs=['#40ff90','#20c8ff','#e8fff0','#ff3a6a','#107a50'];Q={c:[] for c in cs};z=1.35                        # wall of old televisions
    for r,hh in enumerate((1.15,1.0,1.25,.9,1.1,.95)):
        x=-6.9+R_.uniform(0,.3)
        while x<6.6:
            w=hh*R_.uniform(1.1,1.4);cx=x+w/2;B((cx,8.6,z+hh/2),(w-.05,.9,hh-.04),M(R_.choice(('#2a2622','#1a1a1c','#4a3020','#3a3c40')),.5),(0,0,R_.uniform(-.05,.05)),.05);sw,sh=w*.70,hh*.70;sx_=cx-w*.08;B((sx_,8.12,z+hh/2),(sw+.08,.06,sh+.08),black,bev=.03);k=R_.random()
            if k<.30:[Q[R_.choice(cs)].append((sx_,8.07,z+hh/2-sh/2+(j+.5)*sh/9,sw*(R_.uniform(.5,1)),sh/9*.62)) for j in range(9)]
            elif k<.55:[Q[c].append((sx_-sw/2+(j+.5)*sw/5,8.07,z+hh/2,sw/5*.96,sh)) for j,c in enumerate(cs)]
            elif k<.85:c=R_.choice(cs[:3]);[Q[c].append((sx_-sw/2+(j+.5)*sw/14,8.07,z+hh/2+sh*.3*math.sin(j*.9+x),sw/14*.9,sh*.10)) for j in range(14)]
            else:[Q[cs[0]].append((sx_+sg*sw*.2,8.07,z+hh/2+sh*.12,sw*.24,sh*.13)) for sg in(-1,1)];Q[cs[0]].append((sx_,8.07,z+hh/2-sh*.2,sw*.5,sh*.08))
            x+=w
        z+=hh
    vcur='wall';[quads(q,M(c,.5,0,2.6)) for c,q in Q.items()];[Tu([(x,7.9,1.6),(x,7.9,9.8)],.05,M('#40ff90',.5,0,8)) for x in(-9.45,-7.75,7.75,9.45)];lamp((0,6,4),400,'#40ffa0',1.);vcur='set'
    for sx in(-1,1):[B((sx*(9.6+.2*j),5.6,1.95+j*1.5),(2.2,1.3,1.44),tol,(0,0,-sx*.15),.04) or Cy((sx*(9.6+.2*j)-sx*.1,4.92,1.95+j*1.5),(sx*(9.6+.2*j)-sx*.1,4.86,1.95+j*1.5),.56,black,.3,32) for j in range(3)]
    drums(M('#101214',.15),riser=cn,trim=M('#40ff90',.5,0,1.));monitors()
    B((-5.4,3.6,1.8),(2.6,.9,1.2),M('#26282c',.5,.6));B((-5.4,3.55,2.45),(2.4,.8,.12),black);B((5.4,3.6,1.8),(2.6,.9,1.2),M('#26282c',.5,.6));B((5.4,3.55,2.45),(2.4,.8,.12),black)
    truss((-13,1,9.7),(13,1,9.7));rig('#40ff9a','#20b8ff',9.7);
    vcur='beam'
    for i in range(12):a=(i-5.5)*.13;Cy((0,7.6,9.4),(math.sin(a)*22,-9,9.4-math.cos(a)*7.4+abs(a)*4),.014,M('#50ff90',.5,0,16),v=5)
    vcur='set';area((0,-9,8),(0,6,5),9,520,'#c8ffe8')
def tokyo():
    sky([(0,'#0a0618'),(.4,'#4a1450'),(.55,'#1a0c3a'),(1,'#04030c')]);global vcur;skyline(50,24,26,.32,9,4.0,('#ff9ad0','#a0d8ff','#fff0c0'))
    deck(tex('#14141c','#0a0a10','noise',2,.08,.15),M('#1a0a18',.4));NC=['#ff1a6a','#12c8ff','#ffe03a','#8a3aff','#2affa0','#ff5a1a'];R_=random.Random(5)
    for sx in(-1,1):                                               # canyon of signs
        for i in range(4):
            x=sx*(7.6+i*2.3);y=9.4+i*2.6;w=4.2;h=(11,13.5,10,15)[i];B((x+sx*.8,y+1.2,h/2),(w,2.4,h),M(('#1a1622','#221a2a','#16161e','#1e1828')[i],.6))
            for j in range(3 if i<3 else 2):                       # tall sign boards with made-up strokes
                c=NC[(i*2+j+(sx>0))%6];zz=3.2+j*3.1;xx=x-sx*(1.0-(j%2)*.9);hh=2.5;vcur='set';B((xx,y-.25,zz+hh/2),(.95,.28,hh),black);vcur='wall';Tu([(xx-.44,y-.42,zz+.04),(xx+.44,y-.42,zz+.04),(xx+.44,y-.42,zz+hh-.04),(xx-.44,y-.42,zz+hh-.04)],.03,M(c,.5,0,9),True)
                for q in range(3):
                    z1=zz+.35+q*.78
                    for _ in range(4):
                        if R_.random()<.5:u=R_.uniform(-.22,.22);Tu([(xx-.24,y-.42,z1+u+.1),(xx+.24,y-.42,z1+u+.1)],.028,M('#fff0f8',.5,0,7))
                        else:u=R_.uniform(-.2,.2);Tu([(xx+u,y-.42,z1-.16),(xx+u*.7,y-.42,z1+.34)],.028,M('#fff0f8',.5,0,7))
            vcur='wall';quads([(x+sx*.8-w/2+.4+a*.5,y-.02,1.8+b*.8,.3,.42) for a in range(8) for b in range(int(h/.8)-3) if R_.random()<.4],M('#ffd8a0',.5,0,1.3));vcur='set'
    vm=M('#c81e14',.35);bl=M('#141014',.4)                          # torii gate
    for sg in(-1,1):Cy((sg*4.6,8.2,1.2),(sg*4.2,8.2,9.0),.42,vm,.36,28);Cy((sg*4.6,8.2,1.2),(sg*4.58,8.2,1.9),.52,bl,.5,28)
    B((0,8.2,7.1),(10.6,.42,.55),vm);B((0,8.0,8.1),(.95,.3,1.3),bl);To((0,7.8,8.1),.26,.05,M('#ffd23a',.5,0,6));VG['wall'].append(VG['set'].pop());Tu([(x,8.2,9.15+.0105*x*x) for x in [(i-15)*.44 for i in range(31)]],.40,vm);Tu([(x,8.2,9.62+.012*x*x) for x in [(i-15)*.47 for i in range(31)]],.26,bl)
    for sg in(-1,1):neon([(sg*4.05,7.75,1.4),(sg*3.72,7.78,6.8)],'#ff1a6a',.05,9)
    neon([(-3.7,7.85,6.78),(3.7,7.85,6.78)],'#ff1a6a',.05,9)
    vcur='wall';Cy((0,30,8.6),(0,29.9,8.6),5.6,M('#ff2a5a',.5,0,1.6),v=64);vcur='set'
    for a,b in(((-11.8,1.2,8.8),(-4.4,8,8.0)),((11.8,1.2,8.8),(4.4,8,8.0)),((-11.8,1.2,8.8),(11.8,1.2,8.8))):        # paper lanterns
        P_=swag(a,b,1.0,9 if a[0]*b[0]>0 else 17);Tu(P_,.014,black)
        for p in P_[1:-1]:vcur='wall';Ba((p[0],p[1],p[2]-.42),.29,M('#ff4a24',.6,0,2.2),(1,1,1.25),16);vcur='set';Cy((p[0],p[1],p[2]-.12),(p[0],p[1],p[2]-.02),.13,bl,v=12);Cy((p[0],p[1],p[2]-.86),(p[0],p[1],p[2]-.76),.13,bl,v=12)
    for x,y,s in((-10.8,5.2,1),(10.8,5.2,1)):                       # cherry trees
        sg=1 if x<0 else -1;T=M('#2a1814',.9);P_=[(x,y,1.2),(x+.2*sg,y,2.6),(x-.1*sg,y,3.8),(x+.5*sg,y,5.2)];Tu(P_,.20,T,taper=lambda t:1-.5*t);BL=[]
        for i in range(9):a=i*.7;e_=Vector((x+math.cos(a)*1.9+.4*sg,y+math.sin(a)*1.2,5.2+.9*math.sin(i*1.7)+.5));Tu([(x+.2*sg,y,3.8+.14*i),tuple(e_)],.06,T,taper=lambda t:1-.6*t);BL.append(e_)
        ps=[M(c,.8,0,.05) for c in('#ff9ac8','#ffc0dc','#f070a8')]
        for e_ in BL:
            for _ in range(30):Ba(e_+Vector([VR.gauss(0,.42) for _ in range(3)]),VR.uniform(.09,.19),VR.choice(ps),seg=8)
    drums(M('#ff1a6a',.2),riser=bl,trim=M('#12c8ff',.5,0,1.5));amps(-3.0,6.5,.05,1,plate_=M('#12c8ff',.4,0,1));amps(3.0,6.5,-.05,1,plate_=M('#ff1a6a',.4,0,1));monitors()
    for i in range(60):Ba((VR.uniform(-11,11),VR.uniform(-1,6),1.23),.05,M('#ffb0d4',.8),(1.4,1,.3),6)
    rig('#ff2a8a','#20c0ff',9.6);area((0,-9,8),(0,6,5),9,520,'#ffd0f0')
def vienna():
    gd=M('#c8963a',.3,1);gd2=M('#8a6424',.4,1);iv=M('#e8dcc6',.65);global vcur;deck(tex('#5a2c14','#341608','wood',.8,.12,.08,(.3,3,1)),M('#3a0c10',.5));B((0,13,6),(30,.4,14),M('#24060a',.9))
    # pipe organ
    B((0,10.6,2.7),(12,1.4,3.2),tex('#4a240e','#2a1206','wood',1.5,.4,.2,(3,1,.2)));B((0,9.85,4.35),(12.4,.3,.25),gd);pm_=M('#d8d4c8',.18,1)
    for i in range(41):
        x=(i-20)*.285;t=abs(x)/5.7;h=3.0+3.6*abs(math.cos(t*math.pi*1.5))**.7+(1.4 if t<.2 else 0);r=.125;Cy((x,10.1,4.5),(x,10.1,4.9),.03,pm_,r,14);Cy((x,10.1,4.9),(x,10.1,4.9+h),r,pm_ if i%2 else gd,v=18);B((x,9.99,5.05),(.12,.05,.07),black,bev=0)
    for x in(-6.1,-2.05,2.05,6.1):B((x,10.1,7.0),(.32,.5,5.6),tex('#4a240e','#2a1206','wood',1.5,.4,.2,(3,1,.2)));Ba((x,10.1,10.1),.32,gd)
    # curtains
    cu=tex('#7a0a14','#4a040a','noise',.8,.6,.2)
    for sg in(-1,1):
        V=[];Fc=[];n,k=70,24
        for j in range(k):
            v=j/(k-1)
            for i in range(n):u=i/(n-1);w=3.9-1.7*math.exp(-((v-.62)/.16)**2);x=sg*(11.6-u*w);V.append((x,7.9+.26*math.sin(u*44+math.sin(v*5)*.6)+.1*math.sin(u*17),10.6-9.4*v))
        Fc=[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(k-1) for i in range(n-1)];Me(V,Fc,cu,True);To((sg*10.5,7.75,4.75),1.02,.09,gd,(0,0,0));[Cy((sg*9.7,7.5,4.6),(sg*9.6,7.5,3.9),.10,gd,.16,12)]
    V=[];n,k=200,16
    for j in range(k):
        v=j/(k-1)
        for i in range(n):u=i/(n-1);q=u*7%1;V.append(((u-.5)*23.4,7.6-.35*math.sin(q*math.pi)+.12*math.sin(v*26+q*6),10.9-(.7+1.7*math.sin(q*math.pi)**.8)*v))
    Me(V,[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(k-1) for i in range(n-1)],cu,True);[Tu([((((i+j/12)/7)-.5)*23.4,7.35-.35*math.sin(j/12*math.pi),10.2-1.7*math.sin(j/12*math.pi)**.8) for j in range(13)],.06,gd) for i in range(7)]
    # proscenium
    for sg in(-1,1):
        B((sg*12.7,6.4,5.8),(1.9,1.2,10.6),iv);B((sg*12.7,5.75,5.8),(1.2,.12,9.0),gd2);[Ba((sg*12.7,5.66,z),.22,gd,(1,.5,1)) for z in(2.2,3.4,4.6,5.8,7.0,8.2,9.4)];B((sg*12.7,6.2,11.1),(2.3,1.6,.5),gd);B((sg*12.7,6.2,1.0),(2.2,1.5,.8),gd)
        for f in range(3):                                         # boxes
            z=2.4+f*3.0;x=sg*15.6;y=2.6;B((x,y+1.2,z+1.2),(4.6,3,.12),iv);B((x,y-.2,z),(4.6,.25,.95),iv);B((x,y-.36,z+.42),(4.6,.08,.12),gd);B((x,y-.36,z-.42),(4.6,.08,.12),gd);[Ba((x+q,y-.38,z),.16,gd,(1.3,.5,1)) for q in(-1.6,-.5,.6,1.7)];B((x,y+2.4,z+1),(4.6,.1,2.6),M('#5a0810',.8));bulbs([(x+q,y-.5,z+.75) for q in(-1.9,-1.3,-.7,-.1,.5,1.1,1.7)],'#ffd488',.09,16,False);lamp((x,y-1,z+.8),60,'#ffc070',grp='wall')
    B((0,6.3,11.6),(27.6,1.3,.9),iv);B((0,5.62,11.25),(27.6,.12,.16),gd);B((0,5.62,11.95),(27.6,.12,.16),gd);[Ba((x,5.6,11.6),.2,gd,(1.5,.5,1)) for x in [(i-10)*1.2 for i in range(21)]];O=[(-1.4,11.4),(-1.7,12.4),(-.9,13.3),(0,13.7),(.9,13.3),(1.7,12.4),(1.4,11.4),(0,10.8)];Pl(O,5.5,.12,gd);Pl([(x*.7,12.3+(z-12.3)*.7) for x,z in O],5.36,.03,M('#7a0a14',.5))
    Cy((0,4.2,10.7),(0,4.2,14),.04,gd,v=8)
    for d,r,n in((0,2.1,26),(.7,1.4,18),(1.3,.75,10)):To((0,4.2,8.9+d),r,.06,gd,(0,0,0));P_=[(math.cos(a)*r,4.2+math.sin(a)*r,9.2+d) for a in [q*2*math.pi/n for q in range(n)]];[Cy((p[0],p[1],p[2]-.3),(p[0],p[1],p[2]-.1),.035,skinm,v=6) for p in P_];bulbs(P_,'#ffe0a8',.075,22,False);[Ba((math.cos(a)*r*.96,4.2+math.sin(a)*r*.96,8.68+d-.12*(q%2)),.075,M('#dfe6f4',.02,.6),(1,1,1.9),8) for q,a in enumerate([w*math.pi/n for w in range(2*n)])]
    lamp((0,3.8,8.2),900,'#ffcf90',.8,'wall');quads([(x,-1.12,.95,.34,.16) for x in [(i-22)*.52 for i in range(45)]],M('#ffd890',.5,0,5));VG['wall'].append(VG['set'].pop())
    for x in(-5.4,-4.2,4.2,5.4):Cy((x,5.0,1.2),(x,5.0,2.5),.03,black,v=8);B((x,4.9,2.6),(.8,.1,.55),black,(.5,0,0))        # music stands, timpani, harp
    for x in(-7.0,7.0,-8.3,8.3):Ba((x,6.2,1.95),.62,M('#a85a28',.25,1),(1,1,.85));Cy((x,6.2,2.05),(x,6.2,2.14),.64,skinm,v=32)
    drums(M('#e8e2d4',.25),riser=M('#3a0c10',.4),trim=gd);rig('#fff0d0','#ff3a3a',10.2,c3='#a8c0ff');area((0,-9,8),(0,6,5),9,700,'#ffe0c0')
def crowd():
    global vcur
    vcur='crowd';m=M('#030306',.9);R_=random.Random(4)
    for row in range(4):
        y=-3.6-row*1.2
        for i in range(34):
            x=(i-16.5)*.86+R_.uniform(-.25,.25)+(row%2)*.4;h=1.35+R_.uniform(-.12,.2)-row*.12;Ba((x,y,h),.145,m,(.9,1,1.2),14);Ba((x,y,h-.48),.27,m,(1.05,.6,1.1),14);Cy((x,y,0),(x,y,h-.4),.22,m,v=10);r=R_.random()
            for sx in((-1,1) if r<.3 else (R_.choice((-1,1)),) if r<.68 else ()):sh=Vector((x+sx*.25,y,h-.28));el=sh+Vector((sx*R_.uniform(.05,.2),-.05,.27));ha=el+Vector((sx*R_.uniform(-.12,.1),0,.36));Cy(sh,el,.06,m,v=8);Cy(el,ha,.048,m,v=8);Ba(ha,.075,m,(.8,.6,1.2),10)
globals()[VN]()
if VN not in('honolulu','crowd'):vcur='set';bpy.ops.mesh.primitive_plane_add(size=1,location=(0,4,-.02));bpy.context.object.scale=(120,40,1);vreg(bpy.context.object,M('#08080c',.5))
if COVER:
    MV=Matrix.Translation((0,COVER_Y,-1.2));bpy.context.view_layer.update()
    for k,v in VG.items():
        for o in v:
            if k=='spot':bpy.data.objects.remove(o)
            else:o.matrix_world=MV@o.matrix_world
else:
    vcd=bpy.data.cameras.new('c');vcam=bpy.data.objects.new('c',vcd);S.collection.objects.link(vcam);S.camera=vcam;vcam.location=(0,-18.5,4.9);vcd.lens=28;vcd.clip_end=400;vcam.rotation_euler=(Vector((0,3.2,4.55))-vcam.location).to_track_quat('-Z','Y').to_euler()
    def layer(n,vis,ex=0,rgba=False,bgs=0):
        for k,v in VG.items():
            for o in v:o.hide_render=k not in vis
        vbg.inputs[1].default_value=bgs;S.view_settings.exposure=ex;S.render.film_transparent=rgba;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGBA' if rgba else 'RGB';S.render.filepath=HERE+f'build/v_{VN}_{n}.png';bpy.ops.render.render(write_still=True)
    if VN=='crowd':area((0,6,7),(0,-5,1.4),10,900,'#ffffff');layer('x',('crowd','fill'),0,True)
    else:
        if 'base' in ONLY:layer('base',('set','fill'),.6,bgs=1)
        skies=[o for o in VG['set'] if o.type=='MESH' and any(n.type=='EMISSION' for m in o.data.materials if m for n in m.node_tree.nodes)]
        for o in skies:VG['set'].remove(o);o.hide_render=True                      # light layers are added on top, so the sky must stay black
        for n in('beam','wall','spot'):
            if n in ONLY:layer(n,('set',n))
    print(VN,'ok')
