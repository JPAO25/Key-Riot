import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/';os.makedirs(HERE+'build/people/anim',exist_ok=True)
# Album covers: each genre's hero on location. usage: album.py island|pop|electro|rock|hip|country|jazz|latin|arcade|orch [size samples]
import sys
NAME=sys.argv[1];SZ=int(sys.argv[2]) if len(sys.argv)>2 else 900;SM=int(sys.argv[3]) if len(sys.argv)>3 else 64
WHO=dict(island='koa',pop='dazzle',electro='nova',rock='riff',hip='scratch',country='riff',jazz='dazzle',latin='scratch',arcade='nova',orch='koa')[NAME]
sys.argv=['x',WHO,'cover'];exec(open(HERE+'cast.py').read().split("# ---------- render plan")[0])
for o in [o for o in S.objects if o.type=='LIGHT']:bpy.data.objects.remove(o)
exec(open(HERE+'gear2.py').read());HAT_=dict(country='g_straw',latin='g_sombrero').get(NAME);HAIR((lambda h:h[...,2]*0+.075) if HAT_ else None,tuple(OVER))
if HAT_:head_gear(HAT_)
if NAME=='latin':axe('calavera')
else:inst(dict(island='i_uke',pop='i_mic',electro='i_keytar',rock='i_flame',hip='i_boom',country='i_start',jazz='i_mic',arcade='i_katana',orch='i_violin')[NAME])
if NAME=='electro':face_gear('f_visor')
if NAME=='hip':head_gear('g_phones')
S.render.film_transparent=False;S.render.image_settings.color_mode='RGB';random.seed(7)
def bg(c,s=1):_b.inputs[0].default_value=(*lin(c),1);_b.inputs[1].default_value=s
def wall(stops,y,size,z=1.3):
    m=bpy.data.materials.new('sky');m.use_nodes=True;t=m.node_tree;t.nodes.clear();o=t.nodes.new('ShaderNodeOutputMaterial');e=t.nodes.new('ShaderNodeEmission');r=t.nodes.new('ShaderNodeValToRGB');c=t.nodes.new('ShaderNodeTexCoord');s=t.nodes.new('ShaderNodeSeparateXYZ');el=r.color_ramp.elements;r.color_ramp.interpolation='EASE'
    while len(el)<len(stops):el.new(.5)
    for q,(p,h) in zip(el,stops):q.position=p;q.color=(*lin(h),1)
    t.links.new(c.outputs['UV'],s.inputs[0]);t.links.new(s.outputs['Y'],r.inputs[0]);t.links.new(r.outputs[0],e.inputs[0]);t.links.new(e.outputs[0],o.inputs[0]);bpy.ops.mesh.primitive_plane_add(size=size,location=(0,y,z),rotation=(math.pi/2,0,0));bpy.context.object.data.materials.append(m)
