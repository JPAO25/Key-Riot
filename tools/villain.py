import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/';os.makedirs(HERE+'build',exist_ok=True)
import sys;K=sys.argv[1];ATT=sys.argv[2]=='b' or sys.argv[2]=='solo';STAGE=sys.argv[2] in('play','solo');ARG=sys.argv[3:];sys.argv=['x']
# usage: villain.py NAME a|b        half-length portrait, calm or attacking
#        villain.py NAME play|solo  full length with an instrument: five strokes, or one raised-arm attack pose
exec(open(HERE+'perf.py').read())
from mathutils import Matrix
from PIL import Image,ImageDraw,ImageFilter
OUT=HERE+'build/people/';os.makedirs(OUT,exist_ok=True)
CAST=dict(
 nova=dict(sex='female',eth={'asian':.65,'caucasian':.35},skin='#d2a184',lip='#8c3244',eyes=('#5a4028','#2f1c10'),old=.1,muscle=.1,weight=-.35,face={'*cheek-bones-incr':.5,'chin-triangle':.3,'*eye-corner2-up':.4,'nose-scale-horiz-decr':.3,'*eye-height2-decr':.25},rim=(.12,.62,1),rim2=(.85,.12,.7),stance=dict(yaw=-.34,headyaw=.22,tilt=.07,nod=.05)),
 riff=dict(sex='male',eth={'caucasian':1},skin='#c1866a',lip='#985a4c',eyes=('#7f9aa0','#3f5a66'),old=.34,muscle=.3,weight=-.1,face={'*cheek-bones-incr':.6,'chin-width-incr':.4,'chin-prominent-incr':.3,'nose-hump-incr':.3,'*eye-height2-decr':.2,'*eye-corner2-up':.5,'eyebrows-angle-down':.5},rim=(1,.22,.08),rim2=(.35,.5,1),stance=dict(yaw=-.28,headyaw=.14,tilt=.05,nod=.08)),
 koa=dict(sex='male',eth={'asian':.5,'african':.25,'caucasian':.25},skin='#8f5b3e',lip='#7a443a',eyes=('#4a2e1a','#24140a'),old=.2,muscle=.7,weight=.35,face={'chin-width-incr':.5,'nose-scale-horiz-incr':.4,'*eye-height2-decr':.2},rim=(.08,.85,.7),rim2=(1,.5,.15),stance=dict(yaw=-.3,headyaw=.2,tilt=.04,nod=.03)),
 dazzle=dict(sex='female',eth={'african':1},skin='#6b412c',lip='#7c2438',eyes=('#3a2414','#1a0e08'),old=.16,muscle=.2,weight=-.1,face={'*cheek-bones-incr':.6,'chin-triangle':.2,'*eye-height2-decr':.35},rim=(1,.62,.12),rim2=(1,.15,.5),stance=dict(yaw=-.36,headyaw=.25,tilt=.08,nod=.0)),
 scratch=dict(sex='male',eth={'african':.45,'caucasian':.55},skin='#a3704e',lip='#84503f',eyes=('#4a3018','#2a180c'),old=.14,muscle=.15,weight=.05,face={'chin-width-incr':.2,'*eye-height2-decr':.25,'*cheek-bones-incr':.3},rim=(1,.75,.12),rim2=(.3,.4,1),stance=dict(yaw=-.32,headyaw=.18,tilt=.06,nod=.06)))
def arms(s,B,k):
    if ATT:
        B.limb('upperarm01.R','lowerarm01.R','wrist.R',np.array([-.56,-.24,1.62])*k,(-1,.2,-1));B.limb('upperarm01.L','lowerarm01.L','wrist.L',np.array([.56,-.24,1.62])*k,(1,.2,-1));cl=[[((0,1,0),.2)]*3]+[[.35,.75,.5]]*4
        B.hand('.R',(-.12,-.45,.9),(.25,-.9,-.35),cl);B.hand('.L',(.12,-.45,.9),(-.25,-.9,-.35),cl)
    else:
        B.limb('upperarm01.R','lowerarm01.R','wrist.R',np.array([-.40,-.20,1.03])*k,(-1,.5,-.2));B.limb('upperarm01.L','lowerarm01.L','wrist.L',np.array([.40,-.20,1.03])*k,(1,.5,-.2));cl=[[((0,0,1),.0),((0,1,0),.0),((0,1,0),.0)]]+[[1.25,1.45,.9]]*4
        B.hand('.R',(.25,-.35,-.9),(.9,.1,.2),cl);B.hand('.L',(-.25,-.35,-.9),(-.9,.1,.2),cl)
def solo_arm(s,B,k):                                       # face-off attack: picking hand thrown high, the other stays on the neck
    B.limb('upperarm01.R','lowerarm01.R','wrist.R',np.array([-.50,-.16,1.93])*k,(-1,.1,-.6));B.hand('.R',(-.15,-.1,1),(.35,-.9,.1),[[((0,1,0),.2)]*3,[.15,.2,.1],[1.2,1.4,.9],[1.2,1.4,.9],[.2,.25,.1]])
ST=dict(yaw=0,headyaw=0,tilt=0,nod=.10 if not ATT else -.02,lean=0,hip=0,arms=arms)
CAST=dict(
 woof=dict(sex='male',eth={'caucasian':1},skin='#8c6a58',lip='#6a4038',eyes=('#a01010','#400404'),old=.3,muscle=1.,weight=.55,face={},rim=(1,.08,.03),rim2=(1,.35,.1),stance=ST),
 kraken=dict(sex='male',eth={'caucasian':1},skin='#7a7a72',lip='#5a4a48',eyes=('#203a3a','#0a1a1a'),old=.2,muscle=.5,weight=.1,face={},rim=(.05,.9,.7),rim2=(.1,.4,1),stance=ST),
 tick=dict(sex='male',eth={'caucasian':1},skin='#c2a494',lip='#8a6058',eyes=('#8a6a20','#3a2404'),old=.72,muscle=-.2,weight=-.45,face={'*cheek-bones-incr':.9,'chin-triangle':.4,'nose-hump-incr':.7,'eyebrows-angle-down':.9,'*eye-height2-decr':.3},rim=(1,.55,.12),rim2=(.35,.45,.8),stance=ST),
 disco=dict(sex='male',eth={'african':.5,'caucasian':.5},skin='#5a4038',lip='#402820',eyes=('#202020','#000000'),old=.1,muscle=.5,weight=0,face={},rim=(.75,.1,1),rim2=(.1,.5,1),stance=ST),
 static=dict(sex='male',eth={'caucasian':1},skin='#9a8a80',lip='#6a5048',eyes=('#202020','#000000'),old=.2,muscle=.15,weight=0,face={},rim=(.15,1,.35),rim2=(.2,.5,1),stance=ST),
 calavera=dict(sex='male',eth={'caucasian':.6,'african':.4},skin='#b98e72',lip='#5a3a34',eyes=('#ff9a2a','#7a2a04'),old=.35,muscle=.1,weight=-.3,face={'*cheek-bones-incr':1.,'chin-triangle':.3},rim=(1,.42,.05),rim2=(1,.08,.55),stance=ST),
 midnight=dict(sex='female',eth={'african':.6,'caucasian':.4},skin='#7a4e3a',lip='#8a0a2a',eyes=('#b89aff','#3a1a7a'),old=.2,muscle=.1,weight=-.1,face={'*cheek-bones-incr':.7,'chin-triangle':.3,'*eye-corner2-up':.5,'*eye-height2-decr':.3},rim=(.5,.18,1),rim2=(1,.62,.16),stance=ST),
 dusty=dict(sex='male',eth={'caucasian':1},skin='#8f9a92',lip='#5a605c',eyes=('#c8f4ff','#4a8a9a'),old=.7,muscle=.1,weight=-.4,face={'*cheek-bones-incr':1.,'nose-hump-incr':.6,'eyebrows-angle-down':.8},rim=(.35,.85,1),rim2=(1,.45,.12),stance=ST),
 ronin=dict(sex='male',eth={'asian':1},skin='#b08a6c',lip='#7a5044',eyes=('#202020','#000000'),old=.2,muscle=.6,weight=.1,face={},rim=(1,.06,.45),rim2=(.05,.75,1),stance=ST),
 maestro=dict(sex='male',eth={'caucasian':1},skin='#a47a68',lip='#7a4a44',eyes=('#d03020','#4a0804'),old=.5,muscle=0,weight=-.35,face={'*cheek-bones-incr':.8,'chin-prominent-incr':.4,'nose-hump-incr':.5,'eyebrows-angle-down':1.,'*eye-height2-decr':.2},rim=(.75,.85,1),rim2=(1,.10,.12),stance=ST),
 crew1=dict(sex='male',eth={'caucasian':1},skin='#808080',lip='#606060',eyes=('#202020','#000000'),old=.2,muscle=.4,weight=.1,face={},rim=(1,1,1),rim2=(.9,.9,.9),stance=ST),
 crew2=dict(sex='female',eth={'caucasian':1},skin='#808080',lip='#606060',eyes=('#202020','#000000'),old=.2,muscle=.1,weight=-.1,face={},rim=(1,1,1),rim2=(.9,.9,.9),stance=ST))
