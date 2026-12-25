import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/';os.makedirs(HERE+'build',exist_ok=True)
import os
import numpy as np, json, subprocess, zlib
from scipy.signal import lfilter, butter, sosfilt, fftconvolve
from scipy.io import wavfile
SR=44100; PRE=0.5; CLICK=0.1
rng=np.random.default_rng(7)
N={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
def m(s):
    p=N[s[0]];i=1
    if s[1] in '#b': p+=1 if s[1]=='#' else -1;i=2
    return p+12*(int(s[i:])+1)
def hz(n): return 440*2**((n-69)/12)
def filt(x,kind,f,o=2): return sosfilt(butter(o,f,kind,fs=SR,output='sos'),x)
def env(n,a,d,s,r,dur):
    t=np.arange(n)/SR
    e=np.minimum(t/a,1)*(s+(1-s)*np.exp(-t/d))
    return e*np.clip(1-(t-dur)/r,0,1)**2*(t<dur+r)
def saw(f,n,ph=0,vib=0):
    t=np.arange(n)/SR
    inc=f/SR*(1+vib*np.sin(2*np.pi*5.4*t)*np.clip((t-.18)/.25,0,1)) if vib else np.full(n,f/SR)
    p=(np.cumsum(inc)+ph)%1; y=2*p-1
    a=p<inc; q=p[a]/inc[a]; y[a]-=2*q-q*q-1
    b=p>1-inc; q=(p[b]-1)/inc[b]; y[b]-=q*q+2*q+1
    return y
class Song:
    def __init__(s,key,title,style,bpm,bars,swing=0):
        s.key,s.title,s.style,s.bpm,s.bars,s.swing=key,title,style,bpm,bars,swing
        s.st=60/bpm/4; s.n=int((PRE+bars*16*s.st+3.5)*SR)
        s.bus={}; s.ev=[]; s.kicks=[]; s.crash=[]; s.hits=[]; s.lyr=[]
    def T(s,step): 
        return step*s.st+(s.swing*s.st if int(step)%2 else 0)
    def b(s,name):
        if name not in s.bus: s.bus[name]=np.zeros((2,s.n))
        return s.bus[name]
    def add(s,name,step,x,g=1,pan=0):
        i=int(round((PRE+s.T(step))*SR)); b=s.b(name); k=min(len(x),s.n-i)
        if k<=0:return
        b[0,i:i+k]+=x[:k]*g*np.sqrt((1-pan)/2)*1.414; b[1,i:i+k]+=x[:k]*g*np.sqrt((1+pan)/2)*1.414
    def seq(s,bar,text):
        out=[];p=bar*16
        for tok in text.replace('|',' ').split():
            a,d=tok.split(':');d=int(d)
            if a!='r': out.append((p,d,[m(q) for q in a.split('+')]))
            p+=d
        return out
    def play(s,evs,fn,hot=0):
        for p,d,ms in evs:
            fn(p,d,ms); s.ev.append(dict(p=p,d=d,n=max(ms),hot=hot))
    def drums(s,bar,pats,kit):
        for name,pat in pats.items():
            pat=pat.replace(' ','')
            for i,c in enumerate(pat):
                if c=='.':continue
                v={'x':1,'o':.6,'-':.35}[c]; kit[name](s,bar*16+i,v)
# ---- drums
def kick(f0=48,f1=160,dec=.16,click=.5):
    n=int(.45*SR);t=np.arange(n)/SR
    ph=2*np.pi*np.cumsum(f0+f1*np.exp(-t/.022))/SR
    return np.sin(ph)*np.exp(-t/dec)*np.minimum(t/.0008,1)+click*filt(rng.normal(size=n),'high',2500)*np.exp(-t/.004)
def snare(tone=190,dec=.13,bright=1200,ns=.7):
    n=int(.5*SR);t=np.arange(n)/SR
    return .7*np.sin(2*np.pi*(tone*t+14*(1-np.exp(-t/.012))/10))*np.exp(-t/.07)+ns*filt(rng.normal(size=n),'high',bright)*np.exp(-t/dec)
def hat(dec=.03,f=7500):
    n=int(max(.1,dec*6)*SR);t=np.arange(n)/SR
    return filt(rng.normal(size=n),'high',f)*np.exp(-t/dec)
def crash():
    n=int(2.4*SR);t=np.arange(n)/SR
    x=filt(rng.normal(size=n),'high',3500)
    for f in (3130,4210,5333,6790): x+=.25*np.sin(2*np.pi*f*t+3*np.sin(2*np.pi*f*.71*t))
    return x*np.exp(-t/.6)
def tom(f):
    n=int(.5*SR);t=np.arange(n)/SR
    return np.sin(2*np.pi*np.cumsum(f*(1+.6*np.exp(-t/.03)))/SR)*np.exp(-t/.16)+.12*rng.normal(size=n)*np.exp(-t/.01)
def kit(k,sn,h,o,vol=(1,.6,.16,.14,.2),sr=.25):
    c=crash();ts=[tom(f) for f in (170,125,88)]
    def K(s,p,v): s.kicks.append(p); s.hits.append((p,0,v)); s.add('dr',p,k,vol[0]*v)
    def S(s,p,v): s.hits.append((p,1,v)); s.add('dr',p,sn,vol[1]*v); s.add('rv',p,sn,vol[1]*v*sr)
    def C(s,p,v): s.add('dr',p,c,vol[4]*v,-.25); s.crash.append(p)
    return dict(k=K,s=S,h=lambda s,p,v:s.add('dr',p,h,vol[2]*v,.3),o=lambda s,p,v:s.add('dr',p,o,vol[3]*v,.3),c=C,
      a=lambda s,p,v:s.add('dr',p,ts[0],.6*v,-.4),b=lambda s,p,v:s.add('dr',p,ts[1],.6*v,0),d=lambda s,p,v:s.add('dr',p,ts[2],.7*v,.4))
def reverb(x,dec,f=5000,seed=1):
    r=np.random.default_rng(seed);n=int(dec*2.2*SR);t=np.arange(n)/SR;out=[]
    for c in range(2):
        ir=filt(r.normal(size=n),'low',f)*np.exp(-t/dec*2.2)*np.minimum(t/.012,1); ir/=np.sqrt((ir**2).sum())
        out.append(fftconvolve(x[c],ir)[:x.shape[1]])
    return np.array(out)
def delay(x,sec,fb=.4,reps=4):
    y=np.zeros_like(x);d=int(sec*SR)
    for i in range(1,reps+1):
        k=i*d
        if k<x.shape[1]: y[:,k:]+=(x if i%2 else x[::-1])[:,:-k]*fb**i
    return y
def duck(s,x,amt,rel):
    g=np.ones(s.n);t=np.arange(int(.5*SR))/SR;e=1-amt*np.exp(-(t/rel)**2)
    for p in s.kicks:
        i=int((PRE+s.T(p))*SR);k=min(len(e),s.n-i);g[i:i+k]=np.minimum(g[i:i+k],e[:k])
    return x*g
# ============ 1 synthwave
def synthwave():
    s=Song('neon','Midnight Arcade','Synthwave',120,56)
    K=kit(kick(46,170,.17),snare(185,.17,900,.9),hat(.028),hat(.12),(.95,.62,.17,.13,.17),.5)
    ch={'Am':'A','F':'F','C':'C','G':'G'}
    tri={'Am':[57,60,64],'F':[53,57,60],'C':[55,60,64],'G':[55,59,62]}
    root={'Am':33,'F':29,'C':36,'G':31}
    V=['Am','F','C','G'];C=['F','G','Am','C','F','G','Am','Am']
    prog=V*7+C+V*2+C+['F','G','Am','Am']
    def pad(bar,c,g):
        n=int((16*s.st+.5)*SR);x=np.zeros((2,n))
        for q in tri[c]:
            for i,dt in enumerate((-.09,-.03,.04,.1)):
                x[i%2]+=saw(hz(q+dt),n,rng.random())
        e=env(n,.12,9,1,.4,16*s.st)
        for c_ in range(2):
            y=filt(x[c_],'low',1500)*e; b=s.b('pad');i=int((PRE+s.T(bar*16))*SR);b[c_,i:i+n]+=y*g
    def bass(p,q,d,g=1):
        n=int((d*s.st+.08)*SR);f=hz(q);t=np.arange(n)/SR
        x=filt(saw(f,n)+saw(f*1.006,n,.3),'low',420)+.6*filt(saw(f,n),'low',1800)*np.exp(-t/.05)+.7*np.sin(2*np.pi*f*t)
        s.add('bass',p,x*env(n,.003,.25,.6,.05,d*s.st),.3*g)
    def lead(p,d,ms):
        for q in ms:
            n=int((d*s.st+.2)*SR);f=hz(q);L=d*s.st*.95
            x=saw(f*1.003,n,.1,.005)+saw(f*.997,n,.6,.005)+.5*saw(f/2,n,.2,.005)
            t=np.arange(n)/SR; x=filt(x,'low',2600)+.8*filt(x,'low',6500)*np.exp(-t/.09)
            s.add('pl',p,x*env(n,.004,.3,.7,.12,L),.17)
    def pluck(p,d,ms):
        for q in ms:
            n=int(.5*SR);f=hz(q);t=np.arange(n)/SR
            x=sum(np.sin(2*np.pi*f*k*t+k)/k*np.exp(-t*(3+2.6*k)) for k in range(1,14) if f*k<18000)
            s.add('pl',p,x*np.minimum(t/.002,1),.5,.35 if (p//2)%2 else -.35)
    def arp(bar,c,pat):
        o=[q+12 for q in tri[c]]+[tri[c][0]+24]; ev=[]
        for i,ch_ in enumerate(pat):
            if ch_!='.': ev.append((bar*16+i,2,[o[int(ch_)]]))
        s.play(ev,pluck)
    A1='0.1.2.3.2.1.2.1.';A2='0.123.2.0.123.2.';A3='01230.2.32103.2.'
    for b,c in enumerate(prog):
        hot=28<=b<36 or 44<=b<52
        pad(b,c,.05 if hot else .038 if b>=4 else .045)
        if b<8: arp(b,c,A1 if b<4 else A2)
        if 24<=b<28: arp(b,c,A2 if b<26 else A3)
        if 36<=b<40: arp(b,c,A1)
        if 40<=b<44: arp(b,c,A3)
        if 52<=b<56: arp(b,c,A1)
        if 8<=b<36 or 40<=b<54:
            for i in range(8): bass(b*16+i*2,root[c]+(12 if i%2 and hot else 0),2)
        elif b>=4: bass(b*16,root[c],15,.8)
        if 4<=b<8: s.drums(b,dict(k='x...x...x...x...'),K)
        elif 8<=b<24: s.drums(b,dict(k='x...x...x...x...',s='....x.......x...',h='..x...x...x...x.' if b<16 else 'x-x-x-x-x-x-x-x-'),K)
        elif 24<=b<27: s.drums(b,dict(k='x...x...x...x...',s='x...x...x...x...' if b<26 else 'x.x.x.x.x.x.x.x.'),K)
        elif b==27: s.drums(b,dict(s='o.o.o.o.xxxxxxxx',k='x...x...x...x...'),K)
        elif hot: s.drums(b,dict(k='x...x...x...x...' if b%4!=3 else 'x...x...x..xx...',s='....x.......x...' if b%8!=7 else '....x.....x.x.xx',h='x-o-x-o-x-o-x-o-',o='..x...x...x...x.'),K)
        elif 40<=b<43: s.drums(b,dict(k='x...x...x...x...',o='..o...o...o...o.'),K)
        elif b==43: s.drums(b,dict(k='x...x...x...x...',a='x.x.....',b='....x.x.',d='........x.x.xxxx'),K)
        elif 52<=b<54: s.drums(b,dict(k='x...x...x...x...',h='..x...x...x...x.'),K)
        if b in (8,28,32,44,48,52): s.drums(b,dict(c='x'),K)
    v1='A4:4 C5:4 E5:6 D5:2|C5:4 A4:4 F4:4 A4:4|G4:4 C5:4 E5:4 G5:4|D5:8 B4:4 G4:4|A4:2 A4:2 C5:4 E5:2 E5:2 D5:4|C5:2 D5:2 C5:2 A4:2 F4:4 A4:4|G4:2 C5:2 E5:2 G5:2 E5:4 C5:4|B4:4 D5:4 G5:8'
    v2='E5:3 E5:3 D5:2 C5:4 A4:4|A4:2 C5:2 F5:4 E5:2 C5:2 A4:4|G5:3 G5:3 E5:2 C5:2 D5:2 E5:4|D5:2 E5:2 D5:2 B4:2 G4:8|A5:2 E5:2 C5:2 E5:2 A5:2 E5:2 D5:2 C5:2|F5:2 C5:2 A4:2 C5:2 F5:4 A5:4|G5:1 A5:1 G5:2 E5:4 G5:1 A5:1 G5:2 C6:4|B5:4 A5:4 G5:8'
    c1='A5:6 G5:2 F5:4 E5:4|D5:6 E5:2 G5:4 B5:4|C6:6 B5:2 A5:4 E5:4|G5:8 E5:4 G5:4|A5:3 A5:3 C6:2 A5:4 G5:4|B5:3 B5:3 D6:2 B5:4 G5:4|A5:2 B5:2 C6:2 B5:2 A5:2 G5:2 E5:2 G5:2|A5:12 r:4'
    c2='A5:2 A5:1 G5:1 F5:2 G5:2 A5:4 C6:4|B5:2 B5:1 A5:1 G5:2 A5:2 B5:4 D6:4|C6:2 B5:2 A5:2 E5:2 A5:2 B5:2 C6:4|G5:6 A5:2 G5:4 E5:4|A5:1 C6:1 A5:2 F5:4 A5:1 C6:1 F6:2 C6:4|B5:1 D6:1 B5:2 G5:4 B5:1 D6:1 G6:2 D6:4|E6:2 D6:2 C6:2 B5:2 A5:2 B5:2 C6:2 D6:2|E6:4 C6:4 A5:8'
    s.play(s.seq(8,v1),lead);s.play(s.seq(16,v2),lead);s.play(s.seq(28,c1),lead,1);s.play(s.seq(44,c2),lead,1)
    e=56*16;s.play([(e,8,[69,76,81])],lead,1);s.drums(56,dict(k='x',c='x'),K);bass(e,33,14)
    B=s.bus;s.kicks.sort()
    back=B['dr']*.62+duck(s,B['bass'],.6,.13)*1.05+duck(s,B['pad'],.65,.16)*1.25+reverb(B['rv'],.9)*.5+duck(s,reverb(B['pad'],2.2),.5,.16)*.35
    pl=B['pl']*.9;pl=pl+delay(pl,s.st*3,.38)*.7+reverb(pl,1.8)*.22
    return s,back,pl
# ============ 2 rock
KS={}
def string(q,mute,seed):
    k=(q,mute,seed)
    if k not in KS:
        n=int((.45 if mute else 3.2)*SR);f=hz(q)*(1+(seed-.5)*.0016);P=SR/f-.5;i=int(P);fr=P-i
        r=np.random.default_rng(q*7+seed*131);x=np.zeros(n);b=r.uniform(-1,1,i+1);b=lfilter([.6],[1,-.4],b);b-=b.mean();x[:i+1]=b
        g=.93 if mute else .9965
        a=np.zeros(i+3);a[0]=1;a[i]-=g*.5*(1-fr);a[i+1]-=g*.5;a[i+2]-=g*.5*fr
        KS[k]=lfilter([1],a,x)
    return KS[k]
def amp(x,drive,lo=95,hi=4600):
    x=filt(x,'high',lo);x=x+.9*filt(filt(x,'high',500),'low',1500)
    y=np.tanh(x*drive);y=np.tanh(filt(y,'high',90)*1.6)
    return filt(filt(y,'low',hi,4),'high',85)
def rock():
    s=Song('volt','Voltage Riot','Hard rock',140,64)
    K=kit(kick(52,190,.13,.9),snare(205,.15,1100,1.0),hat(.035,6500),hat(.16,5500),(1.0,.78,.2,.17,.27),.35)
    def strum(tag,p,d,qs,mute=False,g=1,seeds=(0,1)):
        for side,sd in enumerate(seeds):
            for q in qs:
                y=string(q,mute,sd);n=min(len(y),int((d*s.st+.03)*SR));y=y[:n].copy();r=int(.025*SR);y[-r:]*=np.linspace(1,0,r)
                b=s.b(tag);i=int(round((PRE+s.T(p))*SR));b[side,i:i+n]+=y*g
    pw=lambda q:[q,q+7,q+12]
    def riff(p,d,ms): strum('pr',p,d,pw(ms[0]))
    def chug(p,d,ms):
        low=ms[0]<=41; strum('pr',p,d,pw(ms[0]),mute=low and d<=2,g=1.25 if low else 1)
    def lead(p,d,ms):
        for q in ms:
            n=int((d*s.st+.06)*SR);t=np.arange(n)/SR;L=d*s.st
            f=hz(q)*(1+.007*np.sin(2*np.pi*5.8*t)*np.clip((t-.22)/.2,0,1))
            ph=np.cumsum(f)/SR
            x=sum(np.sin(2*np.pi*k*ph+.4*k)/k**.9*np.exp(-t*.35*k) for k in range(1,12))
            x+=.5*filt(rng.normal(size=n),'high',1500)*np.exp(-t/.006)
            s.add('ld',p,x*env(n,.002,1.5,.6,.05,L),.5)
    bs=lambda p,q,d:bassn(p,q,d)
    def bassn(p,q,d):
        n=int((d*s.st+.04)*SR);f=hz(q);t=np.arange(n)/SR
        x=np.tanh(1.8*(np.sin(2*np.pi*f*t)+.5*filt(saw(f,n),'low',1400)))
        s.add('bass',p,x*env(n,.003,.5,.7,.03,d*s.st*.95),.36)
    RA='E2:2 E2:2 G2:2 E2:2 A2:4 G2:4|E2:2 E2:2 G2:2 E2:2 B2:4 A2:4|E2:2 E2:2 G2:2 E2:2 A2:4 B2:4|D3:3 D3:3 C3:2 B2:4 G2:4'
    RB='E2:2 E2:2 E2:1 E2:1 E2:2 G2:4 E2:4|E2:2 E2:2 E2:1 E2:1 E2:2 A2:4 G2:4|C3:2 C3:2 C3:4 D3:4 D3:4|E2:2 E2:2 G2:2 A2:2 B2:4 r:4'
    RC='E2:2 E2:2 E2:1 E2:1 E2:2 G2:2 A2:2 G2:2 E2:2|E2:2 E2:2 E2:1 E2:1 E2:2 B2:2 A2:2 G2:4|C3:4 C3:2 D3:2 D3:4 E3:4|D3:2 C3:2 B2:2 A2:2 G2:2 A2:2 B2:4'
    CH='E5:6 D5:2 C5:4 E5:4|F#5:6 E5:2 D5:4 A4:4|G5:6 F#5:2 E5:4 B4:4|D5:8 B4:4 D5:4|E5:3 E5:3 G5:2 E5:4 C5:4|F#5:3 F#5:3 A5:2 F#5:4 D5:4|G5:2 F#5:2 E5:2 D5:2 E5:4 G5:4|B5:12 r:4'
    SO='E5:2 G5:2 A5:2 B5:2 A5:2 G5:2 E5:4|D5:2 E5:2 G5:1 A5:1 G5:2 E5:4 D5:4|B5:3 B5:3 A5:2 G5:1 A5:1 G5:2 E5:4|G5:2 E5:2 D5:2 B4:2 D5:8|E5:1 G5:1 E5:2 G5:1 A5:1 G5:2 A5:1 B5:1 A5:2 B5:4|D6:4 B5:2 A5:2 G5:2 A5:2 B5:4|E6:3 E6:3 D6:2 B5:1 D6:1 B5:2 A5:2 G5:2|A5:2 B5:2 D6:2 E6:2 E6:8'
    BD='E2:4 r:4 E2:2 E2:2 G2:4|A2:4 r:4 G2:2 E2:2 E2:4|E2:4 r:4 E2:2 E2:2 B2:4|C3:4 D3:4 D3:2 D3:2 D3:2 D3:2'
    def ply(bar,t,fn,hot=0,bass=True):
        ev=s.seq(bar,t);s.play(ev,fn,hot)
        if bass:
            for p,d,ms in ev:bassn(p,ms[0]-(12 if ms[0]>43 else 0),d)
    def chorus(bar):
        s.play(s.seq(bar,CH),lead,1)
        for i,q in enumerate([36,38,40,43,36,38,40,47-12]):
            q0=q+12 if q<40 else q
            for p,d in ((0,6),(6,2),(8,4),(12,4)):
                strum('rg',(bar+i)*16+p,d,pw(q0),seeds=(2,3))
            for j in range(8): bassn((bar+i)*16+j*2,q if q>=28 else q+12,2)
    ply(0,RA,riff,0,False);ply(4,RA,riff);ply(8,RB,chug);ply(12,RB,chug);chorus(16);ply(24,RA,riff);ply(28,RC,chug);ply(32,RC,chug);chorus(36)
    s.play(s.seq(44,SO),lead,1)
    for i,q in enumerate([40,40,43,38,40,43,45,47]):
        for j in range(8):
            strum('rg',(44+i)*16+j*2,2,pw(q),mute=j%4!=0,seeds=(2,3));bassn((44+i)*16+j*2,q-12,2)
    ply(52,BD,riff);chorus(56)
    e=64*16;s.play([(e,12,[40])],riff,1);bassn(e,28,14);s.drums(64,dict(k='x',c='x',s='x'),K)
    for b in range(64):
        if b<4: pat=dict(h='x...x...x...x...') if b<3 else dict(h='x...x...',a='........x.x.',b='............x.',d='..............xx')
        elif b<8 or 24<=b<28: pat=dict(k='x.....x.x.x.....',s='....x.......x...',o='x...x...x...x...')
        elif b<16 or 28<=b<36: pat=dict(k='x.x...x.x.....x.',s='....x.......x...',h='x.o.x.o.x.o.x.o.')
        elif 52<=b<56: pat=dict(k='x.......x.x.....',s='............x...' if b<55 else '........x.x.x.xx',o='x...x...x...x...')
        else: pat=dict(k='x.x...x.x.x...x.',s='....x.......x...',o='x...x...x...x...')
        if b in (15,35,43,51,27): pat=dict(k='x...x...x...x...',s='....x...',a='........xx..',b='..........xx',d='............xxxx')
        if b in (4,8,16,20,24,28,36,40,44,48,52,56,60): pat['c']='x'
        s.drums(b,pat,K)
    B=s.bus
    rg=np.array([amp(B['rg'][c],3.2) for c in (0,1)]);pr=np.array([amp(B['pr'][c],3.2) for c in (0,1)])
    ld=np.array([amp(B['ld'][c],2.4,200,5200) for c in (0,1)])
    ld=ld+delay(ld,s.st*3,.3,3)*.7+reverb(ld,1.4)*.25
    back=B['dr']*.62+B['bass']*.95+rg*.2+reverb(B['rv'],.7,7000)*.5+reverb(B['dr'],.5,6000)*.07
    pl=pr*.4+reverb(pr,.6)*.05+ld*.36
    return s,back,pl
# ============ 3 lofi
def lofi():
    s=Song('rain','Rooftop Rain','Lo-fi hip-hop',84,36,.3)
    lp=lambda x,f:filt(x,'low',f)
    K=kit(lp(kick(50,90,.15,.2),2500),lp(snare(175,.1,700,.8),5200),lp(hat(.03,5000),9000),lp(hat(.1,5000),9000),(1.05,.6,.2,.14,.08),.25)
    def ep(tag,p,d,ms,g=.2,pan=0):
        for j,q in enumerate(ms):
            L=d*s.st;n=int((L+.35)*SR);t=np.arange(n)/SR;f=hz(q)
            I=1.5*np.exp(-t/.35)+.25
            x=np.sin(2*np.pi*f*t+I*np.sin(2*np.pi*f*t))+.22*np.sin(2*np.pi*f*14*t)*np.exp(-t/.05)*(f*14<16000)+.3*np.sin(2*np.pi*f*2*t)*np.exp(-t/.5)
            x*=np.exp(-t/1.5)*np.minimum(t/.002,1)*np.clip(1-(t-L)/.3,0,1)
            tr=1+.12*np.sin(2*np.pi*4.5*t)
            s.add(tag,p,x*tr,g,pan+(j-len(ms)/2)*.12)
    def vib(p,d,ms):
        for q in ms:
            n=int(1.6*SR);t=np.arange(n)/SR;f=hz(q)
            x=np.sin(2*np.pi*f*t)*np.exp(-t/.6)+.35*np.sin(2*np.pi*f*4*t)*np.exp(-t/.14)+.12*np.sin(2*np.pi*f*10*t)*np.exp(-t/.04)
            s.add('pl',p,x*np.minimum(t/.0015,1),.42);ep('pl',p,d,[q],.13)
    Ch=dict(Dm=[53,57,60,64],G=[53,57,59,64],C=[52,55,59,62],Am=[55,59,60,64],F=[53,57,60,64],E=[52,56,62,67]);R=dict(Dm=38,G=31,C=36,Am=33,F=29,E=28)
    P=['Dm','G','C','Am'];Q=['F','E','Am','C']
    prog=P*3+Q*2+P+P*3+P[:4]
    prog=prog[:36]
    def sb(p,q,d):
        n=int((d*s.st+.06)*SR);t=np.arange(n)/SR;f=hz(q);x=np.tanh(1.4*np.sin(2*np.pi*f*t))+.12*np.sin(4*np.pi*f*t)
        s.add('bass',p,x*env(n,.006,.8,.6,.05,d*s.st*.95),.42)
    for b,c in enumerate(prog):
        if b<4 or b>=32: s.play([(b*16,4,[q+12 for q in Ch[c]]),(b*16+6,2,[q+12 for q in Ch[c][1:]]),(b*16+8,4,[Ch[c][-1]+12]),(b*16+12,2,[Ch[c][-2]+12]),(b*16+14,2,[Ch[c][-1]+15 if c=='C' else Ch[c][-1]+12])],lambda p,d,ms:ep('pl',p,d,ms,.24))
        elif 20<=b<24:
            o=[q+12 for q in Ch[c]]+[Ch[c][0]+24]
            s.play([(b*16+i*2,2,[o[k]]) for i,k in enumerate((0,1,2,3,4,3,2,1))],lambda p,d,ms:ep('pl',p,4,ms,.4))
            ep('ch',b*16,15,Ch[c],.12)
        else:
            ep('ch',b*16,6,Ch[c],.17);ep('ch',b*16+7,3,Ch[c],.1);ep('ch',b*16+10,5,Ch[c],.14)
        r=R[c]
        if b>=4 and not 20<=b<23:
            sb(b*16,r,5);sb(b*16+7,r,2);sb(b*16+10,r+(7 if r<34 else -5),4)
        elif b>=20: sb(b*16,r,14)
        if 2<=b<4: s.drums(b,dict(h='x.o.x.o.x.o.x.o.'),K)
        elif 4<=b<20 or 24<=b<34: s.drums(b,dict(k='x......x..x.....' if b%2 else 'x......x..x..-..',s='....x.......x...' if b%4!=3 else '....x..-....x..o',h='x-o.x-o-x.o-x-o.'),K)
        elif b==23: s.drums(b,dict(k='x.......x.......',s='............x.oo'),K)
        if b in (4,24): s.drums(b,dict(c='o'),K)
    A='A5:4 G5:2 E5:2 F5:4 D5:4|E5:2 G5:2 B5:4 A5:4 G5:4|G5:3 E5:1 D5:4 E5:4 G5:4|E5:8 C5:4 D5:4|A5:2 A5:2 C6:4 A5:2 G5:2 F5:4|G5:2 A5:2 B5:4 D6:4 B5:4|G5:2 E5:2 D5:2 E5:2 G5:4 B5:4|A5:8 G5:4 E5:4'
    Bm='C6:4 A5:2 G5:2 A5:4 F5:4|E5:2 G#5:2 B5:4 D6:4 B5:4|C6:3 B5:1 A5:2 G5:2 E5:4 A5:4|G5:8 E5:4 G5:4|A5:2 C6:2 E6:4 C6:2 A5:2 G5:4|G#5:2 B5:2 D6:4 E6:2 D6:2 B5:4|C6:3 D6:1 C6:2 A5:2 E5:4 G5:4|C6:8 B5:4 G5:4'
    A2='A5:3 A5:1 G5:2 E5:2 F5:2 E5:2 D5:4|E5:2 G5:1 A5:1 B5:4 A5:2 G5:2 D5:4|G5:3 E5:1 D5:2 E5:2 G5:2 A5:2 B5:4|C6:4 B5:2 A5:2 E5:8|A5:1 B5:1 C6:2 A5:4 D6:2 C6:2 A5:4|B5:1 C6:1 D6:2 B5:4 E6:2 D6:2 B5:4|G5:2 B5:2 D6:2 B5:2 G5:2 E5:2 D5:4|E5:3 G5:1 A5:4 C6:8'
    s.play(s.seq(4,A),vib);s.play(s.seq(12,Bm),vib,1);s.play(s.seq(24,A2),vib,1)
    e=36*16;s.play([(e,10,[60,64,67,71,74])],lambda p,d,ms:ep('pl',p,d,ms,.24));sb(e,36,12);s.drums(36,dict(k='x'),K)
    B=s.bus;n=s.n
    cr=np.zeros(n);idx=rng.integers(0,n,int(n/SR*9));cr[idx]=rng.uniform(-1,1,len(idx))**3;cr=filt(cr,'high',900)*.35
    rain=filt(filt(rng.normal(size=(2,n)),'high',700),'low',5200)*.012
    back=B['dr']*.7+duck(s,B['bass'],.35,.12)*.9+duck(s,B['ch'],.35,.18)*1.15+reverb(B['rv'],.6)*.35+rain+cr
    fade=np.clip((n-np.arange(n))/(2.5*SR),0,1);back=back*fade
    pl=B['pl'];pl=pl+delay(pl,s.st*3,.3,3)*.45+reverb(pl,1.6,4000)*.3
    return s,back,pl
# ---- charts
def lanes(ev,seed):
    r=np.random.default_rng(seed);out=[];prev=None;run=0
    for i,e in enumerate(ev):
        w=[x['n'] for x in ev[max(0,i-5):i+6]];u=sorted(set(w));k=u.index(e['n'])
        l=int(round(k/(len(u)-1)*3)) if len(u)>1 else (i//2)%4
        if prev:
            pl,pn,pt=prev
            if e['n']==pn: l=pl
            elif l==pl:
                l=pl+(1 if e['n']>pn else -1)
                if l<0 or l>3: l=int(r.choice([1,2]))
            run=run+1 if l==pl else 0
            if run>=2 or (l==pl and e['t']-pt<.16): l=(l+(1 if (i//4)%2 else 3))%4;run=0
        prev=(l,e['n'],e['t']);out.append(l)
    return out
def chart(s):
    ev=sorted(s.ev,key=lambda e:e['p'])
    for e in ev:e['t']=s.T(e['p'])
    beat=s.st*4;res={}
    for diff in('easy','medium','hard','vhard','expert'):
        if diff=='hard': pick=list(ev)
        elif diff in('vhard','expert'):
            X=diff=='expert'
            pick=list(ev);have=[e['t'] for e in ev]
            for p,k,v in sorted(set(s.hits)):
                t=s.T(p);i=int(np.searchsorted(have,t));near=min([abs(have[j]-t) for j in(i-1,i) if 0<=j<len(have)]+[9]);inh=any(e['d']*s.st>=beat*1.4 and e['t']<t<e['t']+e['d']*s.st*.85+.1 for e in ev[max(0,i-3):i])
                if (v>.5 or X and v>.3) and near>=(.095 if X else .105) and (X or not inh) and t<s.bars*16*s.st: pick.append(dict(p=p,d=1,n=(ev[min(max(i-1,0),len(ev)-1)]['n']+(9 if k else -9)),hot=0,t=t))
            if X:      # the busy sections also follow the running eighth notes
                have=sorted(e['t'] for e in pick);hot={e['p']//16 for e in ev if e['hot']};hb=hot|{p//16 for p,_,_ in s.hits}
                for b in sorted(hb):
                    for p in range(b*16,b*16+16,1 if b in hot and s.st>=.13 else 2):
                        t=s.T(p);i=int(np.searchsorted(have,t))
                        if t<s.bars*16*s.st and min([abs(have[j]-t) for j in(i-1,i) if 0<=j<len(have)]+[9])>=.1:
                            k=int(np.argmin([abs(e['t']-t) for e in ev]));pick.append(dict(p=p,d=1,n=ev[k]['n']+(5 if p%4 else -5),hot=0,t=t))
            pick.sort(key=lambda e:e['t']);q=[]
            for e in pick:
                if not q or e['t']-q[-1]['t']>=.095:q.append(e)
            pick=q
        else:
            if diff=='easy': pr=lambda e:0 if e['p']%8==0 else 1 if e['p']%4==0 else 9
            else: pr=lambda e:0 if e['p']%4==0 else 1 if e['p']%8==6 else 2 if e['p']%8==2 and (e['p']//16)%4==3 else 3 if e['p']%8==3 else 9
            gap={'easy':.68,'medium':.2}[diff];pick=[]
            for e in sorted([e for e in ev if pr(e)<9],key=lambda e:(pr(e),e['p'])):
                if all(abs(e['t']-x['t'])>=gap for x in pick): pick.append(e)
            pick.sort(key=lambda e:e['p'])
        L=lanes(pick,5);out=[];hl,he=-1,-9
        for i,(e,l) in enumerate(zip(pick,L)):
            nx=pick[i+1]['t'] if i+1<len(pick) else 1e9
            h=0
            if e['d']*s.st>=beat*1.4: h=min(e['d']*s.st*.85,(1e9 if diff=='expert' else nx)-e['t']-.16);h=h if h>.45 else 0
            if e['t']<he+.12:           # Expert keeps tapping while a note is held, in the other lanes
                h=0
                if l==hl: l=(l+1+i%3)%4
            elif h: hl,he=l,e['t']+h
            out.append([round(e['t'],4),l,round(h,3)])
            dbl=(diff in('hard','vhard','expert') and ((e['hot'] and e['p']%8==0) or e['p'] in s.crash)) or (diff=='medium' and e['p'] in s.crash) or (diff in('vhard','expert') and (e['p']%8==0 if e['hot'] else e['p']%16==0) and e['d']>1) or (diff=='expert' and e['p']%(4 if e['hot'] else 8)==0 and e['t']>=he+.12)
            if dbl and not (e['t']<he+.12 and hl==(l+2)%4): out.append([round(e['t'],4),(l+2)%4,0])
        res[diff]=out
    return res
def render(fn):
    s,back,pl=fn()
    tot=back+pl;ref=np.sqrt((tot[:,int(20*SR):int(90*SR)]**2).mean());g=.17/ref
    back,pl=back*g,pl*g
    print(s.key,'rms back %.3f pl %.3f peak %.2f'%(np.sqrt((back**2).mean()),np.sqrt((pl**2).mean()),np.abs(back+pl).max()))
    soft=lambda x:np.where(np.abs(x)<.5,x,np.sign(x)*(.5+.42*np.tanh((np.abs(x)-.5)/.42)))
    mix=back+pl;lim=soft(mix);gr=np.where(np.abs(mix)>1e-4,lim/np.where(np.abs(mix)>1e-4,mix,1),1)
    for name,x in(() if os.environ.get('CHARTS') else (('back',back*gr),('lead',pl*gr))):
        x=np.clip(x,-.97,.97);x[:,:int(.45*SR)]=0
        i=int(CLICK*SR);x[:,i:i+24]=.9
        wavfile.write(HERE+f'build/{s.key}_{name}.wav',SR,(x.T*32767).astype(np.int16))
        subprocess.run(['ffmpeg','-y','-loglevel','error','-i',HERE+f'build/{s.key}_{name}.wav','-b:a',os.environ.get('RATE') or ('112k' if name=='lead' else '128k'),HERE+f'../audio/{s.key}-{name}.mp3'],check=True)
    c=chart(s);dur=s.bars*16*s.st
    for d,v in c.items(): print(' ',d,len(v),'%.2f/s'%(len(v)/dur),'lanes',np.bincount([x[1] for x in v]),'holds',sum(x[2]>0 for x in v),'min gap %.3f'%min([b[0]-a[0] for a,b in zip(v,v[1:]) if b[0]>a[0]]))
    return (dict(key=s.key,title=s.title,style=s.style,bpm=s.bpm,length=round(dur+2.5,2),end=round(dur,3),charts=c,lyrics=s.lyr))

if __name__=='__main__':
    json.dump([render(f) for f in(synthwave,rock,lofi)],open(HERE+'build/c1.json' if os.environ.get('CHARTS') else HERE+'build/m1.json','w'))