def beam(a,b,r0,r1,col,st):                     # soft light shaft
    m=bpy.data.materials.new('b');m.use_nodes=True;t=m.node_tree;t.nodes.clear();L=t.links;N_=t.nodes.new;o=N_('ShaderNodeOutputMaterial');mx=N_('ShaderNodeMixShader');tr=N_('ShaderNodeBsdfTransparent');e=N_('ShaderNodeEmission');e.inputs[0].default_value=(*lin(col),1);e.inputs[1].default_value=st;tc=N_('ShaderNodeTexCoord');sp=N_('ShaderNodeSeparateXYZ');lw=N_('ShaderNodeLayerWeight');lw.inputs[0].default_value=.5
    inv=N_('ShaderNodeMath');inv.operation='SUBTRACT';inv.inputs[0].default_value=1;p=N_('ShaderNodeMath');p.operation='POWER';p.inputs[1].default_value=2.4;q=N_('ShaderNodeMath');q.operation='POWER';q.inputs[1].default_value=1.4;mu=N_('ShaderNodeMath');mu.operation='MULTIPLY';k_=N_('ShaderNodeMath');k_.operation='MULTIPLY';k_.inputs[1].default_value=.35
    L.new(tc.outputs['Generated'],sp.inputs[0]);L.new(lw.outputs['Facing'],inv.inputs[1]);L.new(inv.outputs[0],p.inputs[0]);L.new(sp.outputs['Z'],q.inputs[0]);L.new(p.outputs[0],mu.inputs[0]);L.new(q.outputs[0],mu.inputs[1]);L.new(mu.outputs[0],k_.inputs[0]);L.new(k_.outputs[0],mx.inputs[0]);L.new(tr.outputs[0],mx.inputs[1]);L.new(e.outputs[0],mx.inputs[2]);L.new(mx.outputs[0],o.inputs[0])
    import bmesh
    o=cyl(b,a,r1,r0,m,48);o.modifiers.clear();b_=bmesh.new();b_.from_mesh(o.data);bmesh.ops.delete(b_,geom=[f for f in b_.faces if len(f.verts)>4],context='FACES');b_.to_mesh(o.data);b_.free();o.visible_shadow=False;o.visible_diffuse=False;o.visible_glossy=False
def bokeh(n,box_,cols,r,st):
    M_=[glowm(c,st) for c in cols]
    for _ in range(n):p=[random.uniform(*b) for b in box_];ellip(p,r*random.uniform(.5,1.3),random.choice(M_),12)
cy=1.24*k
def shot(x=.0,z=None,dist=3.6,lens=87,f=1.6,low=0):
    z=z or 1.215*k+.02;look((x,-dist,z-low),(x*.4,0,z),lens);cd.dof.use_dof=True;cd.dof.focus_distance=dist-.12;cd.dof.aperture_fstop=f
T=(0,0,1.3*k)
if NAME=='island':
    bg('#3a4a5c',.5);wall([(0,'#0b1a22'),(.485,'#ff7a2c'),(.51,'#ffb15a'),(.56,'#d9695a'),(.66,'#5a4a72'),(.85,'#14203c')],60,90,1.3);cyl((3.5,58,3.6),(3.5,57.9,3.6),2.6,2.6,glowm('#ffd08a',6),64)
    m=pm('sea','#06262b',.12);n=N(m);a=n.noise(1.6,6,.6,.4);b=n.noise(7,4,.6);b1=n.bump(a.outputs[0],1.,.35);n.bump(b.outputs[0],.6,.05,b1);bpy.ops.mesh.primitive_plane_add(size=120,location=(0,58,-.25));bpy.context.object.data.materials.append(m)
    m=pm('sand','#8a6a48',.85);n=N(m);a=n.noise(9,8,.7);n.bump(a.outputs[0],.8,.03);bpy.ops.mesh.primitive_plane_add(size=14,location=(0,1,0));bpy.context.object.data.materials.append(m)
    def palm(x,y,h,lean,s):
        tr=pm('trk','#1a100b',.9);Q=[Vector((x+lean*t**1.7,y,h*t)) for t in np.linspace(0,1,22)];tube(Q,.13*s,tr,taper=lambda t:1-.45*t);lf=pm('leaf','#0d1f14',.55);top=Q[-1]
        for i in range(15):
            a=i*2*math.pi/15+random.uniform(-.15,.15);R=random.uniform(1.9,2.5)*s;up=random.uniform(.25,.75);P_=[top+Vector((math.cos(a)*R*t,math.sin(a)*R*t,(up*math.sin(t*2.4)-1.15*t*t)*s)) for t in np.linspace(0,1,26)];tube(P_,.014*s,lf);V=[];Fc=[]
            for j in range(2,25):
                t=j/25;d=(P_[j]-P_[j-1]).normalized();side=d.cross(Vector((0,0,1))).normalized()
                for sg in(-1,1):
                    L_=.62*s*math.sin(math.pi*min(1,t*.9+.12))**.7;b0=P_[j]-d*.02;b1=P_[j]+d*.022;tip=P_[j]+side*sg*L_*.8+d*L_*.45+Vector((0,0,-L_*.38));o_=len(V);V+=[b0,b1,tip];Fc.append((o_,o_+1,o_+2))
            me=bpy.data.meshes.new('l');me.from_pydata([tuple(v) for v in V],[],Fc);o=bpy.data.objects.new('l',me);S.collection.objects.link(o);me.materials.append(lf)
    palm(-2.6,5.5,4.0,.8,1.0);palm(3.6,8,4.8,-.9,1.1);palm(-5,11,5.2,.9,1.1);palm(6.6,14,5.5,-.6,1.1)
    for x,y,h in((-1.35,1.5,1.35),(1.55,2.2,1.25)):cyl((x,y,0),(x,y,h),.022,.02,pm('bam','#5a3f22',.7));cyl((x,y,h),(x,y,h+.12),.05,.06,dsteel);ellip((x,y,h+.22),(.045,.045,.11),glowm('#ff9a2a',14));light((x,y-.1,h+.25),30,.1,(1,.5,.15),(x,0,1))
    light((-1.7,-2.6,2.3),135,1.0,(1,.82,.62),T);light((1.8,1.6,2.2),240,.7,(1,.45,.16),T);light((-1.6,1.6,2.),90,.6,(.35,.55,1),T);shot(.12)