if STAGE:
    for c_ in CAST.values():c_['stance']=dict(yaw=-.3,headyaw=.12,tilt=.05,nod=.05 if not ATT else -.10,**(dict(arms=solo_arm) if ATT else {}))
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
sideburn=lambda h:abs(h[0])<.14 and not(abs(h[0])>.052 and h[1]<-.05 and h[2]<.085)
hairline=lambda h,z=.098:h[2]>z-max(0,h[1]+.045)*1.35 and h[2]>-.03 and sideburn(h)
F0=dict(old=0)
GEAR=open(HERE+'cast.py').read().split('# ---------- gear\n',1)[1].split('# ---------- render plan',1)[0]

def under(m,hi):                                            # dress the skin itself wherever cloth sits close to it
    P.body.data.materials.append(m);v=P.B.v;f=[1 if (c:=v[[i for i,_ in q]].mean(0))[2]>Wz-.3 and c[2]<hi and abs(c[0])<.20 else 0 for q in ALLB];P.body.data.polygons.foreach_set('material_index',f);P.body.data.update()
OVER=[];HAIR=None;ARMS_={'.L':[],'.R':[]}
def suit(col,shirt,tie,rough=.6):
    pants(fabric(col,rough));t_=top('shirt',fabric(shirt,.7,fold=.2),.93,Wz-.05,crew(-.02),off=.009,sim=0,loose=.004);m=fabric(col,rough,sc=1500,fold=.35)
    j=top('coat',m,.93,Wz-.16*k,crew(-.012),off=.017,sim=0,loose=.006,open_=lambda x:(abs(x[0])-.30*(x[2]-1.13*k)) if x[1]<-.01 and x[2]>1.13*k else 1,coll=(t_,),solid=.005)
    P.garment('collar',lambda c:c[2]>nk-.05 and c[2]<nk+.09 and abs(c[0])<.13,.032,m,sim=0,sub=2,solid=.006,cut=lambda x:min(x[2]-(nk-.03),nk+.030+(.04 if K=='tick' else 0)-x[2],(abs(x[0])-.055) if x[1]<-.01 else 1))
    if tie:
        q=[near((0,-.3,z),.016) for z in np.linspace(nk-.035,1.10*k,12)]
        for w,a,b in((.030,0,12),):
            c=bpy.data.curves.new('tie','CURVE');c.dimensions='3D';c.extrude=1;c.bevel_depth=.0;s_=c.splines.new('POLY');s_.points.add(11)
        kill_=[];v=[];f=[]
        for i,p in enumerate(q):w=.018+.020*i/11 if i else .024;v+=[(p[0]-w,p[1],p[2]),(p[0],p[1]-.006,p[2]),(p[0]+w,p[1],p[2])]
        for i in range(11):f+=[(i*3,i*3+1,i*3+4,i*3+3),(i*3+1,i*3+2,i*3+5,i*3+4)]
        me=bpy.data.meshes.new('t');me.from_pydata([tuple(map(float,x)) for x in v],[],f);o=bpy.data.objects.new('t',me);S.collection.objects.link(o);me.materials.append(pm('silk',tie,.35,Sheen_Weight=.5));OBJ.append(o);o.modifiers.new('s','SOLIDIFY').thickness=.004;me.polygons.foreach_set('use_smooth',[True]*len(f))
    for z in(1.115*k,1.02*k):o=near((0,-.3,z),.030);cyl(tuple(o),tuple(o+np.array([0,-.004,0])),.009,.008,blk,24)
    return j
exec(GEAR)
def cone(p,R,d=(0,-1,0),glow=None):
    n0=len(OBJ);cyl((0,0,0),(0,-.018,0),R,R*.98,dsteel,72);cyl((0,-.018,0),(0,.006,0),R*.88,R*.30,matte,72);ellip((0,-.010,0),(R*.30,R*.22,R*.30),glow or blk);tor((0,-.017,0),R*.78,R*.05,blk,(math.pi/2,0,0))
    for i in range(8):a=i*math.pi/4+.39;cyl((math.cos(a)*R*.93,-.018,math.sin(a)*R*.93),(math.cos(a)*R*.93,-.023,math.sin(a)*R*.93),R*.035,R*.03,steel,12)
    grp(n0,Matrix.Translation(Vector(tuple(map(float,p))))@Vector(d).to_track_quat('-Y','Z').to_matrix().to_4x4())
B_=P.B
if K=='woof':
    lm=leather('#121012',.4);pants(lm,off=.012,grow=.04,stiff=20);t_=top('under',lm,.62,Wz-.05,crew(-.01),off=.012,sim=0,loose=.01);sh=pm('iron','#33343a',.45,1);n=N(sh);a=n.noise(30,6,.7);n.bump(a.outputs[0],.5,.003);q=n.ramp(a.outputs[0],[(.35,(.012,.011,.012)),(.65,lin('#50525a'))]);n.l(q.outputs[0],n.p.inputs['Base Color'])
    c=near((0,-.4,nk-.21*k),0);cy=c[1]-.045;box((c[0],cy+.02,c[2]-.02),(.43,.085,.30),sh,bev=.018)
    for sg in(-1,1):cone((c[0]+sg*.105,cy-.024,c[2]-.02),.092,glow=glowm('#ff1c08',1.6))
    for i in range(5):box((c[0]+(i-2)*.05,cy-.028,c[2]+.105),(.030,.01,.012),steel,bev=.003)
    for sg,n_ in((1,'.L'),(-1,'.R')):
        s_=B_.P['upperarm01'+n_];cone((s_[0]+sg*.050,s_[1]-.055,s_[2]+.045),.098,(sg*.75,-.75,.45))
        for i in range(3):a=.35+i*.5;p=Vector((s_[0]+sg*(.02+.09*math.cos(a)),s_[1]+.03,s_[2]+.075+.05*math.sin(a)));cyl(p,p+Vector((sg*math.cos(a)*.11,.0,math.sin(a)*.12)),.017,.001,steel,20)
        w=B_.P['wrist'+n_];e=B_.P['lowerarm01'+n_];g0=len(OBJ);cyl(e+(w-e)*.42,e+(w-e)*.92,.066,.052,sh,32);[cyl(e+(w-e)*q,e+(w-e)*(q+.03),.070,.070,dsteel,32) for q in(.45,.66,.86)];ARMS_[n_]+=OBJ[g0:]
    n0=len(OBJ);dome((.112,.128,.118),(0,-.012,.050),-.082,sh);grid(lambda u,v:(lambda a:(math.sin(a)*.117,-.012-math.cos(a)*.133,.052+.022*v))(u*2*math.pi),90,4,dsteel,.004)
    for i in range(9):
        a=(i-4)*.17;tube([(math.sin(a)*.118,-.012-math.cos(a)*.136,z) for z in(-.070,-.045,-.012)],.0042,steel)
    for sg in(-1,1):
        o=box((sg*.043,-.133,.036),(.052,.012,.015),glowm('#ff1a06',5),bev=.003);o.rotation_euler=(0,sg*.32,sg*.36)
        tube([(sg*.095,-.01,.11),(sg*.19,-.015,.125),(sg*.255,-.03,.20),(sg*.25,-.055,.31),(sg*.20,-.08,.385)],.036,bone,taper=lambda t:max(.03,1-t**1.3));cyl((sg*.088,-.01,.105),(sg*.125,-.011,.114),.043,.038,dsteel)
    for i in range(24):a=i*2*math.pi/24;ellip((math.sin(a)*.1215,-.012-math.cos(a)*.1375,.063),.0045,steel,12)
    grp(n0,HM);chain(steel,.05,.0035,.02,.045)
