import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/';os.makedirs(HERE+'build',exist_ok=True)
import numpy as np, json, gzip, glob, os, math
D=HERE+'mpfb2/src/mpfb/data/'
def rdobj():
    V=[];VT=[];F={};g=None
    for l in open(D+'3dobjs/base.obj'):
        t=l.split()
        if not t:continue
        if t[0]=='v':V.append([float(x) for x in t[1:4]])
        elif t[0]=='vt':VT.append([float(x) for x in t[1:3]])
        elif t[0]=='g':g=t[1]
        elif t[0]=='f':F.setdefault(g,[]).append([tuple(int(q)-1 for q in x.split('/')[:2]) for x in t[1:]])
    return np.array(V),np.array(VT),F
V0,VT,F=rdobj()
JN={g:sorted({i for f in fs for i,_ in f}) for g,fs in F.items() if g.startswith('joint')}
RIG=json.load(open(D+'rigs/standard/rig.default.json'));RIG=RIG.get('bones',RIG)
_w=json.load(open(D+'rigs/standard/weights.default.json'))['weights'];BN=list(RIG)
ORD=[];
def _add(b):
    if b in ORD:return
    if RIG[b]['parent']:_add(RIG[b]['parent'])
    ORD.append(b)
for b in BN:_add(b)
W=np.zeros((len(V0),len(ORD)),np.float32)
for b,l in _w.items():
    if b in ORD:
        for i,x in l:W[i,ORD.index(b)]+=x
s=W.sum(1,keepdims=True);W=W/np.where(s>0,s,1)
_c={}
def tgt(name):
    if name not in _c:
        p=[x for x in glob.glob(D+'targets/**/'+name+'.target.gz',recursive=True)]
        assert p,name
        d=np.zeros_like(V0)
        for l in gzip.open(p[0],'rt'):
            t=l.split()
            if len(t)==4 and t[0]!='#':d[int(t[0])]=[float(x) for x in t[1:]]
        _c[name]=d
    return _c[name]
def shape(sex,eth,old=.1,muscle=.0,weight=0.,face={},extra={}):
    v=V0.copy()
    for age,a in(('young',1-old),('old',old)):
        if a<=0:continue
        for e,x in eth.items():v+=a*x*tgt(f'{e}-{sex}-{age}')
        mu=[('averagemuscle',1-abs(muscle)),('maxmuscle' if muscle>0 else 'minmuscle',abs(muscle))];we=[('averageweight',1-abs(weight)),('maxweight' if weight>0 else 'minweight',abs(weight))]
        for m,x in mu:
            for w,y in we:
                if x*y>0:v+=a*x*y*tgt(f'universal-{sex}-{age}-{m}-{w}')
    for k,x in face.items():
        for n in([k] if not k.startswith('*') else ['l-'+k[1:],'r-'+k[1:]]):v+=x*tgt(n)
    o=np.stack([v[:,0],-v[:,2],v[:,1]],1)*.1       # metres, z up, facing -y
    o[:,2]-=o[:13380,2].min();return o
def rot(ax,an):
    a=np.asarray(ax,float);a=a/np.linalg.norm(a);K=np.array([[0,-a[2],a[1]],[a[2],0,-a[0]],[-a[1],a[0],0]]);return np.eye(3)+math.sin(an)*K+(1-math.cos(an))*K@K
def between(a,b):
    a=a/np.linalg.norm(a);b=b/np.linalg.norm(b);c=np.cross(a,b);n=np.linalg.norm(c)
    return np.eye(3) if n<1e-8 else rot(c,math.atan2(n,a@b))
