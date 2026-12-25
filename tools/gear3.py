# The Festival Tour rewards. cast.py runs this after gear2.py, with the same helpers and the same hero.
HATS3=['g_laurel','g_tophat','g_crystal'];FACE3=['f_goggles','f_oni'];INST3=['i_painted','i_clock','i_lava'];BACK3=['b_moon','b_vinyl']
HATS2+=HATS3;FACE2+=FACE3;INST2+=INST3;BACK2+=BACK3
_h2,_f2,_i2,_b2=head_gear,face_gear,inst,back
def flat_faces(o):o.data.polygons.foreach_set('use_smooth',[False]*len(o.data.polygons));return o
def leaf(b,d,n,L,w,m):
    """One curved leaf from b along d, its face turned to n."""
    b,d,n=(np.array(v,float) for v in(b,d,n));d/=np.linalg.norm(d);n-=d*(n@d);n/=np.linalg.norm(n);s_=np.cross(d,n)
    return grid(lambda u,v:tuple(b+d*L*v+s_*(u-.5)*w*math.sin(math.pi*min(1,v*.94+.04))**.8+n*(.16*w*abs(2*u-1)+.22*L*v*v)),9,14,m,.0016)
def star(p,R,m,rot_=0):
    o=plate([(R*(1 if j%2==0 else .42)*math.sin(j*math.pi/5+rot_),R*(1 if j%2==0 else .42)*math.cos(j*math.pi/5+rot_)) for j in range(10)],.004,m,.001,smooth_=False);o.location=p;return o
def head_gear(g):
    if g not in HATS3:return _h2(g)
    n0=len(OBJ)
    if g=='g_laurel':
        gm=pm('leaf','#e0ad4c',.24,1);R=(hr[0]+.006,hr[1]+.006);at_=lambda a,z:np.array([math.sin(a)*R[0],hc[1]-math.cos(a)*R[1],z]);zz=lambda a:.094+.020*math.cos(a)
        for sg in(-1,1):
            tube([tuple(at_(sg*a,zz(a))) for a in np.linspace(.16,math.pi,40)],.0022,gm)
            for i in range(17):
                a=math.pi-.10-i*.172;b=at_(sg*a,zz(a));t=at_(sg*(a-.1),zz(a-.1))-b;out_=np.array([math.sin(sg*a),-math.cos(a),0.])
                for up in(-1,1):leaf(b,t/np.linalg.norm(t)*1.+np.array([0,0,up*.62])+out_*.25,out_+np.array([0,0,.25*up]),.040,.0155,gm)
                if i%3==1:ellip(tuple(b+out_*.008+np.array([0,0,.006])),(.0046,)*3,pm('berry','#a01226',.12,Coat_Weight=1.),16)
    if g=='g_tophat':
        vl=fabric('#120f18',.55,fold=.05,sheen=.8);z=.084;H_=.165
        def crown(u,v):
            a=u*2*math.pi
            if v<.86:q=v/.86;R=1.045-.055*math.sin(math.pi*q)+.03*q;h_=H_*q
            else:q=(v-.86)/.14;R=1.075*(1-q);h_=H_+.004*math.sin(q*1.57)
            return(math.sin(a)*(hr[0]+.004)*R,hc[1]-math.cos(a)*(hr[1]+.003)*R,z-.004+h_)
        grid(crown,90,44,vl);bf=lambda u,v:(lambda a:(math.sin(a)*(hr[0]+.005+.052*v),hc[1]-math.cos(a)*(hr[1]+.004+.046*v),z-.004+.030*v**2.2*abs(math.sin(a))**1.5-.008*v*abs(math.cos(a))))(u*2*math.pi);grid(bf,120,14,vl,.005)
        tube([bf(i/90,1) for i in range(91)],.0034,pm('trim','#c08a2c',.25,1));grid(lambda u,v:(lambda a:(math.sin(a)*(hr[0]+.009)*(1.045-.035*v),hc[1]-math.cos(a)*(hr[1]+.008)*(1.045-.035*v),z+.001+.040*v))(u*2*math.pi),90,6,pm('satin','#8a0f24',.3,Sheen_Weight=.6),.002)
        feather((.075,-.085,z+.012),(.165,-.02,z+.225),hairmat('#a8341a',.35,'#ffc070'),(.02,0,.02),.034);feather((.082,-.075,z+.010),(.205,.0,z+.165),hairmat('#0a5a6a',.35,'#7affe8'),(.02,0,.02),.030)
        for p,c in(((.070,-.108,z+.020),'#c01030'),((.092,-.084,z+.024),'#e8b030')):flower(p,.019,c)
        for i in range(3):a=-.45+i*.24;o=star((math.sin(a)*(hr[0]+.013),hc[1]-math.cos(a)*(hr[1]+.014),z+.021),.010,gold)
    if g=='g_crystal':
        ic=pm('ice','#9fd8ff',.05,Transmission_Weight=.55,IOR=1.45,Coat_Weight=1.,Emission_Color=(*lin('#2a9dff'),1),Emission_Strength=.55);co=pm('core','#e8f8ff',.08,Coat_Weight=1.,Emission_Color=(*lin('#8adcff'),1),Emission_Strength=1.1);random.seed(8)
        grid(lambda u,v:(lambda a:(math.sin(a)*(hr[0]+.006+.004*v),hc[1]-math.cos(a)*(hr[1]+.006+.004*v),.090+.016*v))(u*2*math.pi),90,5,pm('sil','#d4dcea',.38,.8),.003)
        for i in range(22):
            a=(i-11)*2*math.pi/22;f=max(0,math.cos(a));L=(.050+.085*f**1.5)*(1 if i%2 else .62)*random.uniform(.9,1.1);b=np.array([math.sin(a)*(hr[0]+.009),hc[1]-math.cos(a)*(hr[1]+.009),.096]);d=np.array([math.sin(a)*.42,-math.cos(a)*.30,1.]);d/=np.linalg.norm(d);w=.0125 if i%2 else .0095;m=ic if i%3 else co
            flat_faces(cyl(b,b+d*L*.72,w*.72,w,m,6));flat_faces(cyl(b+d*L*.72,b+d*L,w,.0008,m,6))
    grp(n0,HM);return OBJ[n0:]
