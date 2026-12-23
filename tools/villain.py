import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/';os.makedirs(HERE+'build',exist_ok=True)
import sys;K=sys.argv[1];ATT=sys.argv[2]=='b';ARG=sys.argv[3:];sys.argv=['x']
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
ST=dict(yaw=0,headyaw=0,tilt=0,nod=.10 if not ATT else -.02,lean=0,hip=0,arms=arms)
CAST=dict(
 woof=dict(sex='male',eth={'caucasian':1},skin='#8c6a58',lip='#6a4038',eyes=('#a01010','#400404'),old=.3,muscle=1.,weight=.55,face={},rim=(1,.08,.03),rim2=(1,.35,.1),stance=ST),
 kraken=dict(sex='male',eth={'caucasian':1},skin='#7a7a72',lip='#5a4a48',eyes=('#203a3a','#0a1a1a'),old=.2,muscle=.5,weight=.1,face={},rim=(.05,.9,.7),rim2=(.1,.4,1),stance=ST),
 tick=dict(sex='male',eth={'caucasian':1},skin='#c2a494',lip='#8a6058',eyes=('#8a6a20','#3a2404'),old=.72,muscle=-.2,weight=-.45,face={'*cheek-bones-incr':.9,'chin-triangle':.4,'nose-hump-incr':.7,'eyebrows-angle-down':.9,'*eye-height2-decr':.3},rim=(1,.55,.12),rim2=(.35,.45,.8),stance=ST),
 disco=dict(sex='male',eth={'african':.5,'caucasian':.5},skin='#5a4038',lip='#402820',eyes=('#202020','#000000'),old=.1,muscle=.5,weight=0,face={},rim=(.75,.1,1),rim2=(.1,.5,1),stance=ST),
 static=dict(sex='male',eth={'caucasian':1},skin='#9a8a80',lip='#6a5048',eyes=('#202020','#000000'),old=.2,muscle=.15,weight=0,face={},rim=(.15,1,.35),rim2=(.2,.5,1),stance=ST))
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
GEAR=open(HERE+'cast.py').read().split('# ---------- gear\n',1)[1].split('# ---------- render plan',1)[0]

OVER=[];HAIR=None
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
        w=B_.P['wrist'+n_];e=B_.P['lowerarm01'+n_];cyl(e+(w-e)*.42,e+(w-e)*.92,.066,.052,sh,32);[cyl(e+(w-e)*q,e+(w-e)*(q+.03),.070,.070,dsteel,32) for q in(.45,.66,.86)]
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
    m0=len(OBJ);w=Vector(B_.P['wrist.R'].tolist());h_=w+Vector((.02,-.075,.03) if ATT else (.045,-.05,-.07));an=(.45 if ATT else -.16);d=Vector((math.sin(an),0,math.cos(an)));cyl(h_-d*(.55 if ATT else .5),h_+d*(.42 if ATT else .62),.009,.007,vb,24);p=h_+d*(.30 if ATT else .46);ellip(tuple(p),(.052,.026,.052),vb,40);tor(tuple(p),.050,.006,dsteel,(math.pi/2,0,0));ellip(tuple(h_+d*(.44 if ATT else .64)),.013,vb,20)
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
light((-1.5,-2.8,2.4),75,1.0,(1,.92,.86),(0,0,1.4));light((1.6,1.2,2.2),330,.6,C['rim'],(0,0,1.35));light((-1.8,1.2,1.8),270,.6,C['rim2'],(0,0,1.3));light((.6,-2.6,.5),45,1.0,C['rim'],(0,0,1.3))
T_=(1.40+(.07 if K in('static','disco') else 0))*k;look((0,-6.0,T_-.12),(0,0,T_+(.02 if K not in('woof','static','disco') else .06)),36/(2*(.80 if K!='static' else .84)*k/6.0))
render(OUT+f'boss_{K}_{"b" if ATT else "a"}.png',*( (480,360,14) if ARG else (800,600,40)));print(K,'ok')
