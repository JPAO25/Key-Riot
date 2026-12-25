# The harder rewards. cast.py runs this after its own gear, so everything here uses the same helpers and hero.
_v=open(HERE+'villain.py').read();_cut=lambda a,b:a+_v.split(a,1)[1].split(b,1)[0]
ATT=0
exec(_cut('def hat(',"if K=='calavera':"));exec(_cut('def axe(kind)','if STAGE:'))
HATS2=['g_sombrero','g_kabuto','g_plume','g_halo'];FACE2=['f_bandana','f_mardi','f_half'];INST2=['i_coffin','i_katana','i_violin','i_gold'];BACK2=['b_flags','b_marigold','b_phoenix']
MG=('#ff8a0a','#ffb21a','#f0560a')
def shellmask(cond,m,x0,x1,z0,z1,n=150,off=.0065):
    """A mask cut from a grid pressed onto the hero's own face: cond(x,z) below zero is cut away."""
    hs=P.hl(coords(P.body));hs=hs[(hs[:,1]<-.02)&(abs(hs[:,0])<.10)&(hs[:,2]>-.09)&(hs[:,2]<.14)]
    from scipy.interpolate import griddata
    from scipy.ndimage import gaussian_filter,minimum_filter
    xs=np.linspace(x0,x1,n);zs=np.linspace(z0,z1,n);X,Zz=np.meshgrid(xs,zs);bins={}
    for x,y,z in hs:                                          # keep only the front surface
        q=(round(x/.004),round(z/.004));bins[q]=(min(bins.get(q,(9,))[0],y),x,z)
    F_=np.array([(v[1],v[2],v[0]) for v in bins.values()]);Y=griddata(F_[:,:2],F_[:,2],(X,Zz),'linear',fill_value=-.05);Y=gaussian_filter(minimum_filter(Y,9),2.2)-off
    V=[(X[j,i],Y[j,i],Zz[j,i]) for j in range(n) for i in range(n)];ok=np.array([[cond(x,z)>0 for x in xs] for z in zs]);f=[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(n-1) for i in range(n-1) if ok[j,i] and ok[j,i+1] and ok[j+1,i] and ok[j+1,i+1]]
    me=bpy.data.meshes.new('mask');me.from_pydata([tuple(map(float,v)) for v in V],[],f);o=bpy.data.objects.new('mask',me);S.collection.objects.link(o);me.materials.append(m);me.polygons.foreach_set('use_smooth',[True]*len(f));q=o.modifiers.new('s','SOLIDIFY');q.thickness=.0025;OBJ.append(o);return o