def face_gear(g):
    if g not in FACE3:return _f2(g)
    n0=len(OBJ);ey=.0388
    if g=='f_goggles':
        br_=pm('brs','#a8803a',.24,1);lz=pm('lens','#0a4a4a',.04,Coat_Weight=1.,Emission_Color=(*lin('#0ac0a0'),1),Emission_Strength=.35);lt=leather('#3a2012',.45)
        for sg in(-1,1):
            m0=len(OBJ);cyl((0,.018,0),(0,-.010,0),.0315,.0285,lt,48);cyl((0,-.008,0),(0,-.018,0),.0285,.0275,br_,48);tor((0,-.018,0),.0250,.0036,br_,(math.pi/2,0,0));ellip((0,-.0155,0),(.0235,.006,.0235),lz,40)
            for i in range(6):a=i*math.pi/3+.5;ellip((math.cos(a)*.0268,-.0205,math.sin(a)*.0268),.0021,dsteel,10)
            grp(m0,Matrix.Translation((sg*.0345,-.108,ey))@Matrix.Rotation(sg*.26,4,'Z'))
        tube([(-.010,-.124,ey+.004),(0,-.127,ey+.005),(.010,-.124,ey+.004)],.0040,br_)
        grid(lambda u,v:(lambda a:(math.sin(a)*(hr[0]-.006),hc[1]-math.cos(a)*(hr[1]-.001),ey-.010+.020*v))(.62+u*(2*math.pi-1.24)),80,4,lt,.003)
    if g=='f_oni':
        rd=pm('oni','#a30f16',.16,Coat_Weight=1.);gd=pm('gd','#d9a441',.2,1);top_=lambda x:.026-.020*min(1,abs(x)/.07)-.010*math.exp(-(x/.014)**2)
        shellmask(lambda x,z:min((top_(x)-z)*30,(.076-abs(x)-.18*max(0,-.02-z))*30,(z+.082-.25*max(0,abs(x)-.03))*30,((x/.036)**2+((z+.036+.10*abs(x)*.6)/.0105)**2-1)),rd,-.088,.088,-.088,.035,off=.010)
        fr=lambda x,z:-.1365+.9*x*x*6+.10*max(0,-z-.05)
        for sg in(-1,1):
            for x,L in((.030,.026),(.017,.013)):cyl((sg*x,fr(x,-.04)-.004,-.044),(sg*(x+.004),fr(x,-.02)-.010,-.044+L),.0046,.0006,bone,16)
            tube([(sg*.012,fr(.012,.0)-.004,-.004),(sg*.034,fr(.034,0)-.003,-.014),(sg*.050,fr(.05,0),-.034),(sg*.048,fr(.05,0),-.056)],.0022,gd)
        for i in range(-3,4):x=i*.0085;box((x,fr(x,-.03)-.001,-.0345),(.0078,.005,.0095),bone,bev=.0015)
        tube([(x,fr(x,-.06)-.004,-.066-.010*math.cos(x*30)) for x in np.linspace(-.034,.034,13)],.0022,gd)
    grp(n0,HM);return OBJ[n0:]
