import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/';os.makedirs(HERE+'build/people/anim',exist_ok=True)
import sys;K=sys.argv[1];ARG=sys.argv[2:];sys.argv=['x']
exec(open(HERE+'perf.py').read())
from mathutils import Matrix
from PIL import Image,ImageDraw,ImageFilter
OUT=HERE+'build/people/';os.makedirs(OUT,exist_ok=True)
_rn=render
def render(p,*a):
    if 'test' in p or 'face_' in p or not os.path.exists(p):_rn(p,*a)
CAST=dict(
 nova=dict(sex='female',eth={'asian':.65,'caucasian':.35},skin='#d2a184',lip='#8c3244',eyes=('#5a4028','#2f1c10'),old=.1,muscle=.1,weight=-.35,face={'*cheek-bones-incr':.5,'chin-triangle':.3,'*eye-corner2-up':.4,'nose-scale-horiz-decr':.3,'*eye-height2-decr':.25},rim=(.12,.62,1),rim2=(.85,.12,.7),stance=dict(yaw=-.34,headyaw=.22,tilt=.07,nod=.05)),
 riff=dict(sex='male',eth={'caucasian':1},skin='#c1866a',lip='#985a4c',eyes=('#7f9aa0','#3f5a66'),old=.34,muscle=.3,weight=-.1,face={'*cheek-bones-incr':.6,'chin-width-incr':.4,'chin-prominent-incr':.3,'nose-hump-incr':.3,'*eye-height2-decr':.2,'*eye-corner2-up':.5,'eyebrows-angle-down':.5},rim=(1,.22,.08),rim2=(.35,.5,1),stance=dict(yaw=-.28,headyaw=.14,tilt=.05,nod=.08)),
 koa=dict(sex='male',eth={'asian':.5,'african':.25,'caucasian':.25},skin='#8f5b3e',lip='#7a443a',eyes=('#4a2e1a','#24140a'),old=.2,muscle=.7,weight=.35,face={'chin-width-incr':.5,'nose-scale-horiz-incr':.4,'*eye-height2-decr':.2},rim=(.08,.85,.7),rim2=(1,.5,.15),stance=dict(yaw=-.3,headyaw=.2,tilt=.04,nod=.03)),
 dazzle=dict(sex='female',eth={'african':1},skin='#6b412c',lip='#7c2438',eyes=('#3a2414','#1a0e08'),old=.16,muscle=.2,weight=-.1,face={'*cheek-bones-incr':.6,'chin-triangle':.2,'*eye-height2-decr':.35},rim=(1,.62,.12),rim2=(1,.15,.5),stance=dict(yaw=-.36,headyaw=.25,tilt=.08,nod=.0)),
 scratch=dict(sex='male',eth={'african':.45,'caucasian':.55},skin='#a3704e',lip='#84503f',eyes=('#4a3018','#2a180c'),old=.14,muscle=.15,weight=.05,face={'chin-width-incr':.2,'*eye-height2-decr':.25,'*cheek-bones-incr':.3},rim=(1,.75,.12),rim2=(.3,.4,1),stance=dict(yaw=-.32,headyaw=.18,tilt=.06,nod=.06)))
C=CAST[K];P=Perf(C['sex'],C['eth'],C['skin'],C['lip'],C['eyes'],{**C['face']},C['old'],C['muscle'],C['weight'],C['stance']);r=P.B;k=P.k
Wz=r.h['spine05'][2]+.03;nk=r.h['neck01'][2];An=r.h['foot.L'][2];SH=r.h['upperarm01.L'];WR=r.h['wrist.L'];AV=(WR-SH)
def at(x):return (np.array([abs(x[0]),x[1],x[2]])-SH)@AV/(AV@AV)      # 0 shoulder .. 1 wrist
torso=lambda c:abs(c[0])<.3 and c[2]>Wz-.16*k
def top(n,m,sleeve,low,neck,off=.012,grow=.09,stiff=6,open_=None,coll=(),sim=26,solid=.0025,loose=.014,hi=.08,sub=2):
    def cut(x):
        q=min(x[2]-low,sleeve-at(x) if abs(x[0])>SH[0]*.9 else 1,neck(x))
        return min(q,open_(x)) if open_ else q
    return P.garment(n,lambda c:c[2]>low-.05 and c[2]<nk+hi and at(c)<sleeve+.12 and not(abs(c[0])<.28 and c[2]<Wz-.12*k-.05 and False),lambda x:off+loose*(x[2]<1.22*k)+.006*(at(x)>.3 and abs(x[0])>.2),m,pin=lambda x:1. if x[2]>nk-.05 else 0,grow=grow,sim=sim,stiff=stiff,sub=sub,cut=cut,coll=coll,solid=solid)
crew=lambda d=.0:(lambda x:nk-.012-d-.5*max(0,-x[1]-.02)+.12*abs(x[0])-x[2] if abs(x[0])<.1 else 1)
vee=lambda d:(lambda x:min(nk+.0+.1*abs(x[0])-x[2],1 if x[1]>-.02 else abs(x[0])*2.4+(nk-d)-x[2]) if abs(x[0])<.12 else 1)
def pants(m,off=.010,flare=0,grow=.09,low=.085,stiff=8,cuff=0):
    kn=r.h['lowerleg01.L'][2]
    return P.garment('pants',lambda c:c[2]<Wz+.06 and c[2]>.03 and not(abs(c[0])>.24 and c[2]>.75*k),lambda x:off+flare*max(0,(kn+.05-x[2])/kn)**1.2,m,pin=lambda x:1. if x[2]>Wz-.02 or (cuff and x[2]<low+.02) else 0,grow=grow,sim=24,stiff=stiff,sub=1,cut=lambda x:min(Wz+.02-x[2],x[2]-low))
def belt(m,bm,off=.022):
    P.garment('belt',lambda c:abs(c[2]-Wz)<.06 and abs(c[0])<.24,off,m,sim=0,sub=2,sm=2,solid=.003,cut=lambda x:min(x[2]-(Wz-.016),Wz+.018-x[2]))
    c=near((0,-.3,Wz),.03);box(c,(.05,.012,.036),bm,rz=C['stance']['yaw']*.9)
def near(q,off,src=TI):                                    # posed surface point nearest a rest-space point
    ids=sorted({i for f in src for i,_ in f});v=r.v[ids];d=np.linalg.norm(v-np.array(q),axis=1);w=np.argsort(d)[:4];a=P.p[ids][w].mean(0);c=P.p[ids];cz=P.p[ids][np.abs(v[:,2]-q[2])<.04].mean(0) if (np.abs(v[:,2]-q[2])<.04).any() else a;n=a-cz;n[2]=0;return a+n/(np.linalg.norm(n)+1e-9)*off
def box(p,s,m,rz=0,bev=.002,M=None):
    bpy.ops.mesh.primitive_cube_add(size=1,location=p,rotation=(0,0,rz));o=bpy.context.object;o.scale=s;bpy.ops.object.transform_apply(location=False,rotation=False);q=o.modifiers.new('b','BEVEL');q.width=bev;q.segments=3;o.data.materials.append(m);OBJ.append(o);o.data.polygons.foreach_set('use_smooth',[True]*6);return o
def tube(pts,rad,m,cyc=False,taper=None,res=6):
    c=bpy.data.curves.new('t','CURVE');c.dimensions='3D';c.bevel_depth=rad;c.bevel_resolution=res;c.use_fill_caps=True;s_=c.splines.new('POLY' if len(pts)>24 else 'NURBS');s_.points.add(len(pts)-1)
    for q,p,i in zip(s_.points,pts,range(len(pts))):q.co=(*map(float,p),1);q.radius=taper(i/(len(pts)-1)) if taper else 1
    if s_.type=='NURBS':s_.order_u=min(4,len(pts));s_.use_endpoint_u=not cyc
    s_.use_cyclic_u=cyc;s_.resolution_u=10;c.materials.append(m);o=bpy.data.objects.new('t',c);S.collection.objects.link(o);OBJ.append(o);return o
def plate(out,th,m,bev=.004,holes=(),smooth_=True,axis='y'):
    c=bpy.data.curves.new('p','CURVE');c.dimensions='2D';c.fill_mode='BOTH';c.extrude=th;c.bevel_depth=bev;c.bevel_resolution=4;c.resolution_u=16
    for pts in(out,*holes):
        s_=c.splines.new('NURBS' if smooth_ else 'POLY');s_.points.add(len(pts)-1)
        for q,p in zip(s_.points,pts):q.co=(*p,0,1)
        s_.use_cyclic_u=True
        if smooth_:s_.order_u=3
    c.materials.append(m);o=bpy.data.objects.new('p',c);S.collection.objects.link(o);o.rotation_euler=(math.pi/2,0,0);OBJ.append(o);return o
def grp(n0,M):
    bpy.context.view_layer.update()
    for o in OBJ[n0:]:o.matrix_world=M@o.matrix_world