if K=='kraken':
    lm=leather('#0d1a1c',.22);pants(lm);t_=top('coat',lm,.93,Wz-.2*k,crew(-.012),off=.020,sim=0,loose=.014);br=pm('brass','#8a6a34',.3,1);n=N(br);a=n.noise(26,6,.7);q=n.ramp(a.outputs[0],[(.3,lin('#23443c')),(.5,lin('#6a4d22')),(.75,lin('#b88f4a'))]);n.l(q.outputs[0],n.p.inputs['Base Color']);n.bump(a.outputs[0],.35,.003)
    n0=len(OBJ);c=(0,-.008,.045);ellip(c,(.155,.160,.165),br,64);tor((0,0,-.095),.150,.022,br);tor((0,0,-.130),.175,.018,br)
    for i in range(10):a=i*2*math.pi/10;cyl((math.cos(a)*.175,math.sin(a)*.175,-.115),(math.cos(a)*.175,math.sin(a)*.175,-.092),.011,.011,dsteel,6)
    gl=glowm('#04b89a',1.5 if not ATT else 3.2)
    for d,R in(((0,-1,.04),.088),((.93,-.36,.05),.055),((-.93,-.36,.05),.055),((0,-.55,.86),.045)):
        d=Vector(d).normalized();m0=len(OBJ);tor((0,0,0),R,R*.16,br,(math.pi/2,0,0));cyl((0,.004,0),(0,-.002,0),R*.97,R*.97,pm('glass','#021613',.35,Specular_IOR_Level=.15),64)
        if R>.08:
            for sg in(-1,1):o=ellip((sg*.034,-.006,.006),(.021,.004,.0105 if not ATT else .014),gl,24);o.rotation_euler=(0,sg*.45,0)
        for i in range(3):cyl((-R,-.016,(i-1)*R*.52),(R,-.016,(i-1)*R*.52),R*.05,R*.05,br,12) if R<.08 else None
        for i in range(8):a=i*math.pi/4;ellip((math.cos(a)*R,-R*.15,math.sin(a)*R),R*.085,dsteel,10)
        grp(m0,Matrix.Translation(Vector(c)+Vector((d.x*.152,d.y*.158,d.z*.162)))@d.to_track_quat('-Y','Z').to_matrix().to_4x4())
    grid(lambda u,v:(lambda a:(math.cos(a)*.182,.01+(v-.5)*.035,.045+math.sin(a)*.190))(math.pi*u),60,5,matte,.010)
    for sg in(-1,1):cyl((sg*.150,.01,.03),(sg*.192,.01,.03),.070,.074,matte,64);cyl((sg*.192,.01,.03),(sg*.212,.01,.03),.066,.050,dsteel,64);tor((sg*.210,.01,.03),.040,.003,gl,(0,math.pi/2,0))
    grp(n0,HM);back('b_kraken')
if K=='tick':
    j=suit('#14110f','#d8d0c0','#5a0f18',.55);P.brows('#8a8378',1.3);OVER=[j];P.hair(lambda h:hairline(h,.112),14000,lambda h:.13,lambda h:np.array([np.sign(h[0])*.25,.95,.05]),'#a39c90',grav=.28,wave=.001,freq=1,clump=.5,over=(),lift=.05,near=.003,rough=.3);P.beard('#8f887c',.028,2600,low=.0) if 0 else None
    vb=pm('br','#a37c34',.26,1);n0=len(OBJ);tor((.0305,-.118,.039),.0245,.0045,vb,(math.pi/2,0,0));cyl((.0305,-.112,.039),(.0305,-.117,.039),.024,.024,glowm('#ff9a1c',.9),48);tor((.0305,-.120,.039),.013,.0016,dsteel,(math.pi/2,0,0))
    for i in range(12):a=i*math.pi/6;box((.0305+math.sin(a)*.019,-.1185,.039+math.cos(a)*.019),(.0016,.002,.005),blk,bev=.0002).rotation_euler=(0,a,0)
    tube([(.0305,-.121,.039),(.0305,-.121,.056)],.0011,blk);tube([(.0305,-.121,.039),(.042,-.121,.034)],.0013,blk)
    for x,z,R in((.066,.062,.017),(.074,.030,.013),(.058,.088,.012)):
        y=-.118+ (x-.03)*1.05;m0=len(OBJ)
        plate([(R*q*math.cos(2*math.pi*(i+d)/12),R*q*math.sin(2*math.pi*(i+d)/12)) for i in range(12) for d,q in((-.3,.85),(-.17,1.08),(.17,1.08),(.3,.85))],.0018,vb,.0005,smooth_=False);ellip((0,-.003,0),(R*.3,.002,R*.3),dsteel,12);grp(m0,Matrix.Translation((x,y,z))@Matrix.Rotation(.75,4,'Z'))
    tube([(.054,-.112,.045),(.082,-.05,.052),(.089,-.0,.05),(.082,.05,.06)],.0032,vb);grp(n0,HM)
    if not STAGE:m0=len(OBJ);w=Vector(B_.P['wrist.R'].tolist());h_=w+Vector((.02,-.075,.03) if ATT else (.045,-.05,-.07));an=(.45 if ATT else -.16);d=Vector((math.sin(an),0,math.cos(an)));cyl(h_-d*(.55 if ATT else .5),h_+d*(.42 if ATT else .62),.009,.007,vb,24);p=h_+d*(.30 if ATT else .46);ellip(tuple(p),(.052,.026,.052),vb,40);tor(tuple(p),.050,.006,dsteel,(math.pi/2,0,0));ellip(tuple(h_+d*(.44 if ATT else .64)),.013,vb,20)
    z0=C['stance']['yaw'];n1=len(OBJ);back('b_gears')
if K=='disco':
    mt=pm('mir','#aab0c4',.06,1);n=N(mt);n.p.inputs['Roughness'].default_value=.14
    vo=n.a('TexVoronoi');vo.inputs['Scale'].default_value=95;vo.inputs['Randomness'].default_value=.1;c=n.a('TexCoord');n.l(c.outputs['Object'],vo.inputs['Vector']);ge=n.a('NewGeometry');sb=n.a('VectorMath',operation='SUBTRACT');sb.inputs[1].default_value=(.5,.5,.5);n.l(vo.outputs['Color'],sb.inputs[0]);sc=n.a('VectorMath',operation='SCALE');sc.inputs['Scale'].default_value=.8;n.l(sb.outputs[0],sc.inputs[0]);ad=n.a('VectorMath',operation='ADD');n.l(ge.outputs['Normal'],ad.inputs[0]);n.l(sc.outputs[0],ad.inputs[1]);nm=n.a('VectorMath',operation='NORMALIZE');n.l(ad.outputs[0],nm.inputs[0]);n.l(nm.outputs[0],n.p.inputs['Normal'])
    pants(mt,off=.008,grow=.03);bl=top('shirt',fabric('#08060c',.4),.3,Wz-.05,crew(-.03),off=.008,sim=0,loose=.003);j=top('coat',mt,.94,Wz-.16*k,crew(-.012),off=.017,sim=0,loose=.006,open_=lambda x:(abs(x[0])-.26*(x[2]-1.10*k)) if x[1]<-.01 and x[2]>1.10*k else 1,coll=(bl,),solid=.005);P.garment('collar',lambda c:c[2]>nk-.05 and c[2]<nk+.11 and abs(c[0])<.13,.036,mt,sim=0,sub=2,solid=.006,cut=lambda x:min(x[2]-(nk-.03),nk+.075-x[2],(abs(x[0])-.05) if x[1]<-.01 else 1))
    n0=len(OBJ);T=[pm('t',x,.04,1) for x in('#f0f2fa','#b4bdd8','#c89ad8','#8a9ccc')];random.seed(4);R=(.118,.136,.142);c=(0,-.012,.035);ellip(c,(R[0]-.002,R[1]-.002,R[2]-.002),blk,64);nn=25
    for i in range(1,nn):
        th=math.pi*i/nn;m_=max(5,int(2*math.pi*math.sin(th)*.128/.0165))
        for q in range(m_):
            ph=2*math.pi*(q+.5*(i%2))/m_;d=Vector((math.sin(th)*math.cos(ph),math.sin(th)*math.sin(ph),math.cos(th)));p=Vector((d.x*R[0]+c[0],d.y*R[1]+c[1],d.z*R[2]+c[2]))
            if p.y<-.08 and abs(abs(p.x)-.040)<.026 and abs(p.z-.046-abs(p.x)*.25+.01)<.012:continue
            bpy.ops.mesh.primitive_cube_add(size=1,location=p);o=bpy.context.object;o.scale=(.0152,.0152,.003);o.rotation_mode='QUATERNION';o.rotation_quaternion=(Vector((d.x/R[0],d.y/R[1],d.z/R[2])).normalized()+Vector((random.gauss(0,.05),random.gauss(0,.05),random.gauss(0,.05)))).to_track_quat('Z','Y');o.data.materials.append(random.choice(T));OBJ.append(o)
    ge_=glowm('#d020ff',4 if not ATT else 9)
    for sg in(-1,1):o=ellip((sg*.041,-.135,.046),(.024,.010,.0075 if not ATT else .010),ge_,24);o.rotation_euler=(0,-sg*.30,sg*.30)
    grid(lambda u,v:(lambda a:(math.sin(a)*(.098+.012*v),-.010-math.cos(a)*(.112+.012*v),.120+(.022+.085*abs(math.cos(a*3.5))**2.2)*v))(u*2*math.pi),211,10,gold,.004);tube([(math.sin(a)*.100,-.010-math.cos(a)*.114,.122) for a in np.linspace(0,2*math.pi,60)],.0055,gold)
    for i in range(7):a=i*2*math.pi/7;ellip((math.sin(a)*.112,-.010-math.cos(a)*.126,.232),.0085,pm('am','#5a0a9a',.04,Coat_Weight=1.),20);ellip((math.sin(a+.45)*.103,-.010-math.cos(a+.45)*.117,.138),(.008,.008,.011),pm('am','#0a2a9a' if i%2 else '#8a0a4a',.04,Coat_Weight=1.),20)
    grp(n0,HM);back('b_cape')