if NAME=='pop':
    bg('#a06a90',.55);wall([(0,'#12040f'),(.5,'#4a0c36'),(.7,'#7a1850'),(1,'#1a0616')],9,16)
    T_=[pm('t',c,.12,1) for c in('#f4f0ff','#c9c2e6','#ffd9a0','#e6a8cc')]
    def ball_(p,R):
        ellip(p,R*.985,blk,48);n=max(14,int(R*52))
        for i in range(1,n):
            th=math.pi*i/n;m_=max(4,int(2*math.pi*math.sin(th)/(math.pi/n)*.98))
            for j in range(m_):
                ph=2*math.pi*j/m_
                if math.sin(ph)>.25:continue
                d=Vector((math.sin(th)*math.cos(ph),math.sin(th)*math.sin(ph),math.cos(th)));me=TM[random.randrange(4)];o=bpy.data.objects.new('q',me);S.collection.objects.link(o);o.location=Vector(p)+d*R;w=R*math.pi/n*.92;o.scale=(w,w,R*.03);o.rotation_mode='QUATERNION';o.rotation_quaternion=(d+Vector([random.gauss(0,.02) for _ in range(3)])).to_track_quat('Z','Y')
        cyl((p[0],p[1],p[2]+R),(p[0],p[1],p[2]+4),.008,.008,steel,8)
    TM=[]
    for m in T_:bpy.ops.mesh.primitive_cube_add(size=1,location=(0,-50,0));o=bpy.context.object;o.data.materials.append(m);TM.append(o.data)
    ball_((-1.15,1.5,2.05),.46);ball_((1.25,2.4,2.25),.36);ball_((.5,4.4,2.75),.42);bokeh(70,((-4,4),(4,8),(.1,3.4)),('#ffb52e','#ff4fa0','#ffe0b0','#ff7a3c'),.07,5)
    for x,c in((-2.6,'#ff4fa0'),(-1.1,'#ffb52e'),(1.2,'#ff4fa0'),(2.7,'#ffb52e')):beam((x,5,4.6),(x*.3,2.4,0),.05,.75,c,1.7)
    light((-1.6,-2.8,2.4),150,1.,(1,.9,.8),T);light((0,-.5,3.6),220,1.2,(1,.75,.85),(0,2.5,2.1));light((1.8,1.4,2.2),300,.6,(1,.55,.12),T);light((-1.8,1.3,1.9),260,.6,(1,.12,.5),T);light((.5,-2.4,1.9),34,.5,(1,.86,.76),(0,0,1.6*k));shot(.10,z=1.27*k)