_hg,_fg,_in,_bk=head_gear,face_gear,inst,back
def head_gear(g):
    if g not in HATS2:return _hg(g)
    n0=len(OBJ)
    if g=='g_sombrero':
        gt=pm('gt','#d9a441',.28,1);_,bf=hat(fabric('#1a1020',.6,fold=.1,sheen=.6),.165,lambda a,v:.066*v**2.6+.012*v*abs(math.sin(a)),.140,fabric('#0a5a5a',.6,fold=.1),dent=0)
        for v,rr in((.99,.0044),(.86,.0022),(.55,.0018)):tube([bf(i/90,v) for i in range(91)],rr,gt)
        for i in range(20):p=bf(i/20,.71);tor((p[0],p[1],p[2]+.003),.010,.0018,gt)
        for i in range(5):a=(i-2)*.34;flower((math.sin(a)*(hr[0]+.022),hc[1]-math.cos(a)*(hr[1]+.020),.100),.018,MG[i%3])
    if g=='g_kabuto':
        lq=pm('lq','#0c1024',.16,Coat_Weight=1.);rd=pm('rd','#0a4a6a',.2,Coat_Weight=1.);dome((hr[0]+.016,hr[1]+.016,hr[2]+.020),hc,.066,lq)
        for i in range(18):a=i*2*math.pi/18;tube([(math.sin(a)*(hr[0]+.018)*math.cos(t),hc[1]-math.cos(a)*(hr[1]+.018)*math.cos(t),hc[2]+(hr[2]+.021)*math.sin(t)) for t in np.linspace(-.1,1.45,12)],.0014,gold)
        for i in range(4):grid(lambda u,v:(lambda a:(math.sin(a)*(hr[0]+.020+.018*i+.020*v),hc[1]-math.cos(a)*(hr[1]+.014+.013*i+.017*v),.068-.024*i-.026*v))(1.15+u*(2*math.pi-2.3)),70,4,lq if i%2==0 else rd,.005)
        grid(lambda u,v:(lambda a:(math.sin(a)*(hr[0]+.018+.004*v),hc[1]-math.cos(a)*(hr[1]+.018+.044*v),.090-.012*v))((u-.5)*2.0),40,8,lq,.004)
        for sg in(-1,1):plate([(sg*x,z) for x,z in((.006,.0),(.030,.030),(.075,.075),(.098,.150),(.092,.205),(.080,.150),(.055,.095),(.020,.060),(.0,.045))],.003,gold,.0015).location=(0,-.150,.105)
        ellip((0,-.158,.120),(.018,.008,.018),glowm('#12c8ff',5),32)
    if g=='g_plume':
        ft=[hairmat('#0a6a5a',.35,'#6affe0'),hairmat('#c01050',.35,'#ff9ac0'),hairmat('#c08a20',.35,'#ffe0a0')]
        grid(lambda u,v:(lambda a:(math.sin(a)*(hr[0]+.006),hc[1]-math.cos(a)*(hr[1]+.006),.082+.022*v+.020*math.exp(-(a/.3)**2)*v))((u-.5)*3.4),80,6,gold,.003)
        for i in range(9):a=(i-4)*.235;b=(math.sin(a)*.066,-.118+.10*abs(a)**1.6*.35,.100);feather(b,(b[0]*1.2+math.sin(a)*.17,-.05,.105+math.cos(a)*(.22 if i%2==0 else .17)),ft[i%3 if i!=4 else 1],(0,-.03,.02),.038)
        for i in range(-3,4):ellip((math.sin(i*.24)*(hr[0]+.010),hc[1]-math.cos(i*.24)*(hr[1]+.012),.098),(.006,.005,.008),pm('gem','#b0104a' if i%2 else '#0a7a6a',.04,Coat_Weight=1.),18)
    if g=='g_halo':
        gl=glowm('#ffd27a',5);c=(0,.045,.150);o=tor(c,.150,.0042,gl,(math.pi/2-.22,0,0));tor((c[0],c[1]+.004,c[2]),.128,.0022,gold,(math.pi/2-.22,0,0))
        for i in range(12):
            a=i*math.pi/6;R_=.185 if i%2==0 else .172;s_=.017 if i%2==0 else .009;q=plate([(s_*(1 if j%2==0 else .42)*math.sin(j*math.pi/5),s_*(1 if j%2==0 else .42)*math.cos(j*math.pi/5)) for j in range(10)],.0022,gold if i%2==0 else gl,.0006,smooth_=False);q.rotation_euler=(math.pi/2-.22,0,0);q.location=(c[0]+math.cos(a)*R_,c[1]+.22*math.sin(a)*R_,c[2]+math.sin(a)*R_)
        for sg in(-1,0,1):tube([(sg*.045,.075,.055),(sg*.055,.065,.02+.030+.012)],.0014,gold)
    grp(n0,HM);return OBJ[n0:]
def face_gear(g):
    if g not in FACE2:return _fg(g)
    n0=len(OBJ);eye=lambda x,z,a=.0215,b=.0130:((abs(x)-.0325)/a)**2+((z-.0385)/b)**2-1
    if g=='f_bandana':
        bd=fabric('#0e1420',.85,fold=.6,wear='#26304a');grid(lambda u,v:(lambda a:(math.sin(a)*(.081+.006*math.sin(a*9)*v)*(1-.25*v*abs(math.cos(a))),-.012-math.cos(a)*(.131+.006*v-.03*v*v)*(1+.02*math.sin(a*11)),.012-(.090+.075*max(0,math.cos(a))**3)*v))((u-.5)*3.5),110,24,bd,.002);wh=pm('ink','#d8d2c4',.7)
        for i in range(-3,4):a=i*.22;tube([(math.sin(a)*.084,-.014-math.cos(a)*.1365,-.012-.006*(i%2)),(math.sin(a)*.0835,-.014-math.cos(a)*.1365,-.026-.006*(i%2))],.0016,wh)
    if g=='f_mardi':shellmask(lambda x,z:min(eye(x,z),(.071+.016*min(1,abs(x)/.055)-z)*30,(z-.010-.010*min(1,abs(x)/.05)+.010*math.exp(-(x/.012)**2))*30,(.071-abs(x))*30),pm('gd','#d9a441',.2,1),-.086,.086,-.005,.095);[ellip((sg*.0,-.128,.078),(.006,.004,.008),pm('gem','#0a5a9a',.04,Coat_Weight=1.),20) for sg in(1,)]
    if g=='f_half':shellmask(lambda x,z:min(eye(x,z),(x-.003)*30,1-(x/.071)**2-((z-.040)/.062)**2),pm('porc','#efebe2',.14,Coat_Weight=1.),0,.086,-.03,.10)
    grp(n0,HM);return OBJ[n0:]