if K=='static':
    suit('#1b1e22','#cfd6d2','#0c5a2a',.6);n0=len(OBJ);cs=pm('tv','#2a2521',.42);n=N(cs);w=n.a('TexWave');w.inputs['Scale'].default_value=10;w.inputs['Distortion'].default_value=9;w.inputs['Detail'].default_value=4;q=n.ramp(w.outputs[0],[(.2,lin('#1d120b')),(.8,lin('#4a2d19'))]);n.l(q.outputs[0],n.p.inputs['Base Color']);c=(0,-.005,.075)
    box(c,(.42,.30,.32),cs,bev=.022);box((c[0],-.158,c[2]),(.395,.02,.295),pm('bez','#141416',.35),bev=.012)
    W_,H_=560,440;im=Image.new('RGB',(W_,H_),(2,14,8));dr=ImageDraw.Draw(im);r0=np.random.default_rng(3+ATT);col=(60,255,120) if not ATT else (255,60,40)
    for sg in(-1,1):
        x=W_/2+sg*118;y=165;dr.polygon([(x-sg*78,y-(6 if not ATT else -14)),(x+sg*80,y-62 if not ATT else y-78),(x+sg*70,y+26),(x-sg*50,y+36)],fill=col)
    if ATT:
        pt=[(90+i*32,300+(34 if i%2 else -34)) for i in range(13)];dr.line(pt,fill=col,width=20,joint='curve');dr.line([(x,y+70) for x,y in pt],fill=col,width=12)
    else:dr.line([(150+i*22,322+(9 if i%2 else -9)) for i in range(13)],fill=col,width=11)
    A=np.asarray(im.filter(ImageFilter.GaussianBlur(2))).astype(float);gl_=np.asarray(im.filter(ImageFilter.GaussianBlur(22))).astype(float);A=A+gl_*.7
    for y in range(0,H_,5):A[y:y+2]*=.30
    for _ in range(9 if ATT else 5):y=r0.integers(10,H_-40);hh=r0.integers(6,26);A[y:y+hh]=np.roll(A[y:y+hh],r0.integers(-46,46),axis=1)
    A+=(r0.random((H_,W_,1))**3)*np.array([60,95,72])*(1.2 if ATT else .8);yy,xx=np.mgrid[0:H_,0:W_];A*=(1-.55*(((xx/W_-.5)*2)**4+((yy/H_-.5)*2)**4)/1.6)[...,None];fn=HERE+f'build/scr_{ATT}.png';Image.fromarray(np.clip(A,0,255).astype(np.uint8)).save(fn)
    m=pm('scr','#020403',.45,Specular_IOR_Level=.1);n=N(m);t_=n.a('TexImage');t_.image=bpy.data.images.load(fn);t_.extension='EXTEND';uv=n.a('UVMap');n.l(uv.outputs[0],t_.inputs[0]);n.l(t_.outputs[0],n.p.inputs['Emission Color']);n.p.inputs['Emission Strength'].default_value=2.2
    nu,nv=30,24;sx,sz_=.150,.118;vv=[];uvs=[];ox=-.030
    for jj in range(nv):
        for ii in range(nu):u,v=ii/(nu-1)*2-1,jj/(nv-1)*2-1;e=(abs(u)**6+abs(v)**6)**(1/6);s1=1 if e<=1 else 1/e;vv.append((ox+u*s1*sx,-.170-.020*(1-u*u*.6)*(1-v*v*.6)+.008,c[2]+v*s1*sz_));uvs.append(((u+1)/2,(v+1)/2))
    fc=[(j*nu+i,j*nu+i+1,(j+1)*nu+i+1,(j+1)*nu+i) for j in range(nv-1) for i in range(nu-1)];me=bpy.data.meshes.new('s');me.from_pydata([tuple(map(float,x)) for x in vv],[],fc);ul=me.uv_layers.new(name='UVMap');ul.data.foreach_set('uv',[z for f in fc for i in f for z in uvs[i]]);me.polygons.foreach_set('use_smooth',[True]*len(fc));o=bpy.data.objects.new('s',me);S.collection.objects.link(o);me.materials.append(m);OBJ.append(o)
    for i in range(2):cyl((.158,-.165,.155-i*.062),(.158,-.186,.155-i*.062),.021,.018,dsteel,32);box((.158,-.188,.155-i*.062),(.004,.006,.030),steel,bev=.001)
    for i in range(7):box((.158,-.169,.030-i*.012),(.042,.004,.0045),blk,bev=.001)
    for sg in(-1,1):e=(sg*(.23 if not ATT else .30),.02,.47 if not ATT else .43);cyl((sg*.03,.02,.235),e,.0045,.0022,steel,16);ellip(e,.010,steel,20)
    cyl((-.06,.02,.232),(.06,.02,.232),.030,.030,matte,40)
    for i in range(7):a=-2.6+i*.35;tube([(math.cos(a)*.05,.05,-.08),(math.cos(a)*.09,.03,-.14),(math.cos(a)*.10,-.02+.05*math.sin(a),-.20),(math.cos(a)*.15,.0,-.27)],.006,matte)
    grp(n0,HM)
# ---------- the five World Tour bosses, and the hooded crew who play behind every boss
h0=r.h['head']                                              # rest-space head joint: x-h0 is head space
def skinlayer(name,cond,off,m,sub=2,solid=.003,sm=2):       # a shell lifted off the face or neck itself, so masks fit exactly
    return P.garment(name,lambda c:c[2]>h0[2]-.16 and cond(c-h0)>-.02,off,m,src=ALLB,sim=0,sub=sub,sm=sm,solid=solid,cut=lambda x:cond(x-h0))
eyehole=lambda h,a=.021,b=.0125:((abs(h[0])-.0325)/a)**2+((h[2]-.0385)/b)**2-1
def eyeglow(col,e,s_=1):
    g_=glowm(col,e)
    for sg in(-1,1):ellip(HX((sg*.0325,-.1015,.0385)),(.0085*s_,.006,.0065*s_),g_,16)
def lathe(prof,m,folds=0,amp=0,front=0,c=None,th=.004,nu=160,nv=26):
    """Skirts and coat tails: prof(v)->(rx,ry,z), front = half-angle left open at the front."""
    c=c if c is not None else P.B.P['spine05'];y=C['stance']['yaw']*.8
    def f(u,v):
        a=front+u*(2*math.pi-2*front);rx,ry,z=prof(v);w=1+amp*v*math.sin(a*folds)+amp*.5*v*math.sin(a*folds*1.7+1);x_,y_=math.sin(a)*rx*w,-math.cos(a)*ry*w
        return(c[0]+x_*math.cos(y)-y_*math.sin(y),c[1]+x_*math.sin(y)+y_*math.cos(y),z)
    return grid(f,nu,nv,m,th)
def hat(m,brim,curl,crown,band,z=.084,droop=0,dent=.024,top_=1.):
    n0=len(OBJ)
    def cr(u,v):
        a=u*2*math.pi;R=1.04-.20*v**1.5 if v<.82 else (1.04-.20*.82**1.5)*max(0,1-(v-.82)/.18)**.55;zz=z-.004+crown*min(1,v/.82)+.006*math.sin(max(0,(v-.82)/.18)*1.57);x,y=math.sin(a)*(hr[0]+.004)*R,hc[1]-math.cos(a)*(hr[1]+.003)*R
        zz-=dent*math.exp(-(x/.024)**2)*(v>.6)*min(1,(v-.6)/.25);return(x,y,zz)
    grid(cr,90,34,m);bf=lambda u,v:(lambda a:(math.sin(a)*(hr[0]+.005+brim*v),hc[1]-math.cos(a)*(hr[1]+.004+brim*v*top_),z-.004-droop*v*max(0,math.cos(a))+curl(a,v)))(u*2*math.pi);grid(bf,120,14,m,.005)
    grid(lambda u,v:(lambda a:(math.sin(a)*(hr[0]+.008)*(1.03-.02*v),hc[1]-math.cos(a)*(hr[1]+.007)*(1.03-.02*v),z-.001+.030*v))(u*2*math.pi),90,5,band,.002);return n0,bf