if NAME=='electro':
    bg('#04060f',.5);bpy.ops.mesh.primitive_plane_add(size=60,location=(0,20,0));m=pm('fl','#05060c',.12);n=N(m);a=n.noise(3,5);n.bump(a.outputs[0],.2,.02);bpy.context.object.data.materials.append(m)
    for i in range(13):
        y=1.6+i*1.35;c=['#0a7dff','#b400ff','#ff1080'][i%3];g=glowm(c,2.6);w=1.75;h=2.75
        tube([(-w,y,.02),(-w,y,h*.62),(-w*.55,y,h),(w*.55,y,h),(w,y,h*.62),(w,y,.02)][0:6] if 0 else [(-w,y,.02),(-w,y,.021),(-w,y,h*.62)],.016,g);tube([(-w,y,h*.62),(-w*.5,y,h)],.016,g);tube([(-w*.5,y,h),(w*.5,y,h)],.016,g);tube([(w*.5,y,h),(w,y,h*.62)],.016,g);tube([(w,y,h*.62),(w,y,.02)],.016,g)
    for i in range(7):a=(i-3)*.17;cyl((0,16,1.5),(math.sin(a)*24,-6+16*(1-math.cos(a)),1.5+3.6*abs(math.sin(a*1.7))+.9),.006,.006,glowm('#19ff9a' if i%2 else '#0a9dff',3),8) if abs(a)>.1 else None
    ellip((0,19,1.45),(.95,.1,.95),glowm('#d9c8ff',2.6),48);bokeh(40,((-1.5,1.5),(2.5,9),(.3,2.6)),('#0a7dff','#b400ff'),.012,6)
    light((-1.6,-2.8,2.3),80,1.,(.9,.92,1),T);light((1.8,1.2,2.1),330,.6,(.1,.5,1),T);light((-1.8,1.2,1.8),330,.6,(.8,.08,.9),T);shot(.12,f=2.2)