def cyl(a,b,ra,rb,m,v=40):
    a,b=Vector(a),Vector(b);d=b-a;bpy.ops.mesh.primitive_cone_add(vertices=v,radius1=ra,radius2=rb,depth=d.length,location=(a+b)/2);o=bpy.context.object;o.rotation_mode='QUATERNION';o.rotation_quaternion=d.to_track_quat('Z','Y');q=o.modifiers.new('b','BEVEL');q.width=min(ra,rb,.004)*.4+1e-4;q.segments=2;q.limit_method='ANGLE';bpy.ops.object.shade_smooth();o.data.materials.append(m);OBJ.append(o);return o
def tor(p,R,t,m,rot_=(0,0,0)):bpy.ops.mesh.primitive_torus_add(location=p,rotation=rot_,major_radius=R,minor_radius=t,major_segments=64,minor_segments=16);o=bpy.context.object;bpy.ops.object.shade_smooth();o.data.materials.append(m);OBJ.append(o);return o
steel=pm('steel','#b9bcc4',.22,1);dsteel=pm('dst','#3a3d45',.38,1);gold=pm('gold','#d9a441',.2,1);blk=pm('blk','#0b0b0d',.35);matte=pm('mat','#121215',.6);bone=pm('bone','#d8ccb4',.5)
def glowm(c,e):return pm('gl',c,.4,Emission_Color=(*lin(c),1),Emission_Strength=e)
def edge(o,m,rad,test):
    import bmesh
    a=np.empty(len(o.data.vertices)*3,np.float32);o.data.attributes['rest'].data.foreach_get('vector',a);a=a.reshape(-1,3);b=bmesh.new();b.from_mesh(o.data);ids=sorted({v.index for e in b.edges if e.is_boundary for v in e.verts});b.free();c=coords(o)
    for sg in(-1,1):
        q=[i for i in ids if test(a[i]) and a[i][0]*sg>0];q.sort(key=lambda i:a[i][2]);p=c[q]
        if len(p)>6:
            z=np.array([p[max(0,i-2):i+3].mean(0) for i in range(len(p))]);tube(z[::2]+np.array([0,-.004,0]),rad,m)
def chain(m,drop,rad,link=.011,off=.016):
    Q=[]
    for i in range(72):
        t=2*math.pi*i/72;y=-math.cos(t);f=max(0,math.cos(t));Q.append(near((math.sin(t)*(.075+.012*f),-.02-.075*math.cos(t),nk+.012-drop*f**1.6),off))
    Q=np.array(Q)
    for _ in range(5):Q=(np.roll(Q,1,0)+2*Q+np.roll(Q,-1,0))/4
    d=np.linalg.norm(np.roll(Q,-1,0)-Q,axis=1).sum();n=int(d/link/1.05);cum=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]
    for i in range(n):
        s_=d*i/n;j=min(np.searchsorted(cum,s_),len(Q)-1);a=Q[j-1];b=Q[j];v=Vector(b-a);o=tor(tuple(a+(b-a)*.5),link*.62,rad,m);o.scale=(1.25,.8,1);o.rotation_mode='QUATERNION';o.rotation_quaternion=v.to_track_quat('X','Z' if i%2 else 'Y')
    return Q
HX=lambda q:tuple(P.hw(np.array(q)))
HM=Matrix.Translation(P.hd)@Matrix(P.Rh.tolist()).to_4x4()
OVER=[]
sideburn=lambda h:not(abs(h[0])>.052 and h[1]<-.05 and h[2]<.085)
hairline=lambda h,z=.098:h[2]>z-max(0,h[1]+.045)*1.35 and h[2]>-.03 and sideburn(h)
F0=dict(old=0)
if K=='riff':
    pants(fabric('#1b1c22',.8,wear='#33363f'));tee=top('tee',fabric('#101013',.9,wear='#1d1d22'),.36,Wz-.05,crew());belt(leather('#1a120d'),steel)
    vest=top('vest',leather('#191516',.36),.10,Wz-.015,crew(-.006),off=.030,grow=0,sim=0,open_=lambda x:(abs(x[0])-.062-.05*max(0,x[2]-1.15*k)) if x[1]<-.01 else 1,coll=(tee,),solid=.005,loose=.016);OVER=[tee,vest];edge(vest,steel,.0022,lambda a:a[1]<0 and abs(a[0])<.11 and a[2]<nk-.05)
    P.shoes(leather('#17110e'),pm('sole','#0a0a0a',.7));P.brows('#4a3322',1.25);P.beard('#5b3d26',.036,15000);chain(steel,.13,.0016,.010)
    HAIR=lambda flat,over:P.hair(lambda h:hairline(h),15000,lambda h:.36,lambda h:np.array([math.tanh((h[0]-.010+rng.normal()*.004)/.007)*.9,.55,.05]),'#553820',tip='#8c6640',grav=.93,wave=.007,freq=1.5,clump=.62,over=over,flat=flat)
if K=='nova':
    pants(leather('#0f1014',.34),off=.006,grow=.035,stiff=25);tee=top('top',fabric('#15161d',.7,wear='#20222c'),.05,Wz-.09,crew(.01),off=.007,loose=.004,sim=0)
    jk=leather('#14151c',.3);j=top('jacket',jk,.95,Wz+.045,crew(-.012),off=.024,grow=0,sim=0,open_=lambda x:(abs(x[0])-.045-.10*max(0,x[2]-1.05*k)) if x[1]<-.01 else 1,coll=(tee,),solid=.0045,loose=.007);OVER=[tee,j];cy=glowm('#0a9dff',2);edge(j,cy,.0024,lambda a:a[1]<0 and abs(a[0])<.12 and a[2]<nk-.02)
    P.garment('collar',lambda c:c[2]>nk-.03 and c[2]<nk+.075 and abs(c[0])<.12,.026,jk,sim=0,sub=2,solid=.005,cut=lambda x:min(x[2]-(nk-.02),nk+.035-x[2],(abs(x[0])-.035) if x[1]<-.01 else 1))
    P.shoes(leather('#0e0e11'),pm('sole','#0a0a0a',.6),puff=.008);P.brows('#1a1412',.62,1)
    HAIR=lambda flat,over:P.hair(lambda h:hairline(h,.092),17000,lambda h:.235+.03*(h[0]>0),lambda h:np.array([math.tanh((h[0]+.024+rng.normal()*.003)/.006)*.8,(.05 if h[1]<-.03 else .3),.05]),'#15101a',tip='#7a3cff',grav=.95,wave=.0015,freq=1,clump=.35,over=over,flat=flat,rough=.26,jit=.05)
if K=='koa':
    pants(fabric('#b9a684',.9,wear='#cdbd9e',fold=.8),off=.007,grow=.10,stiff=6,flare=.02);im=Image.new('RGB',(2048,2048),'#0d2a2e');dr=ImageDraw.Draw(im);random.seed(5)
    for _ in range(420):
        x,y=random.randrange(2048),random.randrange(2048);a=random.uniform(0,6.28);c=random.choice(['#1f6a5e','#17524f','#d9c79a','#c4633a','#2c8a78']);L=random.uniform(26,60)
        if random.random()<.55:
            for q in range(9):
                b=a+(q-4)*.26;l=L*(1-.07*abs(q-4));dr.polygon([(x,y),(x+l*.55*math.cos(b-.1),y+l*.55*math.sin(b-.1)),(x+l*math.cos(b),y+l*math.sin(b)),(x+l*.55*math.cos(b+.1),y+l*.55*math.sin(b+.1))],fill=c)
        else:
            for q in range(5):b=a+q*1.2566;u,v=x+L*.3*math.cos(b),y+L*.3*math.sin(b);dr.ellipse([u-L*.24,v-L*.24,u+L*.24,v+L*.24],fill=c)
            dr.ellipse([x-5,y-5,x+5,y+5],fill='#f0d060')
    im.save(HERE+'build/print.png');m=fabric('#ffffff',.75);n=N(m);t_=n.a('TexImage');t_.image=bpy.data.images.load(HERE+'build/print.png');uv=n.a('UVMap');mp=n.a('Mapping');mp.inputs['Scale'].default_value=(5,5,5);n.l(uv.outputs[0],mp.inputs[0]);n.l(mp.outputs[0],t_.inputs[0]);n.l(t_.outputs[0],n.p.inputs['Base Color'])
    j=top('shirt',m,.40,Wz-.075,vee(.17),off=.018,grow=.09,stiff=6,loose=.036);OVER=[j];P.shoes(leather('#4a2c1a'),pm('sole','#1a120c',.7));P.brows('#140d0a',1.35);P.beard('#140e0b',.011,14000)
    Q=chain(leather('#2a1a10'),.12,.0012,.007);o=near((0,-.3,nk-.112),.022);plate([(0,.02),(.009,0),(0,-.022),(-.009,0)],.002,bone,.003).location=tuple(o)
    HAIR=lambda flat,over:(P.hair(lambda h:hairline(h),15000,lambda h:.012+.0*h[2] if h[2]<.055 else .135-.55*max(0,h[1]+.0)*.6,lambda h:np.array([-h[0]*3.5,.95,.02]),'#120c0a',grav=.0,wave=.002,freq=2,clump=.5,over=(),flat=flat,lift=.08,near=.0035,rough=.34),
        None if flat else bun())
    def bun():
        c=np.array([0,.055,.158]);A=[]
        for i in range(2600):
            u=rng.normal(size=3);u/=np.linalg.norm(u);w=rng.normal(size=3);w-=u*(w@u);w/=np.linalg.norm(w);R_=.027*rng.uniform(.8,1.05);A.append([P.hw(c+(u*math.cos(t)+w*math.sin(t))*R_*np.array([1,1,.85])) for t in np.linspace(0,2.6,14)])
        strands(A,hairmat('#120c0a',.34),.00011,.00005);tor(HX((0,.045,.138)),.017,.004,blk)
