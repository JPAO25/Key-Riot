import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/';os.makedirs(HERE+'build',exist_ok=True)
exec(open(HERE+'hero3d.py').read())
rng=np.random.default_rng(11)
ALLB=F['body'];TI=F['helper-tights']
def baked(o):                                # evaluated mesh as plain object
    dg=bpy.context.evaluated_depsgraph_get();e=o.evaluated_get(dg);me=bpy.data.meshes.new_from_object(e,depsgraph=dg);me.transform(o.matrix_world);n=bpy.data.objects.new(o.name+'_b',me);S.collection.objects.link(n);OBJ.append(n);kill(o);return n
def kill(o):
    if o in OBJ:OBJ.remove(o)
    bpy.data.objects.remove(o)
def coords(o):a=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('co',a);return a.reshape(-1,3)
def setco(o,c):o.data.vertices.foreach_set('co',np.asarray(c,np.float32).reshape(-1));o.data.update()
def normals(o):a=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('normal',a);return a.reshape(-1,3)
def smooth(o,k,f=.5):
    q=o.modifiers.new('sm','SMOOTH');q.factor=f;q.iterations=k
class Perf:
    def __init__(s,sex,eth,skin,lip,eyes,face={},old=.2,muscle=.2,weight=0,stance=None,rough=.42):
        s.sex=sex;s.B=Body(shape(sex,eth,old,muscle,weight,face));B=s.B;s.H=B.v[:13380,2].max();s.k=s.H/1.74;k=s.k
        st=dict(yaw=-.3,lean=.03,headyaw=.18,tilt=.06,nod=.02,hip=.02);st.update(stance or {})
        B.local('root',(0,0,1),st['yaw']);B.over['rootpos']=np.array([st['hip'],0,-.012])
        B.local('spine03',(0,1,0),st['lean']);B.local('spine01',(0,0,1),-st['yaw']*.35);B.local('neck01',(0,0,1),st['headyaw']*.4);B.local('head',(0,0,1),st['headyaw']*.6);B.local('head',(0,1,0),st['tilt']);B.local('head',(1,0,0),st['nod'])
        s.gc=np.array([-.03,-.235,1.02])*[k,1,k];ax=np.array([.93,-.03,.37]);s.gx=ax/np.linalg.norm(ax)      # instrument centre and neck direction
        rh=s.gc+s.gx*.02*k+np.array([0,-.075,.0]);lh=s.gc+s.gx*.50*k+np.array([0,-.035,-.05])
        B.limb('upperarm01.R','lowerarm01.R','wrist.R',rh+np.array([-.10,.03,.085]),(-1,.55,-.15));B.limb('upperarm01.L','lowerarm01.L','wrist.L',lh+np.array([.02,.03,-.06]),(.75,.1,-1))
        B.hand('.R',(.78,-.12,-.6),(.12,.95,-.1),[[((0,1,0),.0),((0,0,1),.12),((0,0,1),.12)],.32,.42,.5,.58]);B.hand('.L',(-.12,-.38,.9),(-.55,.8,.3),[[((0,0,1),.15),((0,0,1),.1),((0,0,1),.1)],[.75,.9,.5],[.8,.95,.55],[.85,1.0,.6],[.9,1.0,.6]])
        if st.get('arms'):st['arms'](s,B,k)
        c,s_=math.cos(st['yaw']),math.sin(st['yaw'])
        for sd,x,y,yaw in(('.L',.135,-.05,.35),('.R',-.15,.05,-.42)):
            a=B.h['foot'+sd];B.limb('upperleg01'+sd,'lowerleg01'+sd,'foot'+sd,(x*k+st['hip']*.5,a[1]+y,a[2]+.0),(x*.8,-1,0));B.over['foot'+sd]=(lambda q:lambda S,b,G:rot((0,0,1),q))(yaw+st['yaw']*.5)
        s.p=B.skin();s.fix();s.body=mesh('body',s.p,ALLB,skinmat(skin,lip,rough=rough),VT,2 if False else 1)
        for q in 'lr':
            e=s.p[sorted({i for f in F[f'helper-{q}-eye'] for i,_ in f})];c_=(e.min(0)+e.max(0))/2;r=(e.max(0)-e.min(0)).max()/2;o=ellip(c_,r*.985,eyemat(*eyes));gz=np.array([.0,-5,1.35])-c_;o.rotation_euler=Vector(gz).to_track_quat('-Y','Z').to_euler()
        s.hd=B.P['head'];s.Rh=B.G['head'];s.teethless=True
        s.lash()
        s.col=None
    def fix(s):pass
    def hl(s,q):return (np.asarray(q)-s.hd)@s.Rh          # world to head space (rest axes, origin at head joint)
    def hw(s,q):return np.asarray(q)@s.Rh.T+s.hd
    def lash(s):
        m=hairmat('#120d0a',.3);P=[]
        for q in 'lr':
            for n,up in((1,-1),(2,1)):
                ids=sorted({i for f in F[f'helper-{q}-eyelashes-{n}'] for i,_ in f});a=s.p[ids];c=a.mean(0)
                fs=F[f'helper-{q}-eyelashes-{n}'];pts,nr=surf(s.p,fs,90,rng);e=s.p[sorted({i for f in F[f'helper-{q}-eye'] for i,_ in f})].mean(0)
                for x in pts:
                    d=x-e;d/=np.linalg.norm(d);L=.004;P.append([x-d*.003+d*L*t+np.array([0,0,up*.0025*t*t]) for t in np.linspace(0,1,5)])
        strands(P,m,.00006,.00002)
    # ---------- hair
    def scalp(s,line,n,faces=ALLB):      # line(h)->bool in head space
        Q=(lambda c:np.array([1. if line(x) else 0. for x in s.hl(c)]));return surf(s.p,[f for f in faces if s.p[f[0][0],2]>s.hd[2]-.09],n,rng,Q)
    def brows(s,col,thick=1.,arch=0):
        m=hairmat(col,.3);ec=[s.hl(s.p[sorted({i for f in F[f'helper-{q}-eye'] for i,_ in f})].mean(0)) for q in 'lr'];z=ec[0][2];ex=abs(ec[0][0])
        def ok(h):
            x=abs(h[0]);t=(x-ex*.42)/(ex*1.28)
            if not 0<t<1 or h[1]>-.02:return False
            c=z+.0225-.003+arch*.004*math.sin(t*2.6)+.0075*t-.0085*t*t;return abs(h[2]-c)<.0045*thick*(1.1-.75*t)
        p,n=s.scalp(ok,int(950*thick));P=[]
        for a,b in zip(p,n):
            h=s.hl(a);sg=np.sign(h[0]);t=(abs(h[0])-ex*.42)/(ex*1.28);d=np.array([sg*(.55+t),-.0,.55-.75*t]);d=d@s.Rh.T;d-=b*(d@b);d/=np.linalg.norm(d);L=rng.uniform(.0045,.0075);P.append([a+d*L*u+b*(.0016*math.sin(u*2.4)) for u in np.linspace(0,1,6)])
        strands(P,m,.00008,.00002)
    def beard(s,col,length,n=9000,must=True,low=.0):
        m=hairmat(col,.35)
        lipz=-.034
        def ok(h):
            x,y,z=h;ax=abs(x)
            if y>.004 or z<-.078+low:return False
            if y>-.028:return ax>.05 and z<.02          # sideburn and jaw angle
            line=-.030+max(0,ax-.032)*.95                # cheek line rises toward the ear
            if ax<.029 and lipz-.0105<z<lipz+.0095:return False
            if ax<.012 and lipz-.0165<z<lipz-.008:return True
            mo=must and ax<.034 and lipz+.0095<=z<lipz+.020-ax*.14
            return mo or (z<line and (z<lipz-.0105 or ax>=.029))
        p,nr=s.scalp(ok,n);P=[]
        for a,b in zip(p,nr):
            h=s.hl(a);mo=h[2]>lipz+.003 and abs(h[0])<.034;d=np.array([np.sign(h[0])*(.9 if mo else .12),-.18,-1. if not mo else -.75])@s.Rh.T;L=length*rng.uniform(.6,1.1)*(.4 if mo and length>.02 else 1);j=rng.normal(size=3)*.12
            P.append([a+b*L*(.45*u if length<.02 else .5*math.sin(min(u*1.7,1.5))*.5)+(d+j)*L*(u**1.5)*.8 for u in np.linspace(0,1,8)])
        strands(P,m,.00007,.00003)
    # ---------- cloth
    def collider(s,o,t=.004):
        if o.modifiers.get('col') is None:
            q=o.modifiers.new('col','COLLISION');o.collision.thickness_outer=t;o.collision.cloth_friction=18
    def garment(s,name,keep,off,m,src=None,sub=1,sim=24,grow=.03,pin=None,stiff=12,solid=.0025,sm=3,mass=.25,cut=None,coll=()):
        src=src or TI;r=s.B.v;fs=[f for f in src if keep(r[[i for i,_ in f]].mean(0))]
        o=mesh(name,s.p,fs,m,VT);used=sorted({i for f in fs for i,_ in f});R=r[used]
        c=coords(o);nn=normals(o);w=np.array([off(x) if callable(off) else off for x in R])[:,None];setco(o,c+nn*w)
        if sm:smooth(o,sm)
        q=o.modifiers.new('sub','SUBSURF');q.levels=q.render_levels=sub;pinw=None
        if pin:
            g=o.vertex_groups.new(name='pin')
            for i,x in enumerate(R):
                v_=pin(x)
                if v_>0:g.add([i],v_,'REPLACE')
        at=o.data.attributes.new('rest','FLOAT_VECTOR','POINT');at.data.foreach_set('vector',R.astype(np.float32).reshape(-1))
        n=baked(o)
        if cut:n=s.trim(n,cut)
        if sim:
            [s.collider(x) for x in(s.body,*coll)];q=n.modifiers.new('cloth','CLOTH');a=q.settings;a.quality=6;a.mass=mass;a.tension_stiffness=a.compression_stiffness=stiff*1.5;a.shear_stiffness=stiff;a.bending_stiffness=stiff*.06;a.shrink_min=-grow;a.air_damping=2
            if pin:a.vertex_group_mass='pin';a.pin_stiffness=1
            q.collision_settings.distance_min=.004;q.collision_settings.use_self_collision=False;q.collision_settings.collision_quality=3;q.point_cache.frame_end=sim+2
            for f_ in range(1,sim+1):S.frame_set(f_)
            n=baked(n);S.frame_set(1)
        if solid:q=n.modifiers.new('s','SOLIDIFY');q.thickness=solid;q.offset=1;q.use_rim=True
        q=n.modifiers.new('sub','SUBSURF');q.levels=0;q.render_levels=1;n.data.polygons.foreach_set('use_smooth',[True]*len(n.data.polygons));return n
    def trim(s,o,cut):
        import bmesh
        a=np.empty(len(o.data.vertices)*3,np.float32);o.data.attributes['rest'].data.foreach_get('vector',a);a=a.reshape(-1,3);f=np.array([cut(x) for x in a]);b=bmesh.new();b.from_mesh(o.data);b.verts.ensure_lookup_table()
        for e in b.edges:
            i,j=e.verts[0].index,e.verts[1].index
            if (f[i]>0)!=(f[j]>0):
                p,q=(i,j) if f[i]>0 else (j,i);t=f[p]/(f[p]-f[q]);v=b.verts[q]
                if not v.tag:v.tag=True;v.co=b.verts[p].co.lerp(v.co,max(t,.05))
        dead=[g for g in b.faces if all(f[v.index]<=0 for v in g.verts)];bmesh.ops.delete(b,geom=dead,context='FACES');bmesh.ops.delete(b,geom=[v for v in b.verts if not v.link_faces],context='VERTS')
        for _ in range(8):
            q=[(v,[e.other_vert(v).co.copy() for e in v.link_edges if e.is_boundary]) for v in b.verts if v.is_boundary]
            for v,n_ in q:
                if len(n_)==2:v.co=v.co*.5+(n_[0]+n_[1])*.25
        b.to_mesh(o.data);b.free();return o
    # strand hair grown step by step: comb direction, gravity, waves, clumping, and pushed out of the body
    def hair(s,line,n,length,comb,col,tip=None,grav=.5,wave=0,freq=1.5,clump=.55,steps=18,r0=.00011,lift=.35,near=.004,over=(),flat=None,locks=260,rough=.42,jit=.12):
        from mathutils.bvhtree import BVHTree
        p,nr=s.scalp(line,n);dg=bpy.context.evaluated_depsgraph_get();T=[BVHTree.FromObject(o,dg) for o in(s.body,*over)];H0=s.hl(p);L=np.array([length(h) for h in H0])*rng.uniform(.82,1.08,n);C=np.array([comb(h) for h in H0])@s.Rh.T;C/=np.linalg.norm(C,axis=1,keepdims=True)
        d=C*(1-lift)+nr*lift+rng.normal(size=p.shape)*jit*.5;d/=np.linalg.norm(d,axis=1,keepdims=True);x=p-nr*.001;out=[x.copy()];g=np.array([0,0,-1.]);ph=rng.random(n)*.8
        for k in range(1,steps):
            u=k/steps;st=(L/(steps-1))[:,None];tg=C*(1-u)**2*(1.15-grav)+g*grav*(.35+.65*min(1,u*2.2));d=d*.58+tg*.42/(np.linalg.norm(tg,axis=1,keepdims=True)+1e-9);d/=np.linalg.norm(d,axis=1,keepdims=True);x=x+d*st
            for i in range(n):
                for t in T:
                    q,nn,_,dist=t.find_nearest(x[i],.06)
                    if q is None:continue
                    sg=(Vector(x[i])-q).dot(nn)
                    if sg<near:x[i]=np.array(q)+np.array(nn)*near;v=d[i]-np.array(nn)*min(0,d[i]@np.array(nn));d[i]=v/(np.linalg.norm(v)+1e-9)
            h=s.hl(x);m=(h[:,1]<-.05)&(h[:,2]<.082)&(np.abs(h[:,0])<.068)
            if m.any():h[m,0]=np.where(h[m,0]>=0,1,-1)*(.068+rng.random(m.sum())*.004);x=s.hw(h)
            out.append(x.copy())
        P=np.stack(out,1);U=np.linspace(0,1,steps)[None,:,None]
        if clump:
            from scipy.spatial import cKDTree
            gi=rng.choice(n,min(locks,n),replace=False);_,own=cKDTree(P[gi,0]).query(P[:,0]);G=P[gi][own];P=P+(G-P)*clump*U**1.1;ph=ph[gi][own]+rng.random(n)*.1
        if wave:
            sd=np.cross(C,nr);sd/=np.linalg.norm(sd,axis=1,keepdims=True)+1e-9;a=2*np.pi*(U[...,0]*freq*(L[:,None]/.25)+ph[:,None]);P=P+(sd[:,None]*np.sin(a)[...,None]+nr[:,None]*np.cos(a)[...,None]*.7)*wave*np.minimum(U*3,1)
        if flat:                         # keep everything under a hat close to the skull
            h=s.hl(P.reshape(-1,3));c=np.array([0,-.005,.085]);v=h-c;R=np.linalg.norm(v,axis=1);m=h[:,2]>flat(h);h[m]=c+v[m]*np.minimum(1,.108/R[m])[:,None];P=s.hw(h).reshape(P.shape)
        return strands(P,hairmat(col,rough,tip),r0,r0*.35)
    def shoes(s,m,sole,top=.10,puff=.011,heel=.018,sl=.012):
        r=s.B.v
        for sd,sg in(('L',1),('R',-1)):
            fs=[f for f in ALLB if (c:=r[[i for i,_ in f]].mean(0))[2]<top*s.k+.02 and c[0]*sg>0];o=mesh('shoe',s.p,fs,m)
            c=coords(o);setco(o,c+normals(o)*puff);q=o.modifiers.new('so','SOLIDIFY');q.thickness=.006;q=o.modifiers.new('r','REMESH');q.mode='VOXEL';q.voxel_size=.006;q=o.modifiers.new('sm','SMOOTH');q.factor=.5;q.iterations=14;o=baked(o);o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons))
            c=coords(o);z0=c[:,2].min();b=c[c[:,2]<z0+.035][:,:2];cen=b.mean(0)
            from scipy.spatial import ConvexHull
            hl=b[ConvexHull(b).vertices];
            P=[];n=len(hl)
            vs=[(*(cen+(p-cen)*1.03),z0+.016) for p in hl]+[(*(cen+(p-cen)*1.035),z0-sl) for p in hl];fc=[list(range(n))[::-1],list(range(n,2*n))]+[[i,(i+1)%n,n+(i+1)%n,n+i] for i in range(n)]
            me=bpy.data.meshes.new('sole');me.from_pydata([tuple(map(float,v)) for v in vs],[],fc);so=bpy.data.objects.new('sole',me);S.collection.objects.link(so);me.materials.append(sole);OBJ.append(so);q=so.modifiers.new('b','BEVEL');q.width=.004;q.segments=3