def lava():
    """A guitar cut from cooled lava, still glowing in the cracks."""
    n0=len(OBJ);m=pm('rock','#15110f',.62);n=N(m);v=n.a('TexVoronoi',feature='DISTANCE_TO_EDGE');v.inputs['Scale'].default_value=13;v.inputs['Randomness'].default_value=1;c=n.a('TexCoord');wn=n.noise(9,4,.6);mx=n.a('VectorMath',operation='MULTIPLY_ADD');n.l(wn.outputs[1],mx.inputs[0]);mx.inputs[1].default_value=(.10,.10,.10);n.l(c.outputs['Object'],mx.inputs[2]);n.l(mx.outputs[0],v.inputs['Vector'])
    q=n.ramp(v.outputs[0],[(.0,lin('#ff9a10')),(.045,lin('#ff2a00')),(.10,(0,0,0))]);n.l(q.outputs[0],n.p.inputs['Emission Color']);n.p.inputs['Emission Strength'].default_value=2.0;n.bump(v.outputs[0],.6,.006)
    O=[(.105,.045),(.075,.085),(.120,.165),(.040,.130),(-.030,.120),(-.095,.175),(-.170,.150),(-.265,.185),(-.230,.080),(-.275,.0),(-.225,-.085),(-.255,-.180),(-.150,-.150),(-.080,-.185),(-.020,-.115),(.050,-.130),(.110,-.150),(.080,-.080),(.105,-.045)]
    plate(O,.018,m,.008,smooth_=False);ob=pm('obs','#0a0709',.18,Coat_Weight=1.)
    neck(.085,.545,.044,ob,ob,21,lambda x:(plate([(0,.024),(.04,.050),(.10,.042),(.20,.062),(.15,.010),(.18,-.040),(.08,-.034),(.04,-.050),(0,-.024)],.006,m,.002,smooth_=False).__setattr__('location',(x,-.004,0)),tuners(x+.040,3,.036,.032,dsteel,True)))
    for i in(3,5,7,9,12,15,17):x=.545-.46*(1-2**(-(i-.5)/12))*1.35;ellip((x,-.0262,0),(.0045,.0012,.0045),glowm('#ff5a10',7),14)
    for x in(.045,-.055):box((x,-.030,0),(.030,.012,.074),dsteel,bev=.004)
    box((-.11,-.031,0),(.020,.012,.070),dsteel,bev=.003);strings(6,-.11,.545,.052,.036);grp(n0,IM);strap(leather('#1a0c08'));return OBJ[n0:]