if K=='dazzle':
    g_=pm('seq','#d99a2b',.22,1);n=N(g_);v=n.a('TexVoronoi');v.inputs['Scale'].default_value=210;c=n.a('TexCoord');n.l(c.outputs['Object'],v.inputs['Vector']);sp=n.a('SeparateColor');n.l(v.outputs['Color'],sp.inputs[0]);rr=n.a('MapRange');rr.inputs[3].default_value=.1;rr.inputs[4].default_value=.5;n.l(sp.outputs[0],rr.inputs[0]);n.l(rr.outputs[0],n.p.inputs['Roughness'])
    x=n.a('Mix',data_type='VECTOR');ge=n.a('NewGeometry');sb=n.a('VectorMath',operation='SUBTRACT');sb.inputs[1].default_value=(.5,.5,.5);n.l(v.outputs['Color'],sb.inputs[0]);sc=n.a('VectorMath',operation='SCALE');sc.inputs['Scale'].default_value=.75;n.l(sb.outputs[0],sc.inputs[0]);ad=n.a('VectorMath',operation='ADD');n.l(ge.outputs['Normal'],ad.inputs[0]);n.l(sc.outputs[0],ad.inputs[1]);nm=n.a('VectorMath',operation='NORMALIZE');n.l(ad.outputs[0],nm.inputs[0]);n.l(nm.outputs[0],n.p.inputs['Normal'])
    pants(g_,off=.008,flare=.06,grow=.05,low=.05,stiff=10);j=top('body',g_,.93,Wz-.04,vee(.115),off=.008,grow=.05,stiff=14,loose=.004);OVER=[j];belt(leather('#120d0b',.3),gold,.016);P.shoes(leather('#c08a2a',.3),gold,puff=.006,sl=.03);P.brows('#120b08',.95,1)
    for sg in(-1,1):tor(HX((sg*.088,-.004,-.034)),.026,.0018,gold,(math.pi/2,0,.25*sg))
    def afro(flat,over):
        p,nr=P.scalp(lambda h:hairline(h,.096),15000);P_=[];c=np.array([0,.012,.062])
        for a in p:
            h=P.hl(a);u=h-c;u/=np.linalg.norm(u);u=u+rng.normal(size=3)*.10;u/=np.linalg.norm(u);L=rng.uniform(.085,.118);e1=np.cross(u,[.3,.2,1]);e1/=np.linalg.norm(e1);e2=np.cross(u,e1);ph=rng.random()*6.28;f=rng.uniform(4.5,6.5)
            t=np.linspace(0,1,34);q=h+u*(t*L)[:,None]+(e1*np.cos(ph+t*f*6.28)[:,None]+e2*np.sin(ph+t*f*6.28)[:,None])*.0052*np.minimum(t*5,1)[:,None]
            if flat:
                v=q-np.array([0,-.005,.085]);R_=np.linalg.norm(v,axis=1);m_=q[:,2]>flat(q);q[m_]=np.array([0,-.005,.085])+v[m_]*np.minimum(1,.106/R_[m_])[:,None]
            P_.append(P.hw(q))
        strands(P_,hairmat('#1a100c',.5),.00016,.00010)
    HAIR=afro
if K=='scratch':
    pants(fabric('#2b2e27',.9,wear='#3b3f36',fold=.9),off=.022,grow=.12,stiff=6,low=.09,cuff=1);tee=top('tee',fabric('#e8e4da',.9,wear='#f2eee6'),.3,Wz-.075,crew(),off=.010,loose=.012)
    bm=fabric('#b07a1a',.45,sc=1400,fold=.9,wear='#c98f28',sheen=.4);j=top('bomber',bm,.94,Wz-.0,crew(-.012),off=.036,grow=0,sim=0,open_=lambda x:(abs(x[0])-.055-.03*max(0,x[2]-1.1*k)) if x[1]<-.01 else 1,coll=(tee,),solid=.006,loose=.024);OVER=[tee,j];rb=fabric('#17171b',.9,sc=300)
    P.garment('rib',lambda c:c[2]>nk-.03 and c[2]<nk+.06 and abs(c[0])<.12,.030,rb,sim=0,sub=2,solid=.006,cut=lambda x:min(x[2]-(nk-.02),nk+.018-x[2],(abs(x[0])-.045) if x[1]<-.01 else 1))
    P.garment('hem',lambda c:abs(c[2]-Wz)<.09 and abs(c[0])<.25,.046,rb,sim=0,sub=2,solid=.006,cut=lambda x:min(x[2]-(Wz-.035),Wz+.012-x[2],(abs(x[0])-.055) if x[1]<-.01 else 1))
    P.garment('cuffs',lambda c:at(c)>.75 and abs(c[0])>.3,.020,rb,sim=0,sub=2,solid=.005,cut=lambda x:min(at(x)-.87,.97-at(x)));edge(j,steel,.002,lambda a:a[1]<0 and abs(a[0])<.1 and a[2]<nk-.04)
    P.shoes(fabric('#e9e6df',.6,fold=.1),pm('sole','#f2efe8',.5),puff=.013,sl=.018);P.brows('#17100c',1.2);P.beard('#17100c',.006,13000);chain(gold,.17,.0030,.013,.020)
    HAIR=lambda flat,over:P.hair(lambda h:hairline(h,.096),20000,lambda h:.0035+.020*min(1,max(0,(h[2]-.062)/.045)),lambda h:np.array([h[0]*4,.05,1.]),'#130d0b',grav=0,wave=.0016,freq=16,clump=.72,over=(),flat=None,lift=.6,near=.001,locks=900,rough=.45,steps=12)
# an undershirt colour on the covered torso, so no skin shows where cloth layers meet
UC=dict(nova='#15161d',riff='#101013',koa='#0d2a2e',dazzle='#b8801f',scratch='#e8e4da')[K];P.body.data.materials.append(fabric(UC,.85,fold=.1));_hi=nk-.17 if K!='koa' else Wz+.10
_v=P.B.v;_f=[1 if (c:=_v[[i for i,_ in f]].mean(0))[2]>Wz-.22 and c[2]<_hi and abs(c[0])<.19 else 0 for f in ALLB];P.body.data.polygons.foreach_set('material_index',_f);P.body.data.update()
# ---------- lights: warm key, coloured rims
light((-1.5,-2.8,2.5),105,1.1,(1,.92,.84),(0,0,1.25));light((1.7,1.3,2.1),260,.6,C['rim'],(0,0,1.25));light((-1.8,1.3,1.7),190,.6,C['rim2'],(0,0,1.15));light((1.6,-2.6,.9),30,1.6,(.75,.82,1),(0,0,1));light((0,-3,.2),12,1.5,(1,.85,.75),(0,0,.7))
look((0,-6.4,1.12),(0,0,.955),108*.985)
N_BODY=len(OBJ);PERSON=lambda:[o for o in OBJ]
# ---------- gear
def dome(rad,c,cutz,m,face=None,seg=96):
    import bmesh
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=seg*3//4,radius=1);o=bpy.context.object;b=bmesh.new();b.from_mesh(o.data)
    for v in b.verts:v.co=Vector((v.co.x*rad[0]+c[0],v.co.y*rad[1]+c[1],v.co.z*rad[2]+c[2]))
    bmesh.ops.delete(b,geom=[v for v in b.verts if v.co.z<cutz or (face and face(v.co))],context='VERTS');b.to_mesh(o.data);b.free();bpy.ops.object.shade_smooth();o.data.materials.append(m);q=o.modifiers.new('s','SOLIDIFY');q.thickness=.004;OBJ.append(o);return o
def grid(fn,nu,nv,m,th=.003):
    v=[fn(i/(nu-1),j/(nv-1)) for j in range(nv) for i in range(nu)];f=[(j*nu+i,j*nu+i+1,(j+1)*nu+i+1,(j+1)*nu+i) for j in range(nv-1) for i in range(nu-1)];me=bpy.data.meshes.new('g');me.from_pydata([tuple(map(float,q)) for q in v],[],f);o=bpy.data.objects.new('g',me);S.collection.objects.link(o);me.materials.append(m);me.polygons.foreach_set('use_smooth',[True]*len(f));q=o.modifiers.new('s','SOLIDIFY');q.thickness=th;q.offset=0;OBJ.append(o);return o