def feather(b,tip,m,bend=(0,0,0),w=.05,n=150):
    b,tip,bend=np.array(b,float),np.array(tip,float),np.array(bend,float);d=tip-b;A=[];pt=lambda t:b+d*t+bend*4*t*(1-t);sd=np.cross(d,[0,1,0]);sd/=np.linalg.norm(sd)
    for i in range(n):
        t=.10+.9*i/n;L=w*math.sin(math.pi*min(1,t*.85+.12))**.7;u=d/np.linalg.norm(d)
        for sg in(-1,1):
            p=pt(t);A.append([p+(sd*sg*L*q+u*L*.75*q**1.4+np.array([0,rng.normal()*.004,-.012*q*q])) for q in np.linspace(0,1,7)])
    strands(A,m,.0007,.0003);tube([pt(t) for t in np.linspace(0,1,14)],.0016,m,taper=lambda t:1-.8*t)
def flower(p,R,col):
    m=pm('mg',col,.6,Sheen_Weight=.4)
    for j,(rr,n,zz) in enumerate(((1,11,0),(.72,9,.25),(.42,6,.42),(.1,2,.5))):
        for i in range(n):a=2*math.pi*(i+j*.5)/n;ellip((p[0]+math.cos(a)*R*rr*.62,p[1]-R*zz,p[2]+math.sin(a)*R*rr*.62),(R*.34,R*.28,R*.34),m,10)
if K=='calavera':
    j=suit('#120e14','#efe8dc','#b0122a',.5);im=Image.new('RGBA',(1024,1024),(0,0,0,0));dr=ImageDraw.Draw(im);X=lambda x:512+x/.11*512;Zp=lambda z:512-(z-.01)/.13*512;wh=(236,228,212,255);bk=(12,8,10,255)
    dr.rectangle([0,0,1024,1024],fill=wh)
    for sg in(-1,1):
        ex,ez=X(sg*.0325),Zp(.036)
        for i in range(12):a=i*math.pi/6;q=(ex+math.cos(a)*124,ez+math.sin(a)*98);dr.ellipse([q[0]-30,q[1]-26,q[0]+30,q[1]+26],fill=(214,60,30,255) if i%2 else (240,150,20,255))
        dr.ellipse([ex-122,ez-94,ex+122,ez+94],fill=bk);dr.polygon([(X(sg*.002),Zp(.016)),(X(sg*.013),Zp(-.010)),(X(sg*.003),Zp(-.004))],fill=bk)
        dr.polygon([(X(sg*.082),Zp(.004)),(X(sg*.045),Zp(-.020)),(X(sg*.060),Zp(-.050)),(X(sg*.085),Zp(-.030))],fill=(90,70,66,255))
        for t in range(5):dr.arc([X(sg*.020)-40-t*12,Zp(.095)-30-t*10,X(sg*.020)+40+t*12,Zp(.095)+30+t*10],180,360,fill=(20,110,120,255) if t%2 else (190,20,70,255),width=6)
    dr.line([(X(-.052),Zp(-.030)),(X(-.03),Zp(-.036)),(X(0),Zp(-.037)),(X(.03),Zp(-.036)),(X(.052),Zp(-.030))],fill=bk,width=11)
    for i in range(-5,6):dr.line([(X(i*.0088),Zp(-.021)),(X(i*.0084),Zp(-.053))],fill=bk,width=9)
    fn=HERE+f'build/skull.png';im.save(fn);me=P.body.data;h=P.hl(coords(P.body));ul=me.uv_layers.new(name='paint');vi=np.empty(len(me.loops),np.int32);me.loops.foreach_get('vertex_index',vi);uv=np.stack([h[:,0]/.22+.5,(h[:,2]-.01)/.26+.5],1)[vi];ul.data.foreach_set('uv',uv.astype(np.float32).reshape(-1))
    at_=me.attributes.new('face','FLOAT','POINT');at_.data.foreach_set('value',((h[:,1]<.03)&(h[:,2]>-.10)).astype(np.float32));m=me.materials[0];n=N(m);t_=n.a('TexImage');t_.image=bpy.data.images.load(fn);u_=n.a('UVMap');u_.uv_map='paint';n.l(u_.outputs[0],t_.inputs[0]);src=n.p.inputs['Base Color'].links[0].from_socket;mx=n.a('Mix',data_type='RGBA');fa=n.a('Attribute');fa.attribute_name='face';n.l(fa.outputs['Fac'],mx.inputs[0]);n.l(src,mx.inputs[6]);n.l(t_.outputs[0],mx.inputs[7]);n.l(mx.outputs[2],n.p.inputs['Base Color']);n.p.inputs['Subsurface Weight'].default_value=.04
    eyeglow('#ff8a1a',5);P.hair(lambda h:hairline(h,.10) and h[1]>-.02,9000,lambda h:.16,lambda h:np.array([np.sign(h[0])*.2,.9,-.2]),'#0d0a0a',grav=.6,wave=.002,clump=.5,near=.003)
    bl=fabric('#17101a',.6,fold=.1,sheen=.6);gt=pm('gt','#d9a441',.28,1);n0,bf=hat(bl,.185,lambda a,v:.070*v**2.6+.012*v*abs(math.sin(a)),.150,fabric('#8a0f22',.6,fold=.1),dent=0)
    for v,rr in((.99,.0046),(.86,.0022),(.55,.0018)):tube([bf(i/90,v) for i in range(91)],rr,gt)
    for i in range(20):p=bf(i/20,.71);tor((p[0],p[1],p[2]+.003),.011,.0018,gt)
    for i in range(7):a=(i-3)*.34;flower((math.sin(a)*(hr[0]+.022),hc[1]-math.cos(a)*(hr[1]+.020),.100),.021,('#ff8a0a','#ffb21a','#f0560a')[i%3])
    grp(n0,HM)
    for sg in(-1,1):
        for i in range(6):o=near((sg*(.055+.012*i),-.3,1.40*k-.058*i*k),.030);cyl(tuple(o),tuple(o+np.array([0,-.005,0])),.0085,.006,steel,16)
        s_=P.B.P['upperarm01'+('.L' if sg>0 else '.R')]
        for i in range(5):a=.2+i*.55;flower((s_[0]+sg*.02+math.cos(a)*.055*sg,s_[1]-.055,s_[2]+.030+math.sin(a)*.030),.030,('#ff8a0a','#ffb21a','#f0560a')[i%3])
        for i in range(9):o=near((sg*.19,-.02,Wz-.08-i*.075*k),.024);o[1]-=.02;cyl(tuple(o),tuple(o+np.array([0,-.004,0])),.010,.007,steel,16)
if K=='midnight':
    vl=fabric('#24093f',.5,fold=.25,sheen=.9,wear='#3a1066');gd=pm('gd','#d9a441',.22,1);t_=top('bodice',vl,.06,Wz-.06,vee(.075),off=.026,sim=0,loose=.002);pants(vl,off=.010,grow=.02);OVER=[t_];under(vl,nk-.07)
    P.garment('gloves',lambda c:at(c)>.36 and abs(c[0])>.25,.004,fabric('#0c0612',.35,fold=.15,sheen=.7),src=ALLB,sim=0,sub=1,solid=.0015,cut=lambda x:at(x)-.42)
    lathe(lambda v:(.158*k+.02*v+.24*v**1.7,.125*k+.02*v+.23*v**1.7,(Wz+.03)*(1-v)+.02*v),vl,13,.075);lathe(lambda v:(.160*k+.004,.127*k+.004,Wz+.045-.035*v),gd,nv=4)
    P.brows('#120a0c',.8,1);P.hair(lambda h:hairline(h,.094),16000,lambda h:.20,lambda h:np.array([math.tanh((h[0]-.024+rng.normal()*.003)/.006)*.9,.25,.02]),'#150b12',grav=.85,wave=.008,freq=2.6,clump=.75,over=(t_,),rough=.24,jit=.05)
    skinlayer('mask',lambda h:min(eyehole(h),(.071+.012*min(1,abs(h[0])/.05)-h[2])*30,(h[2]-.012+.012*math.exp(-(h[0]/.012)**2)*-1+.012*min(1,abs(h[0])/.05))*30,(-.018-h[1])*30),.0055,gd,sub=2)
    n0=len(OBJ);ft=[hairmat('#5a18b0',.35,'#c89aff'),hairmat('#14101c',.35,'#5a3a8a'),hairmat('#c08a20',.35,'#ffe0a0')]
    for i in range(9):a=(i-4)*.235;b=(math.sin(a)*.062,-.112+.10*abs(a)**1.6*.35,.074);feather(b,(b[0]*1.2+math.sin(a)*.17,-.05,.085+math.cos(a)*(.25 if i%2==0 else .19)),ft[i%3 if i!=4 else 0],(0,-.03,.02),.040)
    ellip((0,-.121,.076),(.010,.006,.013),pm('am','#5a0a9a',.04,Coat_Weight=1.),24);tor((0,-.120,.076),.0125,.002,gd,(math.pi/2,0,0));[tube([(sg*.086,-.004,-.03),(sg*.088,-.006,-.062)],.0014,gd) for sg in(-1,1)];[ellip((sg*.088,-.006,-.072),(.006,.006,.011),pm('am','#5a0a9a',.04,Coat_Weight=1.),20) for sg in(-1,1)];grp(n0,HM)
    chain(gd,.05,.0024,.012,.006);chain(gd,.10,.0018,.011,.006)