if NAME=='rock':
    bg('#100404',.4);wall([(0,'#ff5a14'),(.42,'#b01a08'),(.56,'#3a0806'),(.8,'#080203')],10,20)
    for x in(-2.05,-1.35,1.35,2.05):
        for z in(.36,1.08):
            y=2.5;box((x,y,z),(.68,.36,.70),leather('#0e0e10',.5),bev=.012);box((x,y-.185,z),(.62,.012,.63),matte,bev=.004)
            for a in(-.145,.145):
                for b in(-.145,.145):cyl((x+a,y-.19,z+b),(x+a,y-.195,z+b),.125,.122,dsteel,56);cyl((x+a,y-.195,z+b),(x+a,y-.192,z+b),.112,.032,matte,56);ellip((x+a,y-.194,z+b),(.034,.007,.034),blk)
        box((x,2.5,1.56),(.68,.28,.24),leather('#0e0e10',.5),bev=.012);box((x,2.355,1.57),(.60,.01,.11),pm('pan','#b08d4a',.3,1),bev=.003);[cyl((x-.24+i*.07,2.35,1.57),(x-.24+i*.07,2.325,1.57),.015,.013,blk,20) for i in range(7)];ellip((x+.27,2.345,1.57),.008,glowm('#ff2a1a',20),12)
    def fire(x,y,w,h,sd):
        m=bpy.data.materials.new('fire');m.use_nodes=True;t=m.node_tree;t.nodes.clear();N_=t.nodes.new;L=t.links;o=N_('ShaderNodeOutputMaterial');mx=N_('ShaderNodeMixShader');tr=N_('ShaderNodeBsdfTransparent');e=N_('ShaderNodeEmission');uv=N_('ShaderNodeTexCoord');mp=N_('ShaderNodeMapping');mp.inputs['Scale'].default_value=(2.6*w,1.0*h,1);mp.inputs['Location'].default_value=(sd*3.1,sd*1.7,sd);ns=N_('ShaderNodeTexNoise');ns.inputs['Scale'].default_value=2.4;ns.inputs['Detail'].default_value=7;ns.inputs['Roughness'].default_value=.58;ns.inputs['Distortion'].default_value=1.4
        L.new(uv.outputs['UV'],mp.inputs[0]);L.new(mp.outputs[0],ns.inputs['Vector']);sp=N_('ShaderNodeSeparateXYZ');L.new(uv.outputs['UV'],sp.inputs[0])
        def M_(op,a,b):q=N_('ShaderNodeMath');q.operation=op;[L.new(v,q.inputs[i]) if hasattr(v,'node') else setattr(q.inputs[i],'default_value',v) for i,v in enumerate((a,b))];return q.outputs[0]
        ex=M_('ABSOLUTE',M_('SUBTRACT',sp.outputs[0],.5),0);side=M_('MULTIPLY',M_('POWER',M_('MULTIPLY',ex,2),3),.9);f=M_('SUBTRACT',M_('SUBTRACT',M_('ADD',ns.outputs[0],.42),M_('MULTIPLY',sp.outputs[1],.88)),side);r=N_('ShaderNodeValToRGB');el=r.color_ramp.elements;el.new(.5);el.new(.6)
        for q,(p,c) in zip(el,((.36,(0,0,0)),(.44,(.55,.03,.0)),(.56,(1,.20,.01)),(.78,(1,.62,.16)))):q.position=p;q.color=(*c,1)
        L.new(f,r.inputs[0]);L.new(r.outputs[0],e.inputs[0]);e.inputs[1].default_value=1.15;al=N_('ShaderNodeMapRange');al.inputs[1].default_value=.36;al.inputs[2].default_value=.58;L.new(f,al.inputs[0]);L.new(al.outputs[0],mx.inputs[0]);L.new(tr.outputs[0],mx.inputs[1]);L.new(e.outputs[0],mx.inputs[2]);L.new(mx.outputs[0],o.inputs[0])
        bpy.ops.mesh.primitive_plane_add(size=1,location=(x,y,h/2-.25),rotation=(math.pi/2,0,0));q=bpy.context.object;q.scale=(w,h,1);q.data.materials.append(m)
    for i,(x,y,w,h) in enumerate(((-1.5,1.5,1.7,1.9),(1.55,1.6,1.8,2.1),(0,4.2,7.5,3.2),(-.75,.9,1.1,1.25),(.95,.85,1.2,1.35))):fire(x,y,w,h,i+1.3)
    bpy.ops.mesh.primitive_plane_add(size=24,location=(0,8,0));bpy.context.object.data.materials.append(pm('fl','#0a0706',.3))
    M1=glowm('#ff8a2a',14)
    for _ in range(170):p=Vector((random.uniform(-1.8,1.8),random.uniform(-1.2,3),random.uniform(.3,2.7)));d=Vector((random.gauss(0,.4),0,1)).normalized()*random.uniform(.004,.022);cyl(p,p+d,.0018,.0012,M1,5)
    light((-1.5,-2.8,2.4),95,1.,(1,.9,.82),T);light((1.8,1.3,1.6),340,.7,(1,.25,.05),T);light((-1.8,1.3,1.5),300,.7,(1,.38,.08),T);light((0,-1.6,.1),14,1.2,(1,.35,.08),T);shot(.12,low=.12)