hc=(0,-.010,.078);hr=(.101,.119,.094)
def head_gear(g):
    n0=len(OBJ);z=.084
    if g=='g_cap':
        m=fabric('#15161a',.85,wear='#1e2026',fold=.25);dome((hr[0]+.003,hr[1]+.002,hr[2]+.004),hc,z-.004,m)
        grid(lambda u,v:(lambda a:((hr[0]+.004+.004*v)*math.sin(a)*(1-.05*v),hc[1]-(hr[1]+.001)*math.cos(a)-.074*v*math.cos(a*.92)**.8,z-.001-.020*v-.030*abs(math.sin(a))**2.2*v))((u-.5)*2.35),40,14,m,.0035)
        for i in range(6):
            a=i*math.pi/3+.52;tube([(math.sin(a)*(hr[0]+.004)*math.cos(t),hc[1]+math.cos(a)*(hr[1]+.003)*math.cos(t),hc[2]+(hr[2]+.005)*math.sin(t)) for t in np.linspace(.08,1.5,14)],.0009,matte)
        ellip((0,hc[1],hc[2]+hr[2]+.005),(.006,.006,.003),matte);o=plate([(.011*(1 if i%2==0 else .45)*math.sin(i*math.pi/5),.011*(1 if i%2==0 else .45)*math.cos(i*math.pi/5)) for i in range(10)],.001,gold,.0006,smooth_=False);o.scale=(1.5,)*3;o.rotation_euler=(math.pi/2-.42,0,0);o.location=(0,hc[1]-hr[1]*.915,.122)
    if g=='g_straw':
        m=pm('straw','#cdb488',.75);n=N(m);w=n.a('TexWave');w.inputs['Scale'].default_value=160;w2=n.a('TexWave',bands_direction='Z');w2.inputs['Scale'].default_value=160;c=n.a('TexCoord');n.l(c.outputs['Object'],w.inputs['Vector']);n.l(c.outputs['Object'],w2.inputs['Vector']);b=n.bump(w.outputs[0],.5,.001);n.bump(w2.outputs[0],.5,.001,b)
        def cr(u,v):
            a=u*2*math.pi;R=1.035-.17*v**1.5 if v<.82 else (1.035-.17*.82**1.5)*max(0,1-(v-.82)/.18)**.55;zz=z-.004+.098*min(1,v/.82)+.006*math.sin(max(0,(v-.82)/.18)*1.57);x,y=math.sin(a)*(hr[0]+.003)*R,hc[1]-math.cos(a)*(hr[1]+.002)*R
            zz-=.024*math.exp(-(x/.022)**2)*(v>.6)*min(1,(v-.6)/.25);pin=.012*math.exp(-((abs(a-math.pi)-2.45)/.32)**2)*v;x-=math.copysign(pin,x);return(x,y,zz)
        grid(cr,90,34,m);grid(lambda u,v:(lambda a:(math.sin(a)*(hr[0]+.004+.062*v),hc[1]-math.cos(a)*(hr[1]+.003+.062*v),z-.004-.016*v*max(0,math.cos(a))+.018*v**2.2*max(0,-math.cos(a)+.35)+.010*v**2*abs(math.sin(a))))(u*2*math.pi),90,12,m)
        grid(lambda u,v:(lambda a:(math.sin(a)*(hr[0]+.0065)*(1.03-.02*v),hc[1]-math.cos(a)*(hr[1]+.0055)*(1.03-.02*v),z-.001+.026*v))(u*2*math.pi),90,5,fabric('#15110f',.6,fold=.1),.002)
    if g=='g_horn':
        st=pm('iron','#5b5d63',.42,1);n=N(st);a=n.noise(38,6,.7);n.bump(a.outputs[0],.5,.003);q=n.ramp(a.outputs[0],[(.35,(.02,.018,.016)),(.62,lin('#6d6f76'))]);n.l(q.outputs[0],n.p.inputs['Base Color'])
        dome((hr[0]+.006,hr[1]+.006,hr[2]+.012),hc,z-.006,st)
        for zz in(0,):grid(lambda u,v:(lambda a:(math.sin(a)*(hr[0]+.0105),hc[1]-math.cos(a)*(hr[1]+.0105),z-.008+.024*v))(u*2*math.pi),90,4,dsteel,.004)
        tube([(0,hc[1]-(hr[1]+.010)*math.cos(t),hc[2]+(hr[2]+.013)*math.sin(t)) for t in np.linspace(.1,3.0,30)],.006,dsteel)
        for i in range(22):a=i*2*math.pi/22;ellip((math.sin(a)*(hr[0]+.013),hc[1]-math.cos(a)*(hr[1]+.013),z+.004),.0034,steel,12)
        hb=pm('horn','#b9a588',.45);n=N(hb);w=n.noise(26,5,.6,1.5);q=n.ramp(w.outputs[0],[(.3,lin('#5a4632')),(.65,lin('#cbb797'))]);n.l(q.outputs[0],n.p.inputs['Base Color']);n.bump(w.outputs[0],.5,.004)
        for s_ in(-1,1):cyl((s_*(hr[0]-.004),hc[1],.112),(s_*(hr[0]+.022),hc[1],.122),.026,.022,dsteel);tube([(s_*(hr[0]+.012),hc[1],.118),(s_*.165,hc[1]-.004,.128),(s_*.200,hc[1]-.012,.168),(s_*.196,hc[1]-.030,.222),(s_*.172,hc[1]-.046,.262)],.0215,hb,taper=lambda t:max(.04,1-t**1.25))
    if g=='g_disco':
        c=(0,-.006,.060);R=(.122,.139,.128);fc=lambda v:v.y<-.045 and v.z<.088;dome(R,c,-.03,blk,fc);T=[pm('t',x,.05,1) for x in('#e8eaf2','#aeb8d0','#d0a8c0','#8fa0c0')];random.seed(1);n=21
        for i in range(1,n):
            th=math.pi*i/n;m_=max(4,int(2*math.pi*math.sin(th)*.13/.0175))
            for j in range(m_):
                ph=2*math.pi*j/m_;d=Vector((math.sin(th)*math.cos(ph),math.sin(th)*math.sin(ph),math.cos(th)));p=Vector((d.x*(R[0]+.001)+c[0],d.y*(R[1]+.001)+c[1],d.z*(R[2]+.001)+c[2]))
                if p.z<-.026 or (p.y<-.04 and p.z<.094):continue
                bpy.ops.mesh.primitive_cube_add(size=1,location=p);o=bpy.context.object;o.scale=(.0162,.0162,.003);o.rotation_mode='QUATERNION';o.rotation_quaternion=Vector((d.x/R[0],d.y/R[1],d.z/R[2])).to_track_quat('Z','Y');o.data.materials.append(random.choice(T));OBJ.append(o)
        tube([(s_*.115,-.045,-.02) if i==0 else p for s_ in(1,) for i,p in enumerate([(0,0,0),(.118,-.052,.05),(.092,-.098,.090),(0,-.146,.094),(-.092,-.098,.090),(-.118,-.052,.05),(-.115,-.045,-.02)])],.0045,matte)
    if g in('g_phones','g_antenna'):
        slim=g=='g_antenna';w_=.008 if slim else .013;big=K=='dazzle';Rz=.163 if not big else .163
        for s2 in((0,) if not slim else (0,)):
            grid(lambda u,v:(lambda a:(math.cos(a)*.1015,-.004+(v-.5)*w_*2.2,.030+math.sin(a)*(Rz-.030)*1.03))(math.pi*u),60,5,matte if not slim else dsteel,.006 if not slim else .003)
        for s_ in((-1,1)):
            cyl((s_*.088,-.004,.020),(s_*.104,-.004,.020),.040 if not slim else .027,.041 if not slim else .027,matte,64);cyl((s_*.104,-.004,.020),(s_*.120,-.004,.020),.038 if not slim else .023,.030 if not slim else .019,dsteel if slim else blk,64);tor((s_*.119,-.004,.020),.024 if not slim else .015,.0016,gold if not slim else steel,(0,math.pi/2,0));tube([(s_*.104,-.004,.065),(s_*.112,-.004,.045),(s_*.114,-.004,.022)],.0026,steel)
        if slim:
            tube([(.112,-.02,.012),(.103,-.07,-.018),(.062,-.118,-.034),(.030,-.130,-.036)],.0021,matte);ellip((.024,-.131,-.036),(.009,.006,.006),matte);cyl((-.112,.004,.035),(-.124,.012,.215),.0026,.0012,steel,12);ellip((-.1242,.0122,.217),.0048,glowm('#ff3b2b',14),16);tor((.121,-.004,.020),.019,.0016,glowm('#0a9dff',2.2),(0,math.pi/2,0))
    if g=='g_crown':
        c0=(hr[0]+.004,hr[1]+.003);grid(lambda u,v:(lambda a:(math.sin(a)*(c0[0]+.006*v),hc[1]-math.cos(a)*(c0[1]+.006*v),.098+(.016+.034*abs(math.cos(a*4.5))**1.5)*v))(u*2*math.pi),181,9,gold,.0028);tor((0,hc[1],.099),1,.003,gold);OBJ[-1].scale=(c0[0]+.001,c0[1]+.001,1);OBJ[-1].data.transform(Matrix.Identity(4))
        kill(OBJ[-1]);tube([(math.sin(a)*(c0[0]+.001),hc[1]-math.cos(a)*(c0[1]+.001),.099) for a in np.linspace(0,2*math.pi,60)],.0032,gold)
        for i in range(9):a=(i)*2*math.pi/9;ellip((math.sin(a)*(c0[0]+.0075),hc[1]-math.cos(a)*(c0[1]+.0075),.152),.0042,gold,16);ellip((math.sin(a)*(c0[0]+.004),hc[1]-math.cos(a)*(c0[1]+.004),.113),(.0052,.0052,.0068),pm('ruby','#8a0a1e' if i%2 else '#0c2f7a',.05,Coat_Weight=1.),16)
    grp(n0,HM);return OBJ[n0:]