class Body:
    def __init__(s,v):
        s.v=v;s.h={};s.t={}
        for b in ORD:
            for e,o in(('head',s.h),('tail',s.t)):
                q=RIG[b][e];o[b]=v[JN[q['cube_name']]].mean(0) if q['strategy']=='CUBE' else v[q['vertex_index']] if q['strategy']=='VERTEX' else v[q['vertex_indices']].mean(0)
        s.G={};s.P={};s.over={}
    def solve(s):
        for b in ORD:
            p=RIG[b]['parent'];Gp=s.G[p] if p else np.eye(3);s.P[b]=s.P[p]+Gp@(s.h[b]-s.h[p]) if p else s.h[b].copy()
            if b=='root' and 'rootpos' in s.over:s.P[b]=s.h[b]+s.over['rootpos']
            f=s.over.get(b);s.G[b]=f(s,b,Gp) if callable(f) else Gp
    def local(s,b,ax,an):               # rotate in world axes on top of the parent
        prev=s.over.get(b);R=rot(ax,an);s.over[b]=(lambda S,B,Gp:R@(prev(S,B,Gp) if prev else Gp))
    def aim(s,b,to,child=None):
        s.over[b]=lambda S,B,Gp:between(Gp@((S.h[child] if child else S.t[B])-S.h[B]),np.asarray(to(S) if callable(to) else to,float))@Gp
    def limb(s,a,m,e,target,pole):      # two-bone reach
        L1=np.linalg.norm(s.h[m]-s.h[a]);L2=np.linalg.norm(s.h[e]-s.h[m])
        def mid(S):
            A=S.P[a];T=np.asarray(target,float);d=T-A;D_=min(np.linalg.norm(d),(L1+L2)*.999);u=d/np.linalg.norm(d);x=(L1**2-L2**2+D_**2)/(2*D_);y=math.sqrt(max(L1**2-x*x,0));p=np.asarray(pole,float);p=p-u*(p@u);p/=np.linalg.norm(p);return A+u*x+p*y,A+u*D_
        s.aim(a,lambda S:mid(S)[0]-S.P[a],m);s.aim(m,lambda S:mid(S)[1]-S.P[m],e)
    def hand(s,sd,fwd,palm,curl):
        w='wrist'+sd;k=s.h['finger3-1'+sd]-s.h[w];k/=np.linalg.norm(k);side=s.h['finger2-1'+sd]-s.h['finger5-1'+sd];n=np.cross(k,side);n/=np.linalg.norm(n)
        if sd=='.R':n=-n                  # palm normal at rest
        thumb=s.h['finger1-2'+sd]-s.h[w]
        R0=np.stack([k,n,np.cross(k,n)],1)
        f=np.asarray(fwd,float);f/=np.linalg.norm(f);p=np.asarray(palm,float);p-=f*(p@f);p/=np.linalg.norm(p);R1=np.stack([f,p,np.cross(f,p)],1);R=R1@R0.T
        def lo(S,B,Gp):                   # share the forearm twist
            ax=Gp@(S.h[w]-S.h[B]);ax/=np.linalg.norm(ax);a=Gp@n;b=R@n;a=a-ax*(a@ax);b=b-ax*(b@ax);an=math.atan2(np.cross(a,b)@ax,a@b);return rot(ax,an*.6)@Gp
        s.over['lowerarm02'+sd]=lo;s.over[w]=lambda S,B,Gp:R
        lat=np.cross(p,f)                 # positive angle closes toward the palm
        for i in range(2,6):
            c=curl[i-1]
            for j in range(3):
                an=(c if np.isscalar(c) else c[j]);s.over[f'finger{i}-{j+1}{sd}']=(lambda an:lambda S,B,Gp:rot(-lat,an)@Gp)(an)
        c=curl[0]
        for j in range(3):s.over[f'finger1-{j+1}{sd}']=(lambda q:lambda S,B,Gp:rot(q[0],q[1])@Gp)(c[j])
    def skin(s,v=None):
        s.solve();v=s.v if v is None else v;o=np.zeros_like(v)
        for i,b in enumerate(ORD):
            w=W[:,i:i+1];m=w[:,0]>0
            if m.any():o[m]+=w[m]*((v[m]-s.h[b])@s.G[b].T+s.P[b])
        z=W.sum(1)<=0;o[z]=v[z];return o