if K=='dusty':
    ck=leather('#3a2a1e',.55);pants(fabric('#23211f',.9,wear='#35302a',fold=.8));t_=top('shirt',fabric('#6a6258',.9,fold=.5),.93,Wz-.05,crew(-.01),off=.009,sim=0,loose=.004);v_=top('vest',leather('#17130f',.45),.06,Wz-.06,vee(.20),off=.027,sim=0,loose=.004,coll=(t_,));under(fabric('#6a6258',.9),nk-.05)
    j=top('coat',ck,.93,Wz-.02,crew(-.012),off=.038,sim=0,loose=.008,open_=lambda x:(abs(x[0])-.085-.04*max(0,1.2*k-x[2])) if x[1]<-.01 else 1,coll=(t_,),solid=.006);OVER=[j]
    lathe(lambda v:(.185*k+.10*v,.150*k+.12*v,(Wz+.01)*(1-v)+.24*v),ck,7,.045,front=.62,th=.006);P.garment('collar',lambda c:c[2]>nk-.05 and c[2]<nk+.09 and abs(c[0])<.13,.040,ck,sim=0,sub=2,solid=.006,cut=lambda x:min(x[2]-(nk-.03),nk+.055-x[2],(abs(x[0])-.055) if x[1]<-.01 else 1))
    belt(leather('#1a120d'),gold,.026);P.brows('#b8bcb4',1.4);P.hair(lambda h:hairline(h,.10),13000,lambda h:.26,lambda h:np.array([np.sign(h[0])*.5,.6,0]),'#b9beb8',grav=.95,wave=.006,freq=2,clump=.7,over=(j,),flat=lambda h:h[...,2]*0+.075,rough=.4);eyeglow('#8aeaff',7,1.1)
    bd=fabric('#5a1210',.85,fold=.6,wear='#74201a');n0=len(OBJ);grid(lambda u,v:(lambda a:(math.sin(a)*(.078+.006*math.sin(a*9)*v)*(1-.25*v*abs(math.cos(a))),-.012-math.cos(a)*(.127+.006*v-.03*v*v)*(1+.02*math.sin(a*11)),.010-(.090+.075*max(0,math.cos(a))**3)*v))((u-.5)*3.6),110,24,bd,.002);grp(n0,HM)
    n0,_=hat(leather('#1b1410',.5),.088,lambda a,v:.060*v**2*abs(math.sin(a))**2.2-.012*v*max(0,math.cos(a)),.105,leather('#4a3018',.5));o=ellip((0,hc[1]-hr[1]-.012,.100),(.014,.005,.011),steel,24);grp(n0,HM)
    if not STAGE:pass
if K=='ronin':
    lq=pm('lq','#14080c',.16,Coat_Weight=1.);rd=pm('rd','#7a0616',.2,Coat_Weight=1.);pk=glowm('#ff1a6a',5);cy=glowm('#12c8ff',5);pants(fabric('#101018',.85,fold=.9),off=.03,flare=.10,grow=.05,low=.12);t_=top('under',fabric('#15151f',.8),.93,Wz-.05,crew(-.012),off=.012,sim=0,loose=.01)
    P.garment('cuirass',lambda c:c[2]>Wz-.04 and c[2]<nk+.01 and abs(c[0])<.22 and at(c)<.2,.034,lq,sim=0,sub=2,sm=8,solid=.008,cut=lambda x:min(x[2]-Wz,nk-.075-x[2]+.5*max(0,abs(x[0])-.07),.165-abs(x[0])))
    for i in range(6):
        z=Wz+.035+i*.055*k;q=[near((x,-.3,z),.049) for x in np.linspace(-.125,.125,9)];tube(q,.0042,rd if i%2 else gold)
    c_=near((0,-.3,1.22*k),.052);tor(tuple(c_),.040,.0045,pk,(math.pi/2,0,C['stance']['yaw']*.8));[tube([tuple(c_+np.array([math.cos(a)*.034,-.003,math.sin(a)*.034])),tuple(c_+np.array([-math.cos(a+.7)*.012,-.003,-math.sin(a+.7)*.012]))],.003,pk) for a in(.5,2.6,4.7)]
    for sg,n_ in((1,'.L'),(-1,'.R')):
        s_=P.B.P['upperarm01'+n_];e_=P.B.P['lowerarm01'+n_];d_=e_-s_;d_/=np.linalg.norm(d_);out_=np.array([sg*.85,-.5,.15]);out_-=d_*(out_@d_);out_/=np.linalg.norm(out_);sd_=np.cross(d_,out_)
        for i in range(5):
            b=s_+d_*(-.035+i*.044)+out_*(.066+.007*i);M_=Matrix((Vector(sd_),Vector(-out_),Vector(-d_))).transposed().to_4x4();M_.translation=Vector(b);n0=len(OBJ);box((0,0,0),(.155+.008*i,.012,.046),lq if i%2==0 else rd,bev=.004);tube([(-.076-.004*i,-.007,-.022),(.076+.004*i,-.007,-.022)],.0022,pk if i in(1,3) else gold);grp(n0,M_)
        w=P.B.P['wrist'+n_];n0=len(OBJ);cyl(e_+(w-e_)*.45,e_+(w-e_)*.93,.056,.046,lq,32);[cyl(e_+(w-e_)*q,e_+(w-e_)*(q+.02),.058-.010*q,.058-.010*q,gold,32) for q in(.50,.72)];cyl(e_+(w-e_)*.62,e_+(w-e_)*.64,.054,.054,cy,32);ARMS_[n_]+=OBJ[n0:]
    for i in range(7):
        a=(i-3)*.42;b=P.B.P['spine05'];x_,y_=math.sin(a)*.185*k,-math.cos(a)*.155*k-.02;n0=len(OBJ)
        for q in range(4):box((0,0,-q*.052),(.082,.012,.050),lq if q%2 else rd,bev=.004);tube([(-.038,-.008,-q*.052-.020),(.038,-.008,-q*.052-.020)],.0018,gold)
        grp(n0,Matrix.Translation((b[0]+x_,b[1]+y_,Wz-.005))@Matrix.Rotation(a+C['stance']['yaw']*.8,4,'Z')@Matrix.Rotation(-.16,4,'X'))
    n0=len(OBJ);dome((hr[0]+.016,hr[1]+.016,hr[2]+.020),hc,.066,lq)
    for i in range(18):a=i*2*math.pi/18;tube([(math.sin(a)*(hr[0]+.018)*math.cos(t),hc[1]-math.cos(a)*(hr[1]+.018)*math.cos(t),hc[2]+(hr[2]+.021)*math.sin(t)) for t in np.linspace(-.1,1.45,12)],.0014,gold)
    for i in range(4):grid(lambda u,v:(lambda a:(math.sin(a)*(hr[0]+.020+.020*i+.022*v),hc[1]-math.cos(a)*(hr[1]+.014+.014*i+.018*v),.068-.028*i-.030*v))(.95+u*(2*math.pi-1.9)),70,4,lq if i%2==0 else rd,.005)
    grid(lambda u,v:(lambda a:(math.sin(a)*(hr[0]+.018+.004*v),hc[1]-math.cos(a)*(hr[1]+.018+.046*v),.086-.014*v))((u-.5)*2.0),40,8,lq,.004)
    for sg in(-1,1):plate([(sg*x,z) for x,z in((.006,.0),(.030,.030),(.075,.075),(.098,.150),(.092,.205),(.080,.150),(.055,.095),(.020,.060),(.0,.045))],.003,gold,.0015).location=(0,-.150,.105)
    ellip((0,-.158,.118),(.020,.008,.020),pk,32)
    grid(lambda u,v:(lambda a:(math.sin(a)*(.086-.012*v),-.006-math.cos(a)*(.122+.008*math.sin(v*3)),.068-.150*v))((u-.5)*2.7),60,20,pm('vis','#040408',.08,Coat_Weight=1.),.003)
    for sg in(-1,1):tube([(sg*.014,-.1330,.030),(sg*.036,-.1265,.040),(sg*.062,-.106,.054)],.0052 if not ATT else .0075,cy if not ATT else pk)
    for i in range(9):x_=(i-4)*.0115;h_=.006+.014*abs(math.sin(i*1.9+ATT))+.006*ATT;tube([(x_,-.1335+abs(x_)*.28,-.040-h_/2),(x_,-.1335+abs(x_)*.28,-.040+h_/2)],.0032,pk)
    grp(n0,HM);b=P.B.P['spine01']
    for sg in(-1,1):
        x_=b[0]+sg*.20;y_=b[1]+.20;top_z=2.28*k if STAGE else 2.10*k;cyl((x_+sg*.02,y_,.95),(x_+sg*.10,y_,top_z),.009,.008,lq,16);cyl((x_+sg*.10,y_,top_z-.02),(x_+sg*.40,y_,top_z-.02),.006,.005,lq,12);fl=fabric('#8a0420',.7,fold=.1);grid(lambda u,v:(x_+sg*(.105-.05*v+.27*u),y_+.018*math.sin(v*7+u*2),top_z-.04-.80*v),14,30,fl,.002)
        cx_,cz_=x_+sg*.215,top_z-.30;ellip((cx_-.030,y_-.030,cz_-.06),(.036,.004,.027),pk,24);ellip((cx_+.055,y_-.030,cz_-.04),(.036,.004,.027),pk,24);tube([(cx_+.002,y_-.030,cz_-.05),(cx_+.002,y_-.030,cz_+.10)],.006,pk);tube([(cx_+.087,y_-.030,cz_-.03),(cx_+.087,y_-.030,cz_+.12)],.006,pk);tube([(cx_+.002,y_-.030,cz_+.095),(cx_+.087,y_-.030,cz_+.115)],.011,pk)