def face_gear(g):
    n0=len(OBJ);lz=pm('lens','#0a0a0e',.04,Coat_Weight=1.);ey=.0388
    def temple(m,x=.066,y=-.098,t=.0016):
        for s_ in(-1,1):tube([(s_*x,y,ey+.006),(s_*.080,-.055,ey+.006),(s_*.0905,-.004,ey+.004),(s_*.088,.014,ey-.012)],t,m)
    if g=='f_star':        # gold aviators
        O=[(-.027,.013),(-.012,.0185),(.012,.018),(.0265,.012),(.0275,-.002),(.020,-.020),(.004,-.0275),(-.014,-.0235),(-.0255,-.008)];lz=pm('lens','#2a1608',.05,Coat_Weight=1.)
        for s_ in(-1,1):
            o=plate([(x*s_,z) for x,z in O],.0006,lz,.0004);o.location=(s_*.0345,-.1135,ey-.002);o.rotation_euler=(math.pi/2-.10,0,-s_*.17)
            f=tube([(x*s_*1.0,0,z) for x,z in O],.0011,gold,True);f.location=(s_*.0345,-.1145,ey-.002);f.rotation_euler=(-.10,0,-s_*.17)
        tube([(-.010,-.1185,ey+.011),(0,-.1205,ey+.0125),(.010,-.1185,ey+.011)],.0011,gold);tube([(-.012,-.1185,ey+.004),(0,-.122,ey+.005),(.012,-.1185,ey+.004)],.0010,gold);temple(gold,.062,-.107,.0011)
    if g=='f_visor':
        def V_(r0,z0,z1):return lambda u,v:(lambda a:(math.sin(a)*r0*.080/.1,-math.cos(a)*r0*1.15-.0,z0+(z1-z0)*v-.004*abs(math.sin(a))))((u-.5)*2.5)
        grid(V_(.1055,ey-.017,ey+.018),60,8,pm('vis','#06070c',.05,Coat_Weight=1.),.003);grid(V_(.1077,ey-.0008,ey+.0032),60,3,glowm('#0a9dff',2.4),.0012);grid(V_(.1068,ey+.016,ey+.021),60,3,dsteel,.003);temple(dsteel,.079,-.040,.003)
    if g=='f_pixel':       # heavy black frames
        O=[(-.026,.0165),(0,.0185),(.0285,.0175),(.029,.004),(.021,-.0165),(-.004,-.0195),(-.0225,-.013)];I=[(x*.80,z*.76-.0004) for x,z in O]
        for s_ in(-1,1):
            o=plate([(x*s_,z) for x,z in O],.0017,blk,.0012,holes=([(x*s_,z) for x,z in I],));o.location=(s_*.034,-.1145,ey);o.rotation_euler=(math.pi/2-.08,0,-s_*.15);o=plate([(x*s_*1.12,z*1.12) for x,z in I],.0004,lz,.0002);o.location=(s_*.034,-.1135,ey);o.rotation_euler=(math.pi/2-.08,0,-s_*.15)
        tube([(-.010,-.1185,ey+.007),(0,-.1205,ey+.009),(.010,-.1185,ey+.007)],.0028,blk);temple(blk,.064,-.106,.0024)
    grp(n0,HM);return OBJ[n0:]
GX=Vector(P.gx.tolist());GZ=(Vector((0,-.12,1))-GX*GX.dot(Vector((0,-.12,1)))).normalized();GY=GZ.cross(GX)
IM=Matrix.Translation(P.gc)@Matrix((GX,GY,GZ)).transposed().to_4x4()@Matrix.Scale(k,4)
def strings(n,x0,x1,w0,w1,y=-.030):
    for i in range(n):t=i/(n-1)-.5;tube([(x0,y,t*w0),(x1,y+.006,t*w1)],.00045+.0003*(i/n),steel)
def neck(x0,x1,w,wood,board,frets,head):
    box(((x0+x1)/2,-.010,0),(x1-x0,.022,w),wood,bev=.006);box(((x0+x1)/2,-.0225,0),(x1-x0,.006,w*1.02),board,bev=.001)
    for i in range(frets):box((x1-(x1-x0)*(1-2**(-(i+1)/12))*1.35,-.0262,0),(.0016,.002,w),steel,bev=.0004) if (1-2**(-(i+1)/12))*1.35<1 else None
    head(x1)
def tuners(x,n,z,step,m,both=False):
    for i in range(n):
        for s_ in((-1,1) if both else (1,)):cyl((x+i*step,-.016,s_*z*.45),(x+i*step,-.030,s_*z*.45),.0035,.003,m,16);ellip((x+i*step,-.008,s_*(z+.012)),(.006,.004,.008),m,16);cyl((x+i*step,-.008,s_*z*.6),(x+i*step,-.008,s_*(z+.01)),.0016,.0016,m,8)
def strap(m,a=(.13,.012,.055)):
    p0=IM@Vector(a);s_=Vector(P.B.P['upperarm01.L'].tolist());n_=Vector(P.B.P['neck01'].tolist());t=s_.lerp(n_,.45)+Vector((0,-.01,.062));f=Vector((0,-.075,0))
    pts=[p0,p0.lerp(t,.35)+f*1.0,p0.lerp(t,.75)+f*.85,t+Vector((0,-.03,.004)),t+Vector((0,.05,-.01)),t+Vector((-.05,.13,-.12))];o=tube(pts,.0018,m);c=o.data;c.bevel_mode='PROFILE' if False else 'ROUND';c.extrude=.020;return o