def inst(g):
    if g not in INST2:return _in(g)
    if g!='i_gold':return axe({'i_coffin':'dusty','i_katana':'ronin','i_violin':'maestro'}[g])
    q=_in('i_start');gd=pm('solid','#e0a83c',.16,1);dk=pm('ebony','#120c0a',.25,Coat_Weight=.6)
    for o in q:
        for i,m in enumerate(o.data.materials if hasattr(o.data,'materials') else []):
            if m and m.name.split('.')[0] in('lac','w'):o.data.materials[i]=gd if m.name.startswith('lac') else dk
    return q
def back(g):
    if g not in BACK2:return _bk(g)
    n0=len(OBJ);b=P.B.P['spine01'];cx,cy=float(b[0]),float(b[1])
    if g=='b_flags':
        lq=pm('lq','#0c0c14',.2,Coat_Weight=1.);pk=glowm('#ffd070',3.5);fl=fabric('#101a4a',.7,fold=.1)
        for sg in(-1,1):
            x_=cx+sg*.20;y_=cy+.20;tz=1.98*k;cyl((x_+sg*.02,y_,.95),(x_+sg*.10,y_,tz),.009,.008,lq,16);cyl((x_+sg*.10,y_,tz-.02),(x_+sg*.42,y_,tz-.02),.006,.005,lq,12);grid(lambda u,v:(x_+sg*(.105-.05*v+.29*u),y_+.018*math.sin(v*7+u*2),tz-.04-.92*v),14,30,fl,.002);X,Z_=x_+sg*.23,tz-.36
            q=plate([((.095 if j%2==0 else .040)*math.sin(j*math.pi/5),(.095 if j%2==0 else .040)*math.cos(j*math.pi/5)) for j in range(10)],.003,pk,.0006,smooth_=False);q.rotation_euler=(math.pi/2,0,0);q.location=(X,y_-.034,Z_);[tube([(X-.10,y_-.030,Z_-.18-.05*j),(X+.08,y_-.030,Z_-.18-.05*j)],.006,pk) for j in range(3)]
    if g=='b_marigold':
        for i in range(34):
            a=-.55+i*(math.pi+1.1)/33;R_=.60+.03*math.sin(i*2.3);flower((cx+math.cos(a)*R_,cy+.24,1.18*k+math.sin(a)*R_*1.12),.058+.010*math.sin(i*1.7),MG[i%3])
        for i in range(18):a=-.5+i*(math.pi+1.0)/17;flower((cx+math.cos(a)*.51,cy+.27,1.18*k+math.sin(a)*.57),.036,('#c01a5a','#7a1ab0','#ffd23a')[i%3])
        for sg in(-1,1):
            for i,hh in enumerate((.20,.28,.16)):x=cx+sg*(.44+.09*i);z=.52*k;cyl((x,cy+.22,z),(x,cy+.22,z+hh),.022,.022,pm('wax','#efe2c4',.5,Subsurface_Weight=.3),20);ellip((x,cy+.22,z+hh+.026),(.009,.009,.024),glowm('#ffb040',16),14)
    if g=='b_phoenix':
        ft=[hairmat('#c8862a',.3,'#ffe6a8'),hairmat('#a8481a',.3,'#ffc070'),hairmat('#e0c890',.3,'#fff6dc')]
        for sg in(-1,1):
            for r,(n,L0,w,m) in enumerate(((9,.88,.085,0),(8,.60,.070,1),(6,.36,.055,2))):
                for i in range(n):
                    t=i/(n-1);a=1.38-t*1.75;L_=L0*(1-.38*t**1.5)*(1-.34*max(0,math.sin(a))**4);b0=(cx+sg*(.06+.16*math.cos(a)*(1-r*.2)),cy+.17-.012*r,1.28*k+.16*math.sin(a));feather(b0,(b0[0]+sg*math.cos(a)*L_,cy+.21-.012*r,b0[2]+math.sin(a)*L_),ft[m],(sg*.05*math.sin(a),0,.05),w,170)
            tube([(cx+sg*.04,cy+.15,1.16*k),(cx+sg*.13,cy+.14,1.36*k),(cx+sg*.26,cy+.15,1.50*k)],.022,gold,taper=lambda t:1-.6*t)
    return OBJ[n0:]