if K=='maestro':
    j=suit('#0b0b0f','#f1eee8',None,.4);lp=pm('satin','#1a1a22',.25,Coat_Weight=.5);wh=pm('wh','#efece4',.5)
    lathe(lambda v:(.175*k+.02*v,.145*k+.07*v,(Wz-.02)*(1-v)+.40*v),fabric('#0b0b0f',.4,fold=.1),3,.03,front=1.75,th=.005)
    p_=near((0,-.3,nk-.030),.030);[ellip(tuple(p_+np.array([sg*.024,-.004,0])),(.024,.009,.014),wh,24) for sg in(-1,1)];ellip(tuple(p_+np.array([0,-.010,0])),(.008,.008,.009),wh,16);p_=near((.075,-.3,1.25*k),.034);flower(tuple(p_),.022,'#a00a18')
    P.brows('#d9d6d0',1.4);OVER=[j];P.hair(lambda h:hairline(h,.104),18000,lambda h:.24+.04*(h[1]>0),lambda h:np.array([np.sign(h[0])*.35,.9,.35]),'#d8d6d2',grav=.62,wave=.006,freq=1.6,clump=.6,over=(j,),lift=.35,near=.004,rough=.3)
    skinlayer('halfmask',lambda h:min(((h[0]-.0325)/.020)**2+((h[2]-.0385)/.0115)**2-1,(h[0]-.004+.10*max(0,.03-h[2])*0)*30,(.100-h[2])*30,(h[2]+.018-.25*max(0,h[0]-.03))*30,(-.022-h[1])*30),.006,pm('porc','#f4f1ea',.12,Coat_Weight=1.));eyeglow('#ff2a1a',4,.8);back('b_cape')
    if not STAGE:
        w=P.B.P['wrist.R'];h_=Vector(w.tolist())+(Vector((.02,-.075,.05)) if ATT else Vector((.045,-.05,-.07)));d=Vector((-.35,-.1,.9)) if ATT else Vector((-.45,-.15,-.8));cyl(h_-d*.05,h_+d*.42,.0045,.0016,wh,16);ellip(tuple(h_-d*.06),(.012,.012,.018),pm('cork','#6a4426',.5),20)
if K in('crew1','crew2'):
    rb=fabric('#2a2a2e',.8,fold=.8,wear='#3a3a40');pants(rb,off=.02);t_=top('robe',rb,.93,Wz-.05,crew(-.012),off=.028,sim=0,loose=.02);lathe(lambda v:(.19*k+.05*v,.16*k+.06*v,(Wz+.02)*(1-v)+.30*v),rb,9,.05,front=.35,th=.005);belt(leather('#1a1a1c'),steel,.034)
    def hood(u,v):
        q=min(1,v/.5);w=max(0,(v-.5)/.5);op=.95*min(1,v/.30)**.5;a=op+u*(2*math.pi-2*op);R_=.132*math.sin(q*math.pi/2)**.8+.050*w**2;return(math.sin(a)*R_*(1+.03*math.sin(a*6)*w),.014-math.cos(a)*R_*1.12+.05*(1-q),.045+.145*math.cos(q*math.pi/2)-.19*w)
    n0=len(OBJ);grid(hood,110,44,rb,.008)
    ellip((0,-.030,.020),(.083,.098,.120),pm('mir','#d8d8e0',.08,1),64);grp(n0,HM)