def inst(g):
    n0=len(OBJ);wood=pm('w','#8a5a2e',.3,Coat_Weight=.6);rose=pm('ro','#24130c',.45);lac=lambda c:pm('lac',c,.35,Coat_Weight=.5,Coat_Roughness=.12)
    knob=lambda x,z:cyl((x,-.026,z),(x,-.040,z),.0095,.0085,blk,24)
    if g=='i_start':
        O=[(-.215,.03),(-.19,.115),(-.10,.150),(-.02,.118),(.045,.112),(.135,.142),(.150,.112),(.105,.062),(.098,.0),(.115,-.058),(.140,-.098),(.112,-.122),(.03,-.112),(-.05,-.128),(-.13,-.165),(-.205,-.120),(-.225,-.04)];m=lac('#0e4a7c');plate(O,.017,m,.007)
        o=plate([(-.10,.085),(.0,.085),(.09,.075),(.09,-.045),(.02,-.075),(-.06,-.085),(-.13,-.105),(-.12,-.04),(-.10,.02)],.0008,pm('pg','#e6e1d3',.3),.0006);o.location=(0,-.0245,0);neck(.085,.545,.044,wood,rose,21,lambda x:(plate([(0,.024),(.03,.040),(.10,.052),(.165,.046),(.172,.020),(.13,-.012),(.06,-.024),(0,-.024)],.006,wood,.002).__setattr__('location',(x,-.004,0)),tuners(x+.03,6,.040,.021,steel)))
        for x in(.045,-.015,-.075):box((x,-.028,0),(.018,.010,.075),pm('pu','#efeadd',.35),bev=.004)
        box((-.135,-.029,0),(.030,.012,.070),steel,bev=.002);strings(6,-.14,.545,.052,.036);knob(-.115,-.085);knob(-.155,-.110);tube([(-.12,-.03,-.03),(-.09,-.055,-.045),(-.02,-.062,-.060)],.0022,steel)
    if g=='i_flame':
        m=lac('#a30509');O=[(.105,.055),(.02,.095),(-.12,.185),(-.265,.262),(-.292,.215),(-.20,.085),(-.125,.0),(-.20,-.095),(-.292,-.225),(-.262,-.272),(-.11,-.185),(.02,-.095),(.105,-.055)];plate([(x*1.0,z*.92) for x,z in O for _ in(0,1)],.016,m,.007);o=plate([(x*.72+.01,z*.60) for x,z in O for _ in(0,1)],.0008,blk,.0006);o.location=(0,-.0235,0)
        neck(.085,.545,.044,pm('eb','#1a0d0a',.35),rose,22,lambda x:(plate([(0,.024),(.05,.046),(.19,.078),(.13,.0),(.19,-.078),(.05,-.046),(0,-.024)],.006,m,.002,smooth_=False).__setattr__('location',(x,-.004,0)),tuners(x+.045,3,.040,.032,steel,True)))
        for x in(.045,-.055):box((x,-.029,0),(.038,.012,.074),steel,bev=.004)
        box((-.105,-.030,0),(.018,.012,.070),steel,bev=.003);strings(6,-.11,.545,.052,.036);knob(-.17,-.10);knob(-.20,-.14)
    if g=='i_uke':
        m=pm('koa','#8c4f22',.22,Coat_Weight=.8);n=N(m);w=n.a('TexWave');w.inputs['Scale'].default_value=34;w.inputs['Distortion'].default_value=7;w.inputs['Detail'].default_value=3;c=n.a('TexCoord');n.l(c.outputs['Object'],w.inputs['Vector']);q=n.ramp(w.outputs[0],[(.2,lin('#6a3413')),(.8,lin('#a8662f'))]);n.l(q.outputs[0],n.p.inputs['Base Color'])
        O=[(-.205,0),(-.195,.065),(-.13,.100),(-.055,.080),(.0,.062),(.06,.076),(.105,.052),(.113,0),(.105,-.052),(.06,-.076),(.0,-.062),(-.055,-.080),(-.13,-.100),(-.195,-.065)];plate(O,.032,m,.004);cyl((.012,-.0365,0),(.012,-.037,0),.031,.031,pm('hole','#050302',.9),48);tor((.012,-.0368,0),.033,.0022,bone,(math.pi/2,0,0));neck(.10,.40,.036,m,rose,14,lambda x:(plate([(0,.019),(.02,.028),(.09,.032),(.10,.0),(.09,-.032),(.02,-.028),(0,-.019)],.006,m,.002).__setattr__('location',(x,-.004,0)),tuners(x+.032,2,.026,.036,steel,True)));box((-.115,-.041,0),(.016,.010,.072),rose,bev=.003);strings(4,-.115,.40,.040,.028,-.044)
    if g=='i_keytar':
        b=lac('#e9e9ee');box((-.03,0,0),(.52,.040,.165),b,bev=.012);box((.385,-.002,.012),(.42,.032,.050),b,bev=.012);box((-.03,-.0225,.012),(.485,.004,.135),matte,bev=.002)
        for i in range(17):box((-.255+i*.0275,-.027,-.020),(.0258,.010,.085),pm('ky','#f4f2ec',.25),bev=.002)
        for i in range(16):
            if i%7 not in(2,6):box((-.241+i*.0275,-.034,.0),(.014,.012,.050),blk,bev=.002)
        for i in range(8):cyl((-.23+i*.032,-.025,.058),(-.23+i*.032,-.036,.058),.006,.005,dsteel,20)
        box((.09,-.026,.058),(.11,.004,.030),glowm('#0a9dff',1.3),bev=.002)
        for i in range(5):box((.27+i*.045,-.019,.012),(.026,.006,.022),glowm(['#0a9dff','#ff1080'][i%2],1.2),bev=.003)
    if g=='i_mic':
        cyl((-.50,-.03,0),(.44,-.03,0),.0095,.0095,gold,32);cyl((-.53,-.03,0),(-.50,-.03,0),.075,.070,gold,64);cyl((.08,-.03,0),(.13,-.03,0),.013,.013,blk);cyl((.44,-.03,0),(.50,-.03,0),.012,.019,blk);cyl((.50,-.03,0),(.62,-.03,0),.017,.0235,gold,48);o=ellip((.655,-.03,0),(.034,.030,.030),dsteel,48);tor((.632,-.03,0),.0285,.004,gold,(0,math.pi/2,0));m=pm('grille','#c9c9cf',.25,1);
        for i in range(-3,4):a=i*.38;tor((.655+.034*math.sin(a),-.03,0),.0305*math.cos(a),.0011,m,(0,math.pi/2,0))
        for i in range(6):o=tor((.655,-.03,0),.0318,.0011,m,(math.pi/2,0,0));o.rotation_euler=(i*math.pi/6,0,0)
        tube([(.50,-.03,-.01),(.40,-.05,-.08),(.20,-.06,-.12),(.0,-.05,-.16),(-.12,-.03,-.30)],.0035,matte)
    if g=='i_boom':
        b=pm('case','#26272c',.4,.3);box((.10,.005,0),(.60,.13,.27),b,bev=.012);box((.10,-.062,0),(.575,.006,.245),matte,bev=.003)
        for s_ in(-1,1):x=.10+s_*.185;cyl((x,-.062,-.020),(x,-.070,-.020),.092,.090,steel,72);cyl((x,-.070,-.020),(x,-.062,-.020),.082,.030,blk,72);ellip((x,-.066,-.020),(.026,.010,.026),dsteel);tor((x,-.069,-.020),.070,.0035,matte,(math.pi/2,0,0))
        box((.10,-.066,-.035),(.125,.008,.082),dsteel,bev=.003);box((.10,-.071,-.030),(.085,.003,.040),pm('win','#0a0a0c',.1),bev=.002)
        for i in range(6):box((.10-.05+i*.02,-.068,-.095),(.016,.012,.012),steel,bev=.002)
        box((.10,-.066,.090),(.54,.005,.040),pm('dial','#0d0d10',.15),bev=.002)
        for i in range(26):
            for j in range(int(1+4*abs(math.sin(i*.9)*math.cos(i*.37)))):box((-.14+i*.0125,-.069,.079+j*.0062),(.0092,.002,.004),glowm('#ff9a1f' if j<3 else '#ff3322',5),bev=.0003)
        for s_ in(-1,1):cyl((.36,-.066,.090+s_*0),(.36,-.078,.090),.013,.012,steel,32)
        tube([(-.14,.0,.135),(-.14,.0,.185),(.34,.0,.185),(.34,.0,.135)],.010,matte)
    if g=='i_uke':grp(n0,Matrix.Translation((.085,0,0))@Matrix.Scale(1.12,4))
    grp(n0,IM)
    if g not in('i_mic',):strap(leather('#15100d'))
    return OBJ[n0:]