if NAME=='hip':
    bg('#0a1020',.6);wall([(0,'#1a1626'),(.5,'#3a2f55'),(.6,'#1c2240'),(.9,'#070a16')],70,130,2)
    def city(y,n,hm,sd,dens):
        random.seed(sd);bm=pm('bl','#0b0d14',.6);W1=[glowm(c,3.2) for c in('#ffc46a','#ffdca0','#ffb04a','#a8c8ff')];V=[[] for _ in W1]
        for i in range(n):
            w=random.uniform(2.2,4.2);x=(i-n/2)*3.4+random.uniform(-.8,.8);h=random.uniform(.35,1)*hm*(1-.45*math.exp(-(x/6)**2));box((x,y,h/2-6),(w,2.5,h),bm,bev=.02)
            for a in np.arange(-w/2+.25,w/2-.2,.42):
                for z in np.arange(.4,h-.4,.62):
                    if random.random()<dens:V[random.choices(range(4),(5,4,3,1))[0]].append((x+a,y-1.27,z-6))
        for m,q in zip(W1,V):
            v=[];f=[]
            for (x,yy,z) in q:o_=len(v);v+=[(x-.12,yy,z-.18),(x+.12,yy,z-.18),(x+.12,yy,z+.18),(x-.12,yy,z+.18)];f.append((o_,o_+1,o_+2,o_+3))
            me=bpy.data.meshes.new('w');me.from_pydata([tuple(map(float,a)) for a in v],[],f);o=bpy.data.objects.new('w',me);S.collection.objects.link(o);me.materials.append(m)
    city(46,20,26,3,.34);city(30,14,17,5,.30)
    m=pm('roof','#15171d',.25);n=N(m);a=n.noise(1.4,6,.6);r=n.ramp(a.outputs[0],[(.42,.03),(.6,.55)]);n.l(r.outputs[0],n.p.inputs['Roughness']);b=n.noise(40,4);n.bump(b.outputs[0],.15,.01);bpy.ops.mesh.primitive_plane_add(size=16,location=(0,2,0));bpy.context.object.data.materials.append(m);box((0,3.4,.42),(16,.35,.84),pm('brk','#2a2024',.8),bev=.02);box((0,3.4,.87),(16,.45,.07),pm('cap','#3a3a42',.6),bev=.01)
    for i in range(34):x=-2.6+i*.158;z=1.95-.22*math.sin(math.pi*((i%17)/16));ellip((x,2.6,z),.017,glowm('#ffb84a',16),12)
    tube([(-2.7+i*.158,2.6,1.975-.22*math.sin(math.pi*(((i)%17)/16))) for i in range(35)],.003,blk)
    m=pm('rain','#c8d8ff',.1,Alpha=.35,Emission_Color=(.6,.7,1,1),Emission_Strength=.5)
    random.seed(9)
    for _ in range(420):x,y,z=random.uniform(-2.2,2.2),random.uniform(-1.4,4),random.uniform(-.2,3);cyl((x,y,z),(x-.012,y,z-random.uniform(.05,.12)),.0008,.0008,m,4)
    light((-1.6,-2.8,2.3),130,1.,(1,.88,.76),T);light((1.8,1.3,2.2),290,.6,(1,.6,.16),T);light((-1.8,1.3,2.),260,.6,(.3,.4,1),T);shot(.12)
TOUR=dict(country=('nashville',2.6,(1,.86,.66),(1,.42,.14),(1,.70,.30)),jazz=('neworleans',2.2,(1,.86,.8),(.55,.18,1),(1,.62,.18)),latin=('mexico',2.4,(1,.86,.74),(1,.16,.45),(1,.55,.14)),arcade=('tokyo',2.4,(1,.9,.95),(1,.10,.42),(.1,.6,1)),orch=('vienna',2.6,(1,.92,.82),(1,.72,.34),(1,.2,.14)))
if NAME in TOUR:                                                 # these stand on their album's World Tour stage
    BACKDROP,COVER_Y,c0,c1,c2=TOUR[NAME];k_=k;exec(open(HERE+'venues.py').read());k=k_;bg('#20182c',.5);T=(0,0,1.3*k)
    light((-1.6,-2.8,2.4),190,1.,c0,T);light((1.8,1.3,2.2),300,.6,c1,T);light((-1.8,1.3,1.9),280,.6,c2,T);shot(.12,dist=3.4,lens=78,f=2.4,low=.10)
S.cycles.transparent_max_bounces=24;S.cycles.max_bounces=5;render(HERE+f'build/a_{NAME}{"" if SZ>=700 else "_t"}.png',SZ,SZ,SM);print(NAME,'ok')