def inst(g):
    if g not in INST3:return _i2(g)
    if g=='i_lava':return lava()
    q=axe({'i_painted':'calavera','i_clock':'tick'}[g])
    for m in{m for o in q if g=='i_painted' for m in getattr(o.data,'materials',[]) if m and m.name.split('.')[0]=='wd'}:N(m).p.inputs['Base Color'].default_value=(*lin('#8a3c10'),1)
    return q
def back(g):
    if g not in BACK3:return _b2(g)
    n0=len(OBJ);b=P.B.P['spine01'];cx,cy=float(b[0]),float(b[1]);cz=1.20*k
    if g=='b_moon':
        m=pm('moon','#e8dcb8',.7,Emission_Color=(*lin('#ffc860'),1),Emission_Strength=.42);n=N(m);a=n.noise(5,6,.65);q=n.ramp(a.outputs[0],[(.35,lin('#7a5c28')),(.6,lin('#ffd888'))]);n.l(q.outputs[0],n.p.inputs['Base Color']);n.l(q.outputs[0],n.p.inputs['Emission Color']);n.bump(a.outputs[0],.6,.02)
        R=.64;r2=.56;dx,dz=.17,.13;A=[(R*math.cos(t),R*math.sin(t)) for t in np.linspace(.98,2*math.pi+.32-.0,90)]
        # the inner edge is a second circle, cut between the two points where it meets the outer one
        d=math.hypot(dx,dz);al=math.atan2(dz,dx);co=(R*R-r2*r2+d*d)/(2*d*R);t0=math.acos(max(-1,min(1,co)));A=[(R*math.cos(t),R*math.sin(t)) for t in np.linspace(al+t0,al+2*math.pi-t0,90)];p1=A[-1];p0=A[0];ang=lambda p:math.atan2(p[1]-dz,p[0]-dx);a1,a0=ang(p1),ang(p0)
        while a0<a1:a0+=2*math.pi
        a0-=2*math.pi;I=[(dx+r2*math.cos(t),dz+r2*math.sin(t)) for t in np.linspace(a1,a0,90)][1:-1]
        o=plate(A+I,.020,m,.012,smooth_=False);o.location=(cx,cy+.30,cz+.02)
        for x,z,s_,L in((.50,.42,.060,.30),(.63,.12,.040,.20),(.34,.62,.034,.14),(-.62,.50,.034,.16),(.58,-.20,.030,.16)):
            tube([(cx+x,cy+.27,cz+z+s_),(cx+x,cy+.27,cz+z+s_+L)],.0022,gold);star((cx+x,cy+.27,cz+z),s_,glowm('#ffb020',1.3) if s_>.035 else gold)
    if g=='b_vinyl':
        blkv=pm('vin','#08080a',.22,Coat_Weight=.6);gdv=pm('gvin','#e0a83c',.2,1);LB=['#c4122e','#0a6ac0','#e8a01a','#0a8a5a','#8a1ab0','#d8501a','#1aa0b0']
        def disc(x,y,z,R,m,c):
            cyl((x,y+.004,z),(x,y-.004,z),R,R,m,96);cyl((x,y-.004,z),(x,y-.0055,z),R*.34,R*.34,pm('lab',c,.5),48);cyl((x,y-.0055,z),(x,y-.007,z),R*.045,R*.045,steel,16);tor((x,y-.0055,z),R*.24,R*.008,bone,(math.pi/2,0,0))
            for j in range(9):tor((x,y-.0040,z),R*(.42+.063*j),R*.0055,m if j%3 else dsteel if m is blkv else gold,(math.pi/2,0,0))
        for i in range(9):a=-.42+i*(math.pi+.84)/8;disc(cx+math.cos(a)*.52,cy+.30+.010*(i%2),cz+math.sin(a)*.54,.185,blkv,LB[i%7])
        for i in range(4):a=.55+i*(math.pi-1.1)/3;disc(cx+math.cos(a)*.40,cy+.26,cz+.02+math.sin(a)*.42,.125,gdv,LB[(i*2+1)%7])
    return OBJ[n0:]