def back(g):
    n0=len(OBJ);yw=C['stance']['yaw']*.5;B0=P.B.P['spine01'];cx,cy=float(B0[0]),float(B0[1])
    if g=='b_cape':
        n=60;me=bpy.data.meshes.new('c');sL=P.B.P['upperarm01.L']+np.array([0,.045,.035]);sR=P.B.P['upperarm01.R']+np.array([0,.045,.035]);nk_=P.B.P['neck01']+np.array([0,.065,.02]);V=[]
        for j in range(n):
            for i in range(n):
                u,v=i/(n-1),j/(n-1);t=(sR*(1-u*2)+nk_*(u*2)) if u<.5 else (nk_*(2-u*2)+sL*(u*2-1));w=(u-.5);V.append((t[0]+w*.75*v+.0,t[1]+.10*v+.05+.035*math.sin(u*31)*min(1,v*4),t[2]-v*1.30*k))
        me.from_pydata([tuple(map(float,x)) for x in V],[],[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(n-1) for i in range(n-1)]);o=bpy.data.objects.new('c',me);S.collection.objects.link(o);OBJ.append(o);vm=fabric('#160a0d',.8,fold=.2,sheen=.9,wear='#220d12');rd=fabric('#7a0a16',.45,fold=.15,sheen=.7);me.materials.append(vm);me.materials.append(rd);g_=o.vertex_groups.new(name='pin');g_.add(list(range(n)),1,'REPLACE');P.collider(P.body)
        q=o.modifiers.new('cl','CLOTH');q.settings.vertex_group_mass='pin';q.settings.mass=.3;q.settings.tension_stiffness=q.settings.compression_stiffness=15;q.settings.bending_stiffness=.6;q.point_cache.frame_end=50
        for f_ in range(1,46):S.frame_set(f_)
        o=baked(o);S.frame_set(1);q=o.modifiers.new('s','SOLIDIFY');q.thickness=.004;q.material_offset=1;q.offset=0;q=o.modifiers.new('ss','SUBSURF');q.levels=0;q.render_levels=1;o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons));tube([sR,nk_+np.array([-.05,-.02,.02]),nk_+np.array([.05,-.02,.02]),sL],.012,vm)
    if g=='b_speakers':
        gr=fabric('#1a1b1f',.9,sc=2600,fold=0)
        for s_ in(-1,1):
            x=s_*.52
            for zz in(.33,.98):box((x,.62,zz),(.60,.34,.62),leather('#101012',.5),bev=.012);box((x,.445,zz),(.55,.012,.56),gr,bev=.004)
            for zz in(.33,.98):
                for a in(-.13,.13):
                    for b in(-.13,.13):cyl((x+a,.440,zz+b),(x+a,.437,zz+b),.112,.110,dsteel,64);cyl((x+a,.437,zz+b),(x+a,.4385,zz+b),.100,.030,matte,64);ellip((x+a,.437,zz+b),(.030,.006,.030),blk)
            box((x,.62,1.40),(.60,.26,.20),leather('#101012',.5),bev=.012);box((x,.485,1.41),(.55,.01,.10),pm('pan','#b08d4a',.3,1),bev=.003);[cyl((x-.22+i*.063,.48,1.41),(x-.22+i*.063,.455,1.41),.014,.012,blk,24) for i in range(7)];ellip((x+.245,.478,1.41),.006,glowm('#ff2a1a',20),12)
    if g=='b_wings':
        for s_ in(-1,1):
            for i in range(7):
                a=1.32-i*.30;L_=.80-.055*i;b=Vector((cx+s_*.07,cy+.17,1.30*k));e=b+Vector((s_*math.cos(a)*L_,.05,math.sin(a)*L_));md=b.lerp(e,.55)+Vector((s_*math.sin(a)*.05,0,.03));tube([b,md,e],.0085,glowm('#0a7dff' if i%2==0 else '#b400ff',1.5),taper=lambda t:1-.45*t);tube([b+Vector((0,.012,0)),md+Vector((0,.014,0)),e+Vector((0,.012,0))],.0055,dsteel);
            box((cx+s_*.05,cy+.16,1.28*k),(.09,.05,.26),dsteel,bev=.01)
    if g=='b_kraken':
        m=pm('oct','#3a4a4e',.16,Coat_Weight=1.,Subsurface_Weight=.1);n=N(m);a=n.noise(16,6,.65,.8);q=n.ramp(a.outputs[0],[(.32,lin('#121c22')),(.55,lin('#2c4a4c')),(.75,lin('#7a4a44'))]);n.l(q.outputs[0],n.p.inputs['Base Color']);n.bump(a.outputs[0],.6,.004);su=pm('su','#b98a78',.3,Coat_Weight=.6)
        for s_ in(-1,1):
            for pts in([(.03,.18,1.25),(.24,.20,1.42),(.42,.17,1.30),(.58,.16,1.50),(.52,.15,1.74),(.40,.13,1.78)],[(.03,.18,1.12),(.28,.22,1.12),(.46,.17,.93),(.68,.16,1.02),(.78,.15,1.24),(.70,.13,1.34)],[(.03,.18,.98),(.24,.22,.82),(.36,.18,.52),(.58,.16,.42),(.74,.14,.58),(.68,.12,.70)]):
                Q=[Vector((cx+s_*x,cy+y,z*k)) for x,y,z in pts];Q=[Q[0]*2-Q[1]]+Q+[Q[-1]*2-Q[-2]];c=[]
                for i in range(1,len(Q)-2):
                    for t_ in range(14):t=t_/14;A,B_,C_,D_=Q[i-1:i+3];c.append(.5*((2*B_)+(C_-A)*t+(2*A-5*B_+4*C_-D_)*t*t+(3*B_-A-3*C_+D_)*t**3))
                c.append(Q[-2]);N_=len(c);rad=lambda t:.056*(1-t)**.8+.006;tube(c,1,m,taper=rad,res=10)
                for i in range(4,N_-2,2):
                    t=i/(N_-1);R_=rad(t);d=(c[i+1]-c[i-1]).normalized();sd=d.cross(Vector((0,-1,0)))
                    for w in(-.45,.45):p=c[i]+(Vector((0,-1,0))*.86+sd*w).normalized()*R_;o=tor(tuple(p),R_*.24,R_*.10,su);o.rotation_mode='QUATERNION';o.rotation_quaternion=(p-c[i]).to_track_quat('Z','Y')
    if g=='b_gears':
        br=pm('brass','#9a7430',.32,1);n=N(br);a=n.noise(20,6,.7);q=n.ramp(a.outputs[0],[(.35,lin('#4a3314')),(.65,lin('#b8893c'))]);n.l(q.outputs[0],n.p.inputs['Base Color']);cu=pm('cu','#7a3f22',.35,1)
        def wheel(x,z,R_,m,y,nt,sp):
            O=[]
            for i in range(nt):
                for da,rr_ in((-.30,.93),(-.17,1.03),(.17,1.03),(.30,.93)):a=2*math.pi*(i+da)/nt;O.append((R_*rr_*math.cos(a),R_*rr_*math.sin(a)))
            H=[[(R_*.80*math.cos(a),R_*.80*math.sin(a)) if f<2 else (R_*.24*math.cos(a),R_*.24*math.sin(a)) for f,a in enumerate(())] for _ in()];hs=[]
            for j in range(sp):
                a0=2*math.pi*j/sp+.13;a1=2*math.pi*(j+1)/sp-.13;hs.append([(R_*.80*math.cos(a),R_*.80*math.sin(a)) for a in np.linspace(a0,a1,14)]+[(R_*.26*math.cos(a),R_*.26*math.sin(a)) for a in np.linspace(a1-.12,a0+.12,8)])
            o=plate(O,.014,m,.003,holes=hs,smooth_=False);o.location=(cx+x,cy+y,z*k);cyl((cx+x,cy+y-.035,z*k),(cx+x,cy+y+.02,z*k),R_*.13,R_*.15,dsteel)
        wheel(0,1.28,.56,br,.30,40,6);wheel(-.58,.78,.25,cu,.24,20,5);wheel(.60,.84,.29,dsteel,.26,24,5);wheel(.50,1.62,.16,cu,.22,14,4)
    return OBJ[n0:]
# ---------- render plan
import time;T0=time.time()
def hold(v):
    for o in BODYO+HAIRO:o.is_holdout=v
def vis(lst,v):
    for o in lst:o.hide_render=not v
def drop(l):
    for o in list(l):kill(o)
HATS=['','g_cap','g_phones','g_straw','g_horn','g_disco','g_antenna','g_crown'];FACE=['f_star','f_visor','f_pixel'];INST=['i_start','i_uke','i_mic','i_keytar','i_flame','i_boom'];BACK=['b_cape','b_speakers','b_wings','b_kraken','b_gears']
BODYO=list(OBJ);HAIRO=[];sz,sp=700,26
exec(open(HERE+'gear2.py').read());exec(open(HERE+'gear3.py').read());MODE=dict(i_painted='strum',i_clock='strum',i_lava='strum',i_coffin='strum',i_katana='strum',i_violin='strum',i_gold='strum',i_start='strum',i_flame='strum',i_uke='strum',i_keytar='keys',i_boom='tap',i_mic='grip')
class Mover:
    """Moves the forearms and hands of the finished, dressed figure. Cloth follows the skin beneath it."""
    def __init__(s):
        from scipy.spatial import cKDTree
        B=P.B;s.G={b:B.G[b].copy() for b in ORD};s.P={b:B.P[b].copy() for b in ORD};s.kids={b:[c for c in ORD if s.under(c,b)] for b in ('lowerarm01.R','wrist.R','lowerarm01.L','wrist.L')}
        T=cKDTree(P.p[:13380]);s.it=[]
        for o in BODYO:
            if o.type!='MESH' or (np.array(o.matrix_world)-np.eye(4)).any():continue       # only cloth and skin move
            c=coords(o);d,i=T.query(c);w=W[i]*(d<.07)[:,None];cols=[ORD.index(b) for b in s.kids['lowerarm01.R']+s.kids['lowerarm01.L']]
            if w[:,cols].sum()>0:s.it.append((o,c.copy(),w))
    def under(s,c,b):
        while c:
            if c==b:return True
            c=RIG[c]['parent']
        return False
    def pose(s,strum=0,wrist=0,twist=0,curl=(0,0,0,0),slot=0,press=0):
        G=dict(s.G);Q=dict(s.P)
        def turn(root,pivot,R):
            for b in s.under_all(root):G[b]=R@G[b];Q[b]=R@(Q[b]-pivot)+pivot
        n=np.array(GY);
        if strum:turn('lowerarm01.R',s.P['lowerarm01.R'],rot(n,strum))
        wr=Q['wrist.R'].copy()
        if wrist:turn('wrist.R',wr,rot(n,wrist))
        if twist:turn('wrist.R',wr,rot(wr-Q['lowerarm01.R'],twist))
        def bend(sd,vals):
            f=Q['finger3-1'+sd]-Q['wrist'+sd];sidev=Q['finger2-1'+sd]-Q['finger5-1'+sd];
            for i,v in zip(range(2,6),vals):
                for j in(1,2):
                    if v:turn(f'finger{i}-{j}{sd}',Q[f'finger{i}-{j}{sd}'].copy(),rot(sidev*(1 if sd=='.R' else -1),v*(1 if j==1 else .8)))
        bend('.R',curl)
        if slot:turn('lowerarm01.L',s.P['lowerarm01.L'],rot(n,slot));turn('wrist.L',Q['wrist.L'].copy(),rot(n,-slot*.8))
        if press:bend('.L',press)
        for o,c,w in s.it:
            x=c.copy()
            for k_,b in enumerate(ORD):
                if np.allclose(G[b],s.G[b],atol=1e-9) and np.allclose(Q[b],s.P[b],atol=1e-9):continue
                m=w[:,k_]>1e-4
                if m.any():D_=G[b]@s.G[b].T;x[m]+=w[m,k_:k_+1]*(((c[m]-s.P[b])@D_.T+Q[b])-c[m])
            setco(o,x)
        P.B.P.update({b:Q[b] for b in()});return max(1,0)
    def under_all(s,b):
        if b not in s.kids:s.kids[b]=[c for c in ORD if s.under(c,b)]
        return s.kids[b]