def leather(col,rough=.38):
    m=pm('lea',col,rough,Specular_IOR_Level=.6);n=N(m);a=n.noise(140,4,.6);v=n.a('TexVoronoi');v.inputs['Scale'].default_value=260;c=n.a('TexCoord');n.l(c.outputs['Object'],v.inputs['Vector']);w=n.noise(14,5,.6,.6);b=n.bump(v.outputs[0],.25,.0008);b=n.bump(w.outputs[0],.55,.006,b);r=n.a('MapRange');r.inputs[3].default_value=rough-.1;r.inputs[4].default_value=rough+.18;n.l(a.outputs[0],r.inputs[0]);n.l(r.outputs[0],n.p.inputs['Roughness']);return m
def fabric(col,rough=.85,sc=900,fold=.5,wear=None,sheen=.2):
    m=pm('fab',col,rough,Sheen_Weight=sheen,Specular_IOR_Level=.25);n=N(m);w=n.a('TexWave');w.inputs['Scale'].default_value=sc/3;c=n.a('TexCoord');n.l(c.outputs['Object'],w.inputs['Vector']);f=n.noise(11,5,.62,.9);b=n.bump(w.outputs[0],.1,.0004);n.bump(f.outputs[0],fold,.007,b)
    a=n.noise(6,5);r=n.ramp(a.outputs[0],[(.35,tuple(x*.7 for x in lin(col))),(.7,lin(wear or col))]);n.l(r.outputs[0],n.p.inputs['Base Color']);return m