def axe(kind):
    """Boss instruments, built in the same frame as the heroes' so the hands land on the strings."""
    n0=len(OBJ);rose=pm('ro','#1c0f0a',.45);lac=lambda c,r_=.3:pm('lac',c,r_,Coat_Weight=.6,Coat_Roughness=.1);ph=lambda x,z:cyl((x,-.026,z),(x,-.040,z),.0095,.0085,blk,24)
    def std(body,nw,hd,pick=(.045,-.055),br=-.11,pu=dsteel):
        neck(.085,.545,.044,nw,rose,21,hd)
        for x in pick:box((x,-.029,0),(.030,.012,.074),pu,bev=.004)
        box((br,-.030,0),(.020,.012,.070),steel,bev=.003);strings(6,br,.545,.052,.036)
    pt=lambda out,m,s_=False:lambda x:(plate(out,.006,m,.002,smooth_=s_).__setattr__('location',(x,-.004,0)),tuners(x+.040,3,.036,.032,steel,True))
    spade=[(0,.024),(.05,.046),(.15,.040),(.17,0),(.15,-.040),(.05,-.046),(0,-.024)]
    if kind=='woof':                                        # double-bladed iron axe
        ir=pm('irn','#6a6c74',.3,1);O=[(.10,.045),(.05,.07),(.03,.19),(-.02,.25),(-.13,.27),(-.24,.21),(-.17,.12),(-.16,.0),(-.17,-.12),(-.24,-.21),(-.13,-.27),(-.02,-.25),(.03,-.19),(.05,-.07),(.10,-.045)];plate(O,.012,ir,.010,smooth_=False);o=plate([(x*.62-.03,z*.55) for x,z in O],.001,lac('#1a0605'),.0006,smooth_=False);o.location=(0,-.024,0);std(None,ir,pt([(0,.024),(.04,.075),(.10,.05),(.18,.085),(.16,0),(.18,-.085),(.10,-.05),(.04,-.075),(0,-.024)],ir));[ellip((x,-.024,z),.008,glowm('#ff2008',6),12) for x,z in((-.14,.15),(-.14,-.15),(-.03,.17),(-.03,-.17))]
    if kind=='kraken':                                      # ship's anchor
        br_=pm('brs','#8a6a34',.3,1);A=[(math.cos(a)*.24-.03,math.sin(a)*.24) for a in np.linspace(1.75,2*math.pi-1.75,22)];B_i=[(math.cos(a)*.155-.03,math.sin(a)*.165) for a in np.linspace(2*math.pi-1.95,1.95,18)];plate([(.10,.05),(.0,.05),(-.02,.05)]+[(-.10,.055)]+[(-.18,.07)]+B_i[::-1][:0]+[(-.17,.12),(-.09,.165),(-.03,.17),(.03,.245),(-.09,.255),(-.19,.20),(-.25,.10),(-.27,0),(-.25,-.10),(-.19,-.20),(-.09,-.255),(.03,-.245),(-.03,-.17),(-.09,-.165),(-.17,-.12),(-.18,-.07),(-.10,-.055),(0,-.05),(.10,-.05)],.013,br_,.007,smooth_=False);std(None,br_,pt(spade,br_,True));tor((.755,-.004,0),.040,.009,br_,(math.pi/2,0,0));[ellip((-.215,-.026,z),.009,glowm('#10d8b0',5),12) for z in(-.09,0,.09)]
    if kind=='tick':                                        # a clock face with strings
        br_=pm('brs','#a37c34',.26,1);cyl((-.09,.022,0),(-.09,-.020,0),.200,.200,pm('wal','#3a1e10',.25,Coat_Weight=.7),72);tor((-.09,-.020,0),.196,.010,br_,(math.pi/2,0,0));cyl((-.09,-.020,0),(-.09,-.0225,0),.186,.186,pm('ivory','#d8ceb4',.4),72);cyl((-.09,-.0225,0),(-.09,-.0230,0),.105,.105,pm('dk','#2a1c10',.5),64)
        for i in range(12):a=i*math.pi/6;o=box((-.09+math.cos(a)*.155,-.025,math.sin(a)*.155),(.038,.003,.009 if i%3 else .016),blk,bev=.001);o.rotation_euler=(0,-a,0)
        tube([(-.09,-.030,0),(-.19,-.030,.125)],.0035,blk);tube([(-.09,-.030,0),(-.02,-.030,.075)],.005,blk);std(None,pm('wal2','#3a1e10',.25,Coat_Weight=.7),pt(spade,br_,True),pick=(.04,));
    if kind=='disco':                                       # mirrored star
        O=[(-.05+(.27 if i%2==0 else .115)*math.cos(i*math.pi/5+math.pi),(.27 if i%2==0 else .115)*math.sin(i*math.pi/5+math.pi)) for i in range(10)];plate(O,.016,mt,.007,smooth_=False);tube([(x,-.022,z) for x,z in O]+[(O[0][0],-.022,O[0][1])],.006,gold);std(None,gold,pt([(0,.024)]+[(.09+(.085 if i%2==0 else .036)*math.cos(i*math.pi/5+.0),(.085 if i%2==0 else .036)*math.sin(i*math.pi/5)) for i in range(-4,5)]+[(0,-.024)],gold))
    if kind=='static':                                      # portable television
        w_=pm('wv','#4a2d19',.4);box((-.07,0,0),(.36,.045,.29),w_,bev=.020);box((-.10,-.024,.0),(.255,.006,.235),pm('bz','#101012',.4),bev=.004);box((-.10,-.028,0),(.225,.004,.205),pm('sc','#02140a',.3,Emission_Color=(*lin('#0c8a3a'),1),Emission_Strength=.8),bev=.012);[tube([(-.205+i*.016,-.0315,.055*math.sin(i*.9)*(1 if ATT else .55)) if q==0 else (-.205+(i+1)*.016,-.0315,.055*math.sin((i+1)*.9)*(1 if ATT else .55)) for q in(0,1)],.0035,glowm('#40ff80',6)) for i in range(13)];std(None,w_,pt(spade,w_,True),pick=(),br=-.18);[ph(.075,z) for z in(.10,.06,-.10)]
    if kind=='calavera':                                    # guitarron with painted flowers
        wd=pm('wd','#b06a2a',.22,Coat_Weight=.8);O=[(-.25,0),(-.235,.10),(-.16,.165),(-.06,.140),(.0,.105),(.06,.120),(.11,.085),(.125,0),(.11,-.085),(.06,-.120),(.0,-.105),(-.06,-.140),(-.16,-.165),(-.235,-.10)];plate(O,.034,wd,.004);tube([(x,-.037,z) for x,z in O],.004,bone,True);cyl((-.005,-.0375,0),(-.005,-.0382,0),.046,.046,pm('ho','#040202',.9),48);tor((-.005,-.038,0),.050,.0045,pm('tl','#0a7a80',.3),(math.pi/2,0,0));neck(.10,.545,.046,wd,rose,16,pt(spade,wd,True));box((-.15,-.043,0),(.020,.010,.095),rose,bev=.003);strings(6,-.15,.545,.056,.036,-.046);[flower((x,-.040,z),.020,c) for x,z,c in((-.19,.075,'#ff8a0a'),(-.155,.115,'#d01050'),(-.19,-.075,'#ffb21a'),(-.155,-.115,'#ff8a0a'))]
    if kind=='dusty':                                       # coffin box
        wd=pm('cof','#5a4630',.6);n=N(wd);w=n.a('TexWave');w.inputs['Scale'].default_value=22;w.inputs['Distortion'].default_value=6;c=n.a('TexCoord');n.l(c.outputs['Object'],w.inputs['Vector']);q=n.ramp(w.outputs[0],[(.2,lin('#2e2217')),(.8,lin('#6e573c'))]);n.l(q.outputs[0],n.p.inputs['Base Color']);O=[(.115,.075),(-.02,.140),(-.29,.085),(-.29,-.085),(-.02,-.140),(.115,-.075)];plate(O,.026,wd,.004,smooth_=False);tube([(x*.94-.005,-.031,z*.90) for x,z in O+O[:1]],.0028,steel);[cyl((x*.97,-.029,z*.95),(x*.97,-.034,z*.95),.006,.005,steel,12) for x,z in O];box((-.20,-.031,0),(.075,.003,.013),steel,bev=.001);box((-.185,-.031,0),(.013,.003,.052),steel,bev=.001);std(None,wd,pt(spade,wd),pick=(.04,-.03),br=-.10)
    if kind=='ronin':                                       # long blade body, neon edge
        lq=pm('lq','#0a0a12',.12,Coat_Weight=1.);O=[(.10,.040),(.02,.085),(-.10,.075),(-.36,.150),(-.20,.0),(-.10,-.060),(.03,-.135),(.06,-.06),(.10,-.040)];plate(O,.014,lq,.006,smooth_=False);tube([(x,-.021,z) for x,z in O[:5]],.0042,glowm('#ff1a6a',7));tube([(x,-.021,z) for x,z in O[4:]],.0042,glowm('#12c8ff',7));std(None,lq,pt([(0,.024),(.06,.030),(.25,.075),(.13,-.020),(0,-.024)],lq),pick=(.045,-.02),br=-.07)
    if kind=='maestro':                                     # a violin grown to guitar size
        wd=pm('vio','#4a1206',.38,Coat_Weight=.25);O=[(-.25,0),(-.245,.09),(-.19,.145),(-.11,.135),(-.085,.100),(-.055,.078),(-.015,.085),(.005,.115),(.045,.120),(.10,.090),(.125,0),(.10,-.090),(.045,-.120),(.005,-.115),(-.015,-.085),(-.055,-.078),(-.085,-.100),(-.11,-.135),(-.19,-.145),(-.245,-.09)];plate(O,.026,wd,.006);tube([(x*.95-.004,-.0325,z*.93) for x,z in O],.0016,blk,True)
        for sg in(-1,1):tube([(-.020,-.033,sg*.040),(-.030,-.033,sg*.050),(-.055,-.033,sg*.046),(-.085,-.033,sg*.060),(-.098,-.033,sg*.052)],.0045,blk)
        eb=pm('eb','#0c0808',.25);neck(.10,.545,.040,wd,eb,0,lambda x:(tuners(x+.02,3,.030,.028,gold,True),tube([(x,-.004,0),(x+.07,-.004,0),(x+.13,.0,.012),(x+.16,-.004,.040),(x+.135,-.008,.055),(x+.115,-.008,.040)],.019,wd,taper=lambda t:1-.45*t)));box((-.060,-.046,0),(.008,.022,.070),bone,bev=.002);box((-.19,-.036,0),(.11,.010,.040),eb,bev=.004);strings(6,-.14,.545,.048,.030,-.044)
    grp(n0,IM);strap(leather('#120d0b'));return OBJ[n0:]
if STAGE:
    P.shoes(leather('#0f0d0e'),pm('sole','#0a0a0a',.6))
    exec('class Mover'+open(HERE+'cast.py').read().split('class Mover',1)[1].split('def rects',1)[0]);BODYO=list(OBJ)
    {'midnight':lambda:inst('i_mic'),'crew1':lambda:inst('i_start'),'crew2':lambda:inst('i_keytar')}.get(K,lambda:axe(K))()
    light((-1.5,-2.8,2.5),115,1.1,(1,.94,.88),(0,0,1.25));light((1.7,1.3,2.1),330,.6,C['rim'],(0,0,1.25));light((-1.8,1.3,1.7),280,.6,C['rim2'],(0,0,1.15));light((.5,-3,.3),26,1.4,C['rim'],(0,0,.8))
    look((0,-6.4,1.28),(0,0,1.13),86);sz,sp=(500,10) if ARG else (900,28);nm=OUT+f'full_{K}_'
    if ATT:render(nm+'solo.png',sz,sz,sp)
    else:
        M_=Mover();P0,G0=P.B.P['lowerarm01.R'].copy(),[(o,o.matrix_world.copy()) for o in ARMS_['.R']]
        for i,t in enumerate([0] if ARG else RF):
            q=right('grip' if K=='midnight' else 'keys' if K=='crew2' else 'strum',t);sl,pr=LF[[1,0,2,3,1][i]];M_.pose(**q,slot=sl,press=pr)
            for o,m0 in G0:o.matrix_world=Matrix.Translation(P0)@Matrix(rot(np.array(GY),q.get('strum',0)).tolist()).to_4x4()@Matrix.Translation(-Vector(P0))@m0
            render(nm+f'{i}.png',sz,sz,sp)
    print(K,'full ok');sys.exit()
light((-1.5,-2.8,2.4),75,1.0,(1,.92,.86),(0,0,1.4));light((1.6,1.2,2.2),330,.6,C['rim'],(0,0,1.35));light((-1.8,1.2,1.8),270,.6,C['rim2'],(0,0,1.3));light((.6,-2.6,.5),45,1.0,C['rim'],(0,0,1.3))
T_=(1.40+(.07 if K in('static','disco','midnight','ronin','calavera','dusty') else 0))*k;look((0,-6.0,T_-.12),(0,0,T_+(.02 if K not in('woof','static','disco','calavera','dusty','ronin','midnight') else .06)),36/(2*(.80 if K!='static' else .84)*k/6.0))
render(OUT+f'boss_{K}_{"b" if ATT else "a"}.png',*( (480,360,14) if ARG else (800,600,40)));print(K,'ok')