RF=[-1,-.5,0,.5,1]
def right(mode,t):
    if mode=='strum':return dict(strum=t*.15,wrist=t*.24)
    if mode=='keys':return dict(strum=t*.035,wrist=t*.05,curl=(t*.22,-t*.22,t*.22,-t*.22))
    if mode=='tap':return dict(strum=t*.06,wrist=t*.10,curl=(t*.12,)*4)
    return dict(twist=t*.20,curl=(t*.10,t*.05,-t*.05,-t*.10))
LF=[(-.105,(.12,-.10,.05,0)),(-.035,(-.10,.12,-.05,.10)),(.035,(.10,.05,-.12,-.05)),(.105,(-.12,.0,.10,.12))]       # one fret position per lane
def rects(M_):
    from bpy_extras.object_utils import world_to_camera_view as w2
    out=[];S.render.resolution_x=S.render.resolution_y=700;bpy.context.view_layer.update()
    base={id(o):c for o,c,_ in M_.it}
    for side in(0,1):
        lo=np.array([1e9,1e9]);hi=-lo
        poses=[right(m,t) for m in('strum','keys','tap','grip') for t in(-1,1)] if side==0 else [dict(slot=a,press=b) for a,b in LF]
        for q in poses:
            M_.pose(**q)
            for o,c,_ in M_.it:
                x=coords(o);mv=np.linalg.norm(x-c,axis=1)>.0012
                for v in np.concatenate([x[mv],c[mv]])[::3]:p=w2(S,cam,Vector(v.tolist()));e=np.array([p.x*700,(1-p.y)*700]);lo=np.minimum(lo,e);hi=np.maximum(hi,e)
        out.append([int(max(0,lo[0]-9)),int(max(0,lo[1]-9)),int(min(700,hi[0]+9)),int(min(700,hi[1]+9))])
    M_.pose();return out
def crop(path,r):
    S.render.use_border=S.render.use_crop_to_border=True;S.render.border_min_x=r[0]/700;S.render.border_max_x=r[2]/700;S.render.border_min_y=1-r[3]/700;S.render.border_max_y=1-r[1]/700;render(path,700,700,sp);S.render.use_border=False
if ARG and ARG[0]=='anim':
    AN=OUT+'anim/';os.makedirs(AN,exist_ok=True);n0=len(OBJ);HAIR(None,tuple(OVER));HAIRO=OBJ[n0:];M_=Mover();RC=rects(M_);only=ARG[1:];BN=K+'_new' if only else K   # poses for later instruments keep their own crop
    json.dump(RC,open(AN+BN+'.json','w'));print(K,RC)
    for mode in(['strum'] if only else ['strum','keys','tap','grip']):
        for i,t in enumerate(RF):M_.pose(**right(mode,t));crop(AN+f'{BN}_body_{mode}_{i}.png',RC[0])
    for i,(a,b) in enumerate(LF):M_.pose(slot=a,press=b);crop(AN+f'{BN}_body_L_{i}.png',RC[1])
    hold(True)
    for g in(only or INST):
        q=inst(g)
        for i,t in enumerate(RF):M_.pose(**right(MODE[g],t));crop(AN+f'{K}_{g}_R_{i}.png',RC[0])
        for i,(a,b) in enumerate(LF):M_.pose(slot=a,press=b);crop(AN+f'{K}_{g}_L_{i}.png',RC[1])
        drop(q)
elif ARG and ARG[0]=='test':
    sz,sp=800,20;n0=len(OBJ);HAIR(None if ARG[1] in('-','g_phones','g_antenna') else lambda h:h[...,2]*0+.075,tuple(OVER));HAIRO=OBJ[n0:]
    if ARG[1]!='-':head_gear(ARG[1])
    if ARG[2]!='-':face_gear(ARG[2])
    if ARG[3]!='-':inst(ARG[3])
    if ARG[4]!='-':back(ARG[4])
    render(OUT+f'test_{K}.png',sz,sz,sp)
    c=P.hw(np.array([0,-.02,.03]));look((c[0]+.05,-3,c[2]+.02),(c[0],0,c[2]-.05),190);render(OUT+f'face_{K}.png',560,560,28)
elif ARG and ARG[0]=='new':                                  # only the later, harder gear
    if ARG[1:]:HATS2,FACE2,INST2,BACK2=[[g for g in L if g in ARG[1:]] for L in(HATS2,FACE2,INST2,BACK2)]   # or just the named pieces
    n1=len(OBJ);HF=None
    for g in HATS2:
        fl=None if g in('g_halo','g_plume') else (lambda h:h[...,2]*0+.075)
        if (fl is None)!=HF:drop(HAIRO);n1=len(OBJ);HAIR(fl,tuple(OVER));HAIRO=OBJ[n1:];HF=fl is None
        q=head_gear(g);render(OUT+f'{K}_{g}.png',sz,sz,sp);drop(q)
    hold(True)
    for g in FACE2:q=face_gear(g);render(OUT+f'{K}_{g}.png',sz,sz,sp);drop(q)
    for g in INST2:q=inst(g);render(OUT+f'{K}_{g}.png',sz,sz,sp);drop(q)
    hold(False);vis(BODYO+HAIRO,False)
    for g in BACK2:q=back(g);render(OUT+f'{K}_{g}.png',sz,sz,sp);drop(q)
    if K=='riff':
        for g in HATS2+FACE2+INST2:q=(head_gear if g[0]=='g' else face_gear if g[0]=='f' else inst)(g);[setattr(o,'hide_render',True) for o in q if g[0]=='i' and o.data and abs(getattr(o.data,'extrude',0)-.020)<1e-5];render(OUT+f'thumb_{g}.png',1100 if g[0]!='i' else sz,1100 if g[0]!='i' else sz,24);drop(q)
else:
    for g in HATS:
        fl=None if g in('','g_phones','g_antenna') else (lambda h:h[...,2]*0+.075)
        if g in('','g_cap'):drop(HAIRO);n0=len(OBJ);HAIR(fl,tuple(OVER));HF,HC=HAIRO,None;HAIRO=OBJ[n0:]
        if g=='':HATS_N=1
        if g in('g_phones','g_antenna') and fl is None and g!='':drop(HAIRO);n0=len(OBJ);HAIR(None,tuple(OVER));HAIRO=OBJ[n0:]
        if g in('g_straw',):drop(HAIRO);n0=len(OBJ);HAIR(fl,tuple(OVER));HAIRO=OBJ[n0:]
        if g=='g_crown':drop(HAIRO);n0=len(OBJ);HAIR(fl,tuple(OVER));HAIRO=OBJ[n0:]
        q=head_gear(g) if g else [];render(OUT+f'{K}_{g or "bare"}.png',sz,sz,sp);drop(q)
    hold(True)
    for g in FACE:q=face_gear(g);render(OUT+f'{K}_{g}.png',sz,sz,sp);drop(q)
    for g in INST:q=inst(g);render(OUT+f'{K}_{g}.png',sz,sz,sp);drop(q)
    hold(False);vis(BODYO+HAIRO,False)
    for g in BACK:q=back(g);render(OUT+f'{K}_{g}.png',sz,sz,sp);drop(q)
    if K=='riff':
        for g in HATS[1:]+FACE+INST:q=(head_gear if g[0]=='g' else face_gear if g[0]=='f' else inst)(g);[setattr(o,'hide_render',True) for o in q if g[0]=='i' and o.data and abs(getattr(o.data,'extrude',0)-.020)<1e-5];render(OUT+f'thumb_{g}.png',1100 if g[0]!='i' else sz,1100 if g[0]!='i' else sz,24);drop(q)
print(K,'done',round(time.time()-T0))
