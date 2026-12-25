"""Thirty more songs, arranged from short written parts. usage: songs5.py [keys...]   (writes ../audio and build/m5.json)
Melodies are written as scale steps above the root of whatever chord is sounding (0 root, 2 third, 4 fifth, 7 octave), so a phrase
follows its chords. '%' repeats bar one, '%2' bar two. Bass and backing are 16-character bars: r 3 5 7 8 = chord notes, a = lead-in
to the next root, x = whole chord, digits = arpeggio, - = hold. Songs with a fast swing are written at half their speed."""
import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/';os.makedirs(HERE+'build',exist_ok=True)
from songs4 import *
import re
PC=dict(C=0,D=2,E=4,F=5,G=7,A=9,B=11)
Q={'':(0,4,7),'m':(0,3,7),'7':(0,4,7,10),'m7':(0,3,7,10),'M7':(0,4,7,11),'6':(0,4,7,9),'m6':(0,3,7,9),'9':(0,4,10,14),'m9':(0,3,10,14),'M9':(0,4,11,14),'d':(0,3,6),'d7':(0,3,6,9),'m7b5':(0,3,6,10),'s':(0,5,7),'5':(0,7),'+':(0,4,8)}
SC=dict(maj=(0,2,4,5,7,9,11),min=(0,2,3,5,7,8,10),dor=(0,2,3,5,7,9,10),mix=(0,2,4,5,7,9,10),harm=(0,2,3,5,7,8,11),phr=(0,1,3,5,7,8,10))
def chord(c):
    r,a,q=re.match(r'([A-G])([#b]?)(.*)',c).groups();return (PC[r]+(a=='#')-(a=='b'))%12,Q[q]
def scale(tonic,mode,c):                                         # the song's scale, bent to fit the chord
    r,iv=chord(c);S_={(tonic+i)%12 for i in SC[mode]}
    for i in iv:
        p=(r+i)%12
        if p not in S_:S_-={(p+1)%12,(p-1)%12}-{(r+j)%12 for j in iv};S_.add(p)
    return sorted(((p-r)%12 for p in S_)),r
# ---------- instruments: each takes (midi note, seconds) and gives a mono sound
def T_(n):return np.arange(n)/SR
def out(x,n,L,r=.05):return x*np.clip((L+r-T_(n))/r,0,1)
def plk(q,L,seed,tau,lo,hi=None,r=.06,body=0):
    n=int((L+r)*SR);x=string(int(q),False,seed)[:n];n=len(x);t=T_(n);x=filt(x,'low',lo)
    if hi:x=filt(x,'high',hi)
    if body:x=x+body*np.sin(2*np.pi*hz(q)*t)*np.exp(-t/.3)
    return out(x*np.exp(-t/tau),n,L,min(r,n/SR/2))
def tone(q,L,H,vib=0,a=.01,r=.06,d=9,su=1,rate=5.3,bend=0):
    n=int((L+r)*SR);t=T_(n);nt=q+vib*np.sin(2*np.pi*rate*t)*np.clip((t-.12)/.25,0,1)+bend*np.exp(-t/.035);ph=2*np.pi*np.cumsum(hz(nt))/SR;f=hz(q)
    return sum(a_*np.sin(k*ph+k*.7) for k,a_ in H if k*f<16000)*env(n,a,d,su,r,L)
def reed(q,L,cut,vib=.004,a=.02,r=.06,det=.004,breath=0,form=()):
    n=int((L+r)*SR);t=T_(n);f=hz(q);x=saw(f*(1+det),n,.1,vib)+saw(f*(1-det),n,.6,vib);y=filt(x,'low',cut)
    for c,g in form:y=y+g*sosfilt(butter(1,(c*.8,c*1.25),'band',fs=SR,output='sos'),x)
    if breath:y=y+breath*filt(rng.normal(size=n),'high',2500)*(np.exp(-t/.05)+.15)
    return y*env(n,a,.5,.8,r,L)
def sq(q,L,duty=.5,vib=0,r=.012,d=.25,su=.55,cut=9000):
    n=int((L+r)*SR);f=hz(q);x=saw(f,n,0,vib)-saw(f,n,duty,vib);return filt(x,'low',cut)*env(n,.002,d,su,r,L)
def fm(q,L,ratio,ix,dec,idec,r=.1):
    n=int((min(L,dec*3)+r)*SR);t=T_(n);f=hz(q);return out(np.sin(2*np.pi*f*t+ix*np.exp(-t/idec)*np.sin(2*np.pi*f*ratio*t))*np.exp(-t/dec)*np.minimum(t/.0015,1),n,n/SR-r,r)
def pick(L,g=.25):
    n=int((L+.05)*SR);return g*filt(rng.normal(size=n),'high',1800)*np.exp(-T_(n)/.005)
def mixn(*x):
    n=max(map(len,x));y=np.zeros(n)
    for v in x:y[:len(v)]+=v
    return y
INS=dict(
  nylon=lambda q,L:plk(q,L+.15,7,.9,3200,r=.1,body=.35)*1.2,
  steelg=lambda q,L:mixn(plk(q,L+.1,8,1.1,7500,90),pick(.02,.1))*1.1,
  twang=lambda q,L:np.tanh(1.8*mixn(plk(q,L+.08,3,1.2,5200,220),pick(.02,.2))),
  trem=lambda q,L:(lambda x:x*(1+.55*np.sin(2*np.pi*6.4*T_(len(x)))))(plk(q,L+.35,4,1.8,4200,130,r=.2))*1.3,
  banjo=lambda q,L:mixn(plk(q,L+.1,9,.24,8000,300),fm(q,.12,2,1.2,.08,.03)*.4)*1.7,
  mando=lambda q,L:mixn(plk(q,L+.06,11,.35,9000,260),plk(q+.0,L+.06,12,.35,9000,260))*1.1,
  koto=lambda q,L:mixn(plk(q,L+.35,13,.55,6500,180,r=.2),tone(q,.25,((1,.5),(2,.3)),bend=.7,a=.001,d=.12,su=0))*1.25,
  harpsi=lambda q,L:mixn(plk(q,L+.05,14,.9,12000,250),plk(q+12,L+.05,15,.6,12000,500)*.6)*1.05,
  pizz=lambda q,L:mixn(plk(q,.3,16,.12,2600,r=.05,body=.8),plk(q,.3,17,.10,3400)*.5)*1.5,
  harp=lambda q,L:plk(q,L+.7,18,1.0,4200,r=.4,body=.5),
  clav=lambda q,L:np.tanh(3*plk(q,L*.85,2,.8,6000,380,r=.02))*.75,
  fiddle=lambda q,L:reed(q,L,5200,.0055,.035,.07,.002,form=((520,1.6),(1300,1.1),(2900,1.3)))*.34,
  strs=lambda q,L:reed(q,L,2600,.003,.09,.28,.005,form=((700,.6),))*.36,
  stac=lambda q,L:reed(q,min(L,.16),4200,0,.008,.09,.004)*.42,
  acc=lambda q,L:mixn(sq(q,L,.32,0,.05,1,.95,5200)*.4,reed(q,L,4600,0,.02,.05,.006)*.24,sq(q+12,L,.3,0,.05,1,.9,5200)*.10),
  harm=lambda q,L:reed(q,L,4200,.008,.03,.06,.002,.05,((900,1.4),(2100,1.0)))*.34,
  sax=lambda q,L:np.tanh(1.3*reed(q,L,2600,.006,.025,.07,.0015,.10,((650,1.8),(1500,1.2))))*.55,
  clar=lambda q,L:tone(q,L,((1,1),(2,.06),(3,.55),(4,.05),(5,.3),(7,.16),(9,.08)),.10,.02)*.62,
  flute=lambda q,L:mixn(tone(q,L,((1,1),(2,.32),(3,.10),(4,.04)),.16,.035),.05*filt(rng.normal(size=int((L+.04)*SR)),'high',2500)*env(int((L+.04)*SR),.01,.08,.35,.04,L))*.72,
  whistle=lambda q,L:tone(q,L,((1,1),(2,.18),(3,.14)),.30,.012,.09,bend=-1.2)*.6,
  tpt=lambda q,L:reed(q,L,6200,.005,.014,.05,.0012,.03,((1200,1.3),(2400,.9)))*.36,
  brass=lambda q,L:mixn(reed(q,L,2600,.002,.03,.1,.005),reed(q-12,L,1800,.002,.03,.1,.004)*.8)*.34,
  choir=lambda q,L:reed(q,L,900,.004,.10,.30,.006,form=((720,2.2),(1150,1.5),(2800,.5)))*.36,
  organ=lambda q,L:tone(q,L,((.5,.5),(1,1),(1.5,.45),(2,.6),(3,.25),(4,.35),(6,.12),(8,.12)),.05,.006,.03,rate=6.4)*.36,
  pipe=lambda q,L:tone(q,L,((.5,.6),(1,1),(2,.8),(3,.3),(4,.5),(6,.25),(8,.3)),0,.02,.18)*.34,
  ep=lambda q,L:mixn(fm(q,L+.2,1,1.1,1.1,.5),fm(q,L,14,.35,.25,.06)*.18)*.72,
  vibes=lambda q,L:(lambda x:x*(1+.22*np.sin(2*np.pi*5*T_(len(x)))))(mixn(fm(q,1.8,4,.35,.8,.05,.3),fm(q,.2,10,.4,.05,.02)*.2))*.85,
  marim=lambda q,L:mixn(fm(q,.6,4,.7,.20,.03),fm(q,.1,9.2,.6,.03,.01)*.3)*1.05,
  kalim=lambda q,L:mixn(fm(q,1.,5.4,.6,.34,.03),fm(q,.5,2,.2,.2,.1)*.2)*.95,
  bells=lambda q,L:mixn(fm(q,1.4,3.5,.9,.45,.09),fm(q+12,.8,2.76,.4,.2,.05)*.25)*.72,
  chip=lambda q,L:sq(q,L*.92,.5,.004)*.42,
  chip2=lambda q,L:sq(q,L*.92,.25,.006,d=.4,su=.7)*.46,
  chipa=lambda q,L:sq(q,min(L,.09),.125,0,d=.05,su=.3)*.42,
  lead=lambda q,L:mixn(reed(q,L,7500,.004,.006,.10,.0035),reed(q+12,L,6500,.004,.006,.10,.005)*.35)*.34,
  stab=lambda q,L:mixn(reed(q,min(L,.2),5200,0,.004,.12,.008),reed(q+.09,min(L,.2),5200,0,.004,.12,.011))*.24,
  soft=lambda q,L:reed(q,L,1500,.002,.05,.2,.006)*.4,
  gfunk=lambda q,L:mixn(tone(q,L,((1,1),(2,.12)),.22,.01,.08,bend=-2),reed(q,L,2600,.005,.02,.08,.001)*.12)*.62,
  fuzz=lambda q,L:np.tanh(4*reed(q,L,3500,.006,.006,.06,.001))*.36,
  pan=lambda q,L:mixn(fm(q,1.,2,.9,.33,.12),fm(q,.4,3.01,.5,.12,.05)*.35)*.85,
  ukel=lambda q,L:plk(q,min(L,1)+.05,6,.38,5200,150,body=.35)*1.1,
  slide=lambda q,L:tone(q,L,((1,1),(2,.55),(3,.4),(4,.2),(5,.12),(6,.08)),.24,.004,.2,1.6,.35,bend=-1.4)*.55)
CACHE={}
def ins(name,q,L):
    k=(name,q,round(L,3),int(rng.integers(3)) if name in('fiddle','sax') else 0)
    if k not in CACHE:CACHE[k]=INS[name](q,L)
    return CACHE[k]
# ---------- bass sounds
def bass(s,kind,p,q,d):
    L=d*s.st
    if kind=='sub':return subbass(s,p,q,d*.95,.42,1.6)
    if kind=='808':
        n=int((L+.1)*SR);t=T_(n);ph=2*np.pi*np.cumsum(hz(q)*(1+1.2*np.exp(-t/.012)))/SR;return s.add('bass',p,np.tanh(2.4*np.sin(ph))*np.exp(-t/.9)*env(n,.002,9,1,.08,L),.5)
    if kind=='up':
        x=mixn(plk(q+12,min(L,.9)+.05,19,.5,1500)*.5,tone(q,min(L,.8),((1,1),(2,.5),(3,.18)),.0,.004,.08,.35,.25));return s.add('bass',p,x,.62)
    if kind=='pick':return s.add('bass',p,np.tanh(1.8*mixn(plk(q+12,L*.95,20,1.,2600)*.6,tone(q,L*.9,((1,.8),(2,.35)),0,.003,.04,.8,.5))),.5)
    if kind=='slap':return s.add('bass',p,np.tanh(2*mixn(plk(q+12,L*.8,21,.7,4200)*.7,tone(q,L*.8,((1,.8),(2,.3)),0,.002,.03,.3,.4),pick(.02,.3))),.48)
    if kind=='dub':return dub(s,p,q,d,.52)
    if kind=='log':return logdrum(s,p,q,d,.58)
    if kind=='tri':
        n=int((L+.01)*SR);x=2*np.abs(2*((hz(q+12)*T_(n))%1)-1)-1;return s.add('bass',p,np.round(x*8)/8*env(n,.002,9,1,.01,L*.92),.42)
    if kind=='acid':
        n=int((L+.03)*SR);t=T_(n);x=saw(hz(q+12),n);return s.add('bass',p,np.tanh(1.6*(filt(x,'low',420)+filt(x,'low',2600)*np.exp(-t/.06)))*env(n,.002,.3,.7,.02,L*.9)+np.sin(2*np.pi*hz(q)*t)*.5*env(n,.003,.3,.7,.02,L*.9),.36)
    if kind=='wob':
        n=int((L+.03)*SR);t=T_(n);rate=WR[int(p)%len(WR)]/(s.st*4);x=saw(hz(q+12),n,.1)+saw(hz(q+12)*1.007,n,.6)+.8*saw(hz(q+24)*.996,n,.3);w=(.5-.5*np.cos(2*np.pi*rate*t))**1.4
        y=filt(x,'low',260)*(1-w)+(filt(x,'low',2600)+.8*sosfilt(butter(1,(700,1500),'band',fs=SR,output='sos'),x))*w;return s.add('bass',p,np.tanh(1.7*y)*env(n,.003,9,1,.03,L)*.62+np.sin(2*np.pi*hz(q)*t)*.55*env(n,.003,9,1,.03,L),.46)
    if kind=='cello':return s.add('bass',p,mixn(reed(q+12,L,1400,.002,.03,.12,.004)*.3,tone(q,L,((1,.6),(2,.4)),0,.02,.1)),.42)
WR=[1,2,3,2,4,1,3,2]
# ---------- hand percussion: name -> (sound, level, pan, counts as a beat to tap)
def nz(dec,f,k='high',n=.3):n=int(n*SR);return filt(rng.normal(size=n),k,f)*np.exp(-T_(n)/dec)
def ring(fs,dec,n=.3):n=int(n*SR);t=T_(n);return sum(np.sin(2*np.pi*f*t) for f in fs)*np.exp(-t/dec)
def clap():
    n=int(.35*SR);t=T_(n);e=sum((t>=o)*np.exp(-np.clip(t-o,0,1)/(.006 if o<.03 else .09)) for o in(0,.011,.022,.033));return sosfilt(butter(1,(900,4200),'band',fs=SR,output='sos'),rng.normal(size=n))*e*2
PERC=dict(
  clap=(clap(),.42,0,1),snap=(ring((2100,3300),.012)+nz(.02,2000),.24,.1,1),clave=(ring((2480,),.035),.24,.35,0),cow=(ring((562,845),.07)+.3*ring((1690,),.03),.15,.3,0),tamb=(nz(.05,7000)+.3*ring((8200,9400),.05),.12,-.3,0),
  shk=(nz(.022,5200)*np.minimum(T_(int(.3*SR))/.012,1),.15,-.4,0),guira=(nz(.05,4200)*(.6+.4*np.sign(np.sin(2*np.pi*95*T_(int(.3*SR))))),.15,.4,0),guil=(nz(.012,4200),.12,.4,0),
  clo=(drum1(150,.16),.55,-.25,1),chi=(drum1(300,.07,.5),.42,.3,1),cmid=(drum1(205,.13),.42,.1,0),tim=(drum1(420,.09,.3)+.3*ring((910,1330),.05,.4),.34,.35,1),timl=(drum1(290,.13,.2),.36,-.35,1),
  rim=(ring((1650,),.012)+.5*nz(.01,1500),.40,.1,1),brush=(nz(.09,2600),.10,-.15,0),brs=(nz(.05,1800),.26,-.1,1),ride=(ring((3120,4480,5230,6890),.35,1.2)*.25+nz(.02,6000,n=1.2)*.6,.11,.35,0),
  taiko=(np.tanh(1.8*(lambda t:np.sin(2*np.pi*np.cumsum(62+60*np.exp(-t/.03))/SR)*np.exp(-t/.33))(T_(int(1.2*SR))))+.2*nz(.03,300,'low',1.2)*3,.85,0,1),tk2=(tom(120)*np.exp(-T_(int(.5*SR))/.3),.42,.4,1),
  sleigh=(nz(.06,6500)+.4*ring((7100,8300,9600),.09),.08,.3,0),wood=(ring((880,1430),.03),.28,-.35,1),surdo=(ring((58,),.22,.8),.62,-.1,1),snr=(snare(200,.05,1800,.8)*1.,.34,0,1),crs=(crash(),.16,-.2,0))
def timp(s,p,q,g=.5):
    n=int(1.6*SR);t=T_(n);f=hz(q);s.add('dr',p,(sum(a*np.sin(2*np.pi*f*k*t)*np.exp(-t/d) for k,a,d in((1,1,.5),(1.5,.5,.3),(1.99,.35,.22),(2.44,.2,.14)))+.2*filt(rng.normal(size=n),'low',900)*np.exp(-t/.02))*np.minimum(t/.002,1),g);s.hits.append((p,0,1))
KITS=dict(ac=lambda:kit(kick(50,150,.13,.6),snare(195,.14,1100,.9),hat(.03,7000),hat(.14,6200),(.95,.62,.16,.15,.18),.35),rock=lambda:kit(kick(52,190,.13,.95),snare(205,.16,1100,1.),hat(.035,6500),hat(.16,5500),(1.,.8,.19,.17,.26),.4),
  soft=lambda:kit(kick(52,80,.13,.2),nz(.09,1800,n=.5)*.5+.3*snare(180,.08,1500,.4),hat(.03,7800),hat(.16,7200),(.6,.42,.13,.10,.14),.3),e9=lambda:kit(kick(47,190,.18,.7),mixn(snare(200,.12,1300,.8),clap()*.6),hat(.024,8200),hat(.13,7500),(1.05,.55,.16,.19,.17),.4),
  trap=lambda:kit(kick(44,200,.22,.7),mixn(snare(210,.12,1500,.8),clap()*.8),hat(.018,8500),hat(.10,8000),(1.05,.62,.14,.14,.16),.35),chip=lambda:kit(np.round(kick(50,320,.09,.2)*6)/6,np.round(snare(240,.08,900,1.)*5)/5,hat(.014,6000),hat(.06,6000),(.85,.5,.15,.14,.14),.1),
  metal=lambda:kit(kick(56,220,.08,1.4),snare(215,.13,1200,1.1),hat(.03,6800),hat(.15,5600),(.95,.85,.18,.17,.28),.4),isle=islandkit,lo=lambda:kit(filt(kick(52,120,.16,.5),'low',4000),filt(snare(190,.13,900,1.),'low',7500),hat(.026,7000),hat(.1,6500),(1.1,.75,.17,.15,.13),.3))
STR=('steelg','nylon','ukel','mando','twang')
def pats(t):return dict(x.split(' ',1) for x in t.split(';') if x) if t else {}
def compose(key,title,style,bpm,tonic,mode,form,prog,mel,drum,bs,comp,kit_='ac',bk='pick',swing=0,duck_=.3,wet=.2,dl=3,leadg=1.,fill='k x...x...x.......;s ....x...x.x.xoxx;a ........xx......;b ..........xx....',lift=0,end=None,room=.9,fx=1,mixg=(.62,.75,.9)):
    S_=form.split();s=Song(key,title,style,bpm,4*len(S_),swing);K=KITS[kit_]();DR=[pats(x) for x in drum];last=72;hold={}
    lv=[int(x.split(':')[2]) for x in S_]
    def leadnote(iname,p,d,q,g=1):
        L=d*s.st*.97
        if iname in('dlead','dlow'):
            n=int((L+.05)*SR);t=T_(n);f=hz(q)*(1+.007*np.sin(2*np.pi*5.8*t)*np.clip((t-.2)/.2,0,1));ph=np.cumsum(f)/SR;s.add('ld',p,(sum(np.sin(2*np.pi*k*ph+.4*k)/k**.9*np.exp(-t*.35*k) for k in range(1,11))+.5*filt(rng.normal(size=n),'high',1500)*np.exp(-t/.006))*env(n,.002,1.5,.6,.05,L*.98),.55*g);return
        s.add('pl',p,ins(iname,q,L),.42*g*leadg)
    for i,sec in enumerate(S_):
        mk,iname,en,pk=(sec.split(':')+['a'])[:4];en=int(en);b0=i*4;up=lift if lift and i>=len(S_)-lift_n(S_) else 0;P=prog[pk].split();hot=en>=2;bars=mel[mk].split('|');bars=[bars[int(x[1:] or 1)-1] if x[0]=='%' else x for x in(y.strip() for y in bars)]
        nx=S_[i+1].split(':') if i+1<len(S_) else None;ne=int(nx[2]) if nx else 0
        def at(b,st):c=P[b%len(P)].split(',');return c[min(len(c)-1,int(st*len(c)/16))]
        center=(76 if '+' in iname else 72);names=iname.replace('+','').split('&')
        for j in range(4):
            p=0;b=b0+j;anc=None
            for tok in bars[j%len(bars)].split():
                a,d=tok.split(':');d=int(d)
                if a!='r':
                    c=at(j,p);sc,r=scale((tonic+0)%12,mode,c);acc=a.count('#')-a.count('b');k=int(a.strip('#b'));iv=sc[k%len(sc)]+12*(k//len(sc))+acc
                    if anc is None or anc[0]!=c:o=min((o for o in range(3,8) if center-10<=r+12*o+min(iv,7) and r+12*o+iv<=center+15),key=lambda o:abs(r+12*o+iv-last),default=5);anc=(c,r+12*o)
                    q=anc[1]+iv+up
                    while q>91:q-=12
                    s.ev.append(dict(p=b*16+p,d=d,n=q,hot=1 if hot else 0));last=q-up
                    for w,nm in enumerate(names):leadnote(nm,b*16+p,d,q-(12 if w and nm not in('bells','flute','chipa') else 0),1 if not w else .55)
                p+=d
            assert p==16,(key,mk,j,p)
            # backing
            for nm,pat,cen,g,lo,hi in comp:
                if not lo<=en<=hi:continue
                pat=pat.split('/')[j%len(pat.split('/'))];q0=0
                while q0<16:
                    ch_=pat[q0]
                    if ch_ in '.-':q0+=1;continue
                    e=q0+1
                    while e<16 and pat[e]=='-':e+=1
                    d=e-q0;c=at(j,q0);r,iv=chord(c);V=sorted({(lambda q:q+12*round((cen-q)/12))(r+x) for x in iv})
                    if ch_ in 'xo':
                        g_=g*(1 if ch_=='x' else .6);dn=q0%4<2
                        if nm=='dist':
                            for side,sd in enumerate((2,3)):
                                for q in(r+36+(12 if r+36<cen-12 else 0)+z for z in(0,7,12)):
                                    y=string(q+up,ch_=='o',sd);n=min(len(y),int((d*s.st+.02)*SR));y=y[:n].copy();rr=min(n,int(.018*SR));y[-rr:]*=np.linspace(1,0,rr);bb=s.b('rg');z=int(round((PRE+s.T(b*16+q0))*SR));bb[side,z:z+n]+=y*g_
                        else:
                            if nm in STR and len(V)==3:V=V+[V[0]+12]
                            for z,q in enumerate(V if dn else V[::-1]):
                                x=ins(nm,q+up,d*s.st*.95);off=int(z*.008*SR) if nm in STR else 0;s.add('pad' if nm in('strs','choir','soft','pipe') else 'ch',b*16+q0,np.concatenate([np.zeros(off),x]) if off else x,g_/len(V)**.5,(z-len(V)/2)*.16)
                    else:
                        z=int(ch_);q=V[z%len(V)]+12*(z//len(V));s.add('ch',b*16+q0,ins(nm,q+up,d*s.st*.95),g,.3 if z%2 else -.3)
                    q0=e
            # bass
            bp=bs[min(en,len(bs)-1)]
            if bp:
                bp=bp.split('/')[j%len(bp.split('/'))];q0=0
                while q0<16:
                    ch_=bp[q0]
                    if ch_ in '.-':q0+=1;continue
                    e=q0+1
                    while e<16 and bp[e]=='-':e+=1
                    c=at(j,q0);r,iv=chord(c);r=r+24 if r>=4 else r+36
                    if ch_=='a':r2=chord(at((j+1)%4,0) if q0>=8 else at(j,8))[0];r2=r2+24 if r2>=4 else r2+36;q=r2-1
                    else:q=r+{'r':0,'3':iv[1] if len(iv)>2 else 7,'5':iv[2] if len(iv)==3 else 7,'7':iv[3]%12 if len(iv)>3 else 9,'8':12}[ch_]
                    bass(s,bk,b*16+q0,q+up,e-q0);q0=e
            # drums
            X=dict(DR[min(en,len(DR)-1)]);lastbar=j==3
            if lastbar and nx and (ne!=en or i%2) and X and fill:
                F_=pats(fill)
                for k in('k','s','h','o'):
                    if k in X:X[k]=X[k].replace(' ','')[:4]+'............'
                X.update(F_)
                if ne>en and fx:riser(s,b)
            for k,pt in X.items():
                pt=pt.replace(' ','').split('/')[j%len(pt.replace(' ','').split('/'))]
                if k in PERC:
                    x,g,pn_,ht=PERC[k]
                    for z,c in enumerate(pt):
                        if c!='.':
                            v={'x':1,'o':.6,'-':.35}[c];s.add('dr',b*16+z,x,g*v,pn_)
                            if ht:s.hits.append((b*16+z,1 if k not in('taiko','clo','surdo') else 0,v))
                elif k=='timp':
                    for z,c in enumerate(pt):
                        if c!='.':r=chord(at(j,z))[0];timp(s,b*16+z,36+(r+7*(c=='5'))%12+up,.5 if c!='o' else .3)
                else:s.drums(b,{k:pt},K)
        if hot and (i==0 or lv[i-1]<2 or i%2==0) and fill:
            s.add('dr',b0*16,PERC['crs'][0],.17,-.2);s.crash.append(b0*16)
            if fx:boom(s,b0,.4)
    e=s.bars*16;pk=S_[-1].split(':');P=prog[(pk+['a'])[3]].split();c=(end or P[0]).split(',')[0];r,iv=chord(c);up=lift;nm=pk[1].replace('+','').split('&')[0];q=r+72+up;q=q-12 if q>79 else q
    leadnote(nm,e,14,q);s.ev.append(dict(p=e,d=12,n=q,hot=1));bass(s,bk,e,(r+24 if r>=4 else r+36)+up,12)
    for c_ in comp:
        if c_[0] not in('dist',) and c_[4]<=2<=c_[5]:
            for x in iv:s.add('ch',e,ins(c_[0],r+x+(60 if r<6 else 48)+up,12*s.st),c_[3]*.6)
            break
    s.add('dr',e,PERC['crs'][0],.16,-.2);s.drums(s.bars,dict(k='x'),K)
    if any(c_[0]=='dist' for c_ in comp):
        for sd in(2,3):
            for z in(0,7,12):y=string(r+36+z+up,False,sd);n=min(len(y),int(14*s.st*SR));i0=int((PRE+s.T(e))*SR);s.b('rg')[sd-2,i0:i0+n]+=y[:n]*np.linspace(1,0,n)**.5
    B=s.bus;Z=np.zeros((2,s.n));g=lambda k:B.get(k,Z);a,b_,c_=mixg;ch=g('ch');pad=g('pad')
    back=g('dr')*a+duck(s,g('bass'),duck_,.09)*b_+duck(s,ch,duck_*.7,.1)*c_+duck(s,pad,duck_*1.2,.14)*.85+reverb(g('rv'),room)*.4+duck(s,reverb(ch+pad,1.2+room),duck_,.14)*.22+g('fx')*.8
    if 'rg' in B:back=back+np.array([amp(B['rg'][c],3.2) for c in(0,1)])*.19
    pl=polish(s,g('pl'),wet,dl,.32)
    if 'ld' in B:
        l=np.array([amp(B['ld'][c],2.4,200,5400) for c in(0,1)]);pl=pl+(l+delay(l,s.st*3,.28,3)*.5+reverb(l,1.3)*.22)*.42
    return s,back*np.clip((s.n-np.arange(s.n))/(2.2*SR),0,1),pl
def lift_n(S_):return 3 if len(S_)<14 else 4
# ================================================================ the songs
SONGS={}
def song(key,*a,**k):SONGS[key]=lambda:compose(key,*a,**k)
# ---------- Country
song('diesel','Dust and Diesel','Outlaw country',116,9,'mix','a:twang:0 a:twang:1 a:twang:1 b:slide&fiddle:2:b c:twang:1 a:twang:1 b:slide&fiddle:2:b d:fiddle:2 a:harm:0 c:twang:1:b b:slide&fiddle:2:b b:slide&fiddle:2:b d:twang:2',
  dict(a='A A D A',b='D A E7 A'),dict(a='0:2 0:1 1:1 2b:1 2:1 4:2 7:2 5:2 4:2 2:2|0:2 0:1 1:1 2:2 4:2 5:4 4:4|0:1 2:1 4:2 5:2 4:2 2:2 4:2 r:4|7:2 6:1 5:1 4:2 2:2 1:1 2:1 0:2 r:4',
   b='4:4 7:2 9:2 7:4 4:4|2:3 4:3 7:2 4:4 r:4|6:4 4:2 6:2 8:2 6:2 4:4|7:6 4:2 2:4 0:4',c='0:2 2:2 4:2 5:2 4:2 2:2 0:4|%|4:1 5:1 7:2 4:2 2:2 4:2 2:2 0:4|0:2 2:2 1:2 -1:2 0:8'.replace('-1','6'),
   d='4:1 5:1 7:1 5:1 4:2 2:2 4:1 5:1 7:1 5:1 4:4|2:1 4:1 5:1 4:1 7:2 5:2 4:2 2:2 0:4|7:1 9:1 7:1 5:1 4:2 5:2 7:2 9:2 7:4|9:2 7:2 5:2 4:2 2:1 1:1 0:2 r:4'),
  ['h x.x.x.x.x.x.x.x.','k x.....x.x.......;s ....x..-....x..-;h x.x.x.x.x.x.x.x.','k x...x...x...x...;s ..x...x...x...x.;h x.x.x.x.x.x.x.x.;tamb ....x.......x...'],['','r---5---r---5-a-','r-r-5-5-r-r-5-a-'],
  [('steelg','x--ox-x-x--ox-xo',57,.30,0,3),('twang','..x...x...x...x.',62,.16,2,3),('organ','x---------------',64,.10,2,3)],'rock',lift=2)
song('porch','Porchlight','Country ballad',78,0,'maj','a:slide:0 a:slide:1 b:slide:1:b c:slide&strs:2:c a:harm:1 b:slide:1:b c:slide&strs:2:c d:fiddle:0:b c:slide&strs:2:c c:slide&fiddle:2:c',
  dict(a='C F C G',b='Am F C G',c='F G Em,Am F,G'),dict(a='4:3 5:1 7:4 r:2 4:2 2:4|2:3 4:1 7:4 5:2 4:2 2:4|4:2 5:2 7:2 9:2 7:4 4:4|2:2 1:2 0:4 r:2 2:2 4:4',b='2:2 4:2 7:4 4:2 2:2 4:4|4:2 5:2 7:4 5:2 4:2 2:4|%|2:2 4:2 6:2 4:2 2:4 0:4',
   c='4:2 5:2 7:4 9:4 7:4|4:2 5:2 7:4 9:2 7:2 4:4|7:4 4:2 2:2 7:4 4:2 2:2|2:4 4:4 7:2 4:2 2:2 1:2',d='4:1 5:1 7:2 5:1 4:1 2:2 4:4 r:4|2:1 4:1 7:2 5:1 4:1 2:2 4:4 r:4|%|2:2 4:2 5:2 6:2 7:4 r:4'),
  ['shk x...o...x...o...','k x......x..x.....;rim ....x.......x...;h x-x-x-x-x-x-x-x-','k x......xx.x.....;s ....x.......x...;h x-x-x-x-x-x-x-x-;tamb ....x.......x...'],['r---------------','r-----r-5-----a-','r-----r-5---r-a-'],
  [('steelg','x---x-xox-x-x-xo',57,.32,0,3),('ep','x-------x-------',62,.22,1,3),('strs','x---------------',64,.24,2,3)],'soft','pick',wet=.3)
song('memphis','Long Way to Memphis','Train beat bluegrass',108,7,'maj','a:banjo:0 a:banjo:1 b:fiddle:1:b a:banjo:1 c:fiddle&mando:2:c b:fiddle:2:b d:mando:1 a:banjo:1 c:fiddle&mando:2:c b:fiddle:2:b d:harm:0:c a:banjo:2 c:fiddle&mando:2:c',
  dict(a='G G C G',b='Em C G D',c='C G D7 G'),dict(a='0:1 2:1 4:1 7:1 4:1 2:1 4:2 5:1 4:1 2:1 1:1 0:2 2:2|0:1 2:1 4:1 7:1 9:2 7:2 4:4 r:2 4:2|%|0:1 1:1 2:1 4:1 2:2 1:2 0:4 r:4',b='7:2 5:1 4:1 2:2 4:2 7:2 9:2 7:4|4:2 5:1 7:1 9:2 7:2 4:2 5:2 4:4|%|6:2 5:1 4:1 2:2 4:2 6:2 8:2 6:4',
   c='7:3 9:1 7:2 4:2 7:2 9:2 11:4|9:3 7:1 4:2 2:2 4:2 7:2 4:4|6:3 8:1 6:2 4:2 6:2 8:2 6:4|7:2 9:1 7:1 4:2 2:2 0:8',d='0:1 0:1 2:1 4:1 5:2 4:2 2:1 2:1 4:1 5:1 7:4|%|4:1 5:1 7:1 5:1 4:2 2:2 4:2 2:2 0:4|0:2 2:2 4:2 7:2 4:4 r:4'),
  ['k x...x...x...x...','k x...x...x...x...;brs x-ox-ox-x-ox-oxo','k x...x...x...x...;snr x-ox-ox-x-ox-oxo;s ....x.......x...;tamb ..x...x...x...x.'],['r---5---r---5---','r---5---r---5-a-','r-5-r-5-r-5-r-a-'],
  [('steelg','..x...x...x...x.',60,.34,0,3),('banjo','0121012101210121',62,.13,1,3),('mando','..x...x...x...x.',67,.20,2,3)],'soft','up',lift=2,wet=.16)
song('motel','Paper Moon Motel','Desert noir',92,2,'harm','a:trem:0 a:trem:1 b:trem&tpt:2:b a:trem:1 c:tpt:1:c b:trem&tpt:2:b d:whistle:0 a:trem:1 c:tpt:2:c b:trem&tpt:2:b a:whistle&trem:2',
  dict(a='Dm Dm Gm A7',b='Bb F Gm A',c='Dm C Bb A'),dict(a='0:2 1:1 2:1 4:4 5:2 4:2 2:4|0:2 1:1 2:1 7:4 6:2 7:2 4:4|2:2 3:1 4:1 7:2 5:2 4:4 2:4|2:2 1:2 0:2 2:2 4:8',b='4:3 5:1 7:4 9:3 7:1 4:4|2:3 4:1 7:4 9:3 7:1 4:4|4:3 5:1 7:4 9:2 7:2 5:4|7:2 6:2 4:2 2:2 4:8',c='7:1 7:1 7:2 4:2 7:2 9:4 7:4|%|7:1 7:1 7:2 4:2 7:2 9:2 7:2 4:4|2:2 4:2 7:4 r:2 4:2 2:4',d='4:6 5:2 4:4 r:4|2:6 4:2 7:4 r:4|4:4 7:4 5:4 4:4|2:4 4:4 2:8'),
  ['shk x.o.x.o.x.o.x.o.','k x.....x.x.......;rim ....x..x....x...;shk x.oox.oox.oox.oo','k x..x..x.x..x....;s ....x..-....x...;shk x.oox.oox.oox.oo;cow x...x...x...x...'],['r-------5-------','r-----5-r---5-a-','r--r--5-r---5-a-'],
  [('nylon','x--ox-xxx--ox-xx',58,.30,0,3),('strs','x---------------',62,.26,2,3),('nylon','0.1.2.3.2.1.2.1.',65,.14,1,2)],'soft','up',wet=.34)
# ---------- Jazz and blues
song('second','Second Line Strut','New Orleans brass',98,10,'mix','a:tpt:1 a:tpt:1 b:tpt&brass:2:b c:clar:1 a:tpt:1 b:tpt&brass:2:b d:clar:0:b d:tpt:1 b:tpt&brass:2:b c:clar&tpt:2 a:tpt&brass:2 b:tpt&brass:2:b',
  dict(a='Bb7 Bb7 Eb7 Bb7',b='Eb7 Bb7 F7 Bb7'),dict(a='0:2 2:1 4:1 r:1 5:1 4:2 7:3 5:1 4:2 2:2|0:2 2:1 4:1 r:1 5:1 4:2 2b:2 2:2 0:4|%|7:2 6:1 5:1 4:2 2:2 0:4 r:4',b='7:3 7:1 r:2 5:2 7:2 8:2 7:4|4:3 4:1 r:2 2:2 4:2 5:2 4:4|6:3 6:1 r:2 4:2 6:2 8:2 6:4|7:1 6:1 5:1 4:1 2b:2 2:2 0:8',
   c='4:1 5:1 7:1 9:1 7:2 5:2 4:1 5:1 7:1 5:1 4:4|2:1 4:1 5:1 7:1 5:2 4:2 2:1 1:1 2:1 1:1 0:4|%|7:1 6:1 5:1 4:1 2:1 1:1 0:2 r:2 4:2 7:4',d='0:3 0:1 2:2 4:2 r:2 4:2 5:4|%|4:3 4:1 6:2 8:2 r:2 6:2 4:4|7:2 5:2 4:2 2:2 0:8'),
  ['surdo x.......x..x....;tamb ..x...x...x...x.','k x..x....x..x..x.;snr x-ox--x-o-x-x-ox;cow x..x..x...x.x...','k x..x..x.x..x..x.;snr x-ox--x-o-x-x-ox;s ....x.......x.x.;cow x..x..x...x.x...;tamb ..x...x...x...x.'],['r---5---r---5---','r--5--8-r--5--a-','r--5--87r--5--a-'],
  [('brass','..x..x....x..x..',62,.24,1,3),('banjo','x...x...x...x...',62,.24,0,3),('organ','x-------x-------',62,.10,2,3)],'soft','cello',.22,lift=2)
song('lantern','Blue Lantern','Slow blues',74,4,'mix','a:fuzz:0 a:fuzz:1 b:fuzz:1:b c:fuzz:2:c d:organ:1 a:harm:1 b:harm:1:b c:fuzz:2:c a:fuzz:2 c:fuzz&organ:2:c',
  dict(a='E7 A7 E7 E7',b='A7 A7 E7 E7',c='B7 A7 E7 B7'),dict(a='4:1 5:1 7:4 r:2 7:1 5:1 4:2 2b:2 0:2|4:1 5:1 7:3 5:1 4:2 2b:2 0:4 r:2|4:1 5:1 7:2 9b:2 7:2 5:1 4:1 2b:2 0:4|r:4 0:1 2b:1 2:2 4:2 2b:2 0:4',b='7:2 9b:2 7:4 5:2 4:2 2b:4|7:1 7:1 9b:2 7:2 5:2 4:4 r:4|4:2 5:2 7:4 5:1 4:1 2b:2 0:4|0:1 1:1 2b:1 2:1 4:2 5:2 7:8',c='7:1 6:1 7:1 6:1 4:2 2b:2 4:2 2b:2 0:4|%|9b:2 7:2 5:2 4:2 2b:2 0:2 r:4|0:2 2:2 4:2 6:2 7:4 r:4',d='0:2 2:1 4:1 6:2 4:2 r:4 4:2 6:2|7:2 6:1 4:1 2:4 r:4 2:2 4:2|%|2:2 1:2 0:4 4:2 6:2 7:4'),
  ['h x..xx..xx..xx..x','k x......xx......x;s ....x.......x...;h x..xx..xx..xx..x','k x..x...xx..x...x;s ....x..-....x..-;ride x..xx..xx..xx..x;h ....x.......x...'],['r-------5-------','r--r5--7r--r5-a-','r--35--78--75-a-'],
  [('organ','x--------------.',62,.26,0,3),('twang','....x.......x...',60,.26,1,3),('ep','..x..x....x..x..',64,.20,1,3)],'soft','up',.33,wet=.3,fill='k x...x...x.......;s ....x..xx..xx.xx')
song('velvet','Velvet Alley','Noir jazz',86,0,'dor','a:sax:0 a:sax:1 b:sax:1:b a:sax:1 c:vibes:1 b:sax&tpt:2:b d:tpt:0:b c:vibes:2 a:sax:1 b:sax&tpt:2:b a:sax:2',
  dict(a='Cm9 Fm7 Dm7b5 G7',b='Abm6,AbM7 Gm7 Fm7 G7'.replace('Abm6,','')),dict(a='4:3 6:1 7:6 r:2 4:2 2:2|2:3 4:1 7:4 r:2 6:2 4:4|4:2 2:2 4:2 6:2 7:2 6:2 4:4|2:3 4:1 2:2 0:2 r:8',b='7:4 6:2 4:2 2:4 4:4|4:4 6:2 4:2 2:4 r:4|2:2 4:2 6:2 7:2 9:4 7:4|6:2 4:2 2:2 1:2 0:8',c='0:1 2:1 4:1 6:1 7:2 4:2 r:2 6:2 4:4|2:1 4:1 6:1 7:1 9:2 7:2 r:2 6:2 4:4|%|6:1 4:1 2:1 1:1 0:2 2:2 4:4 r:4',d='7:8 4:4 2:4|6:8 4:4 2:4|7:6 6:2 4:8|2:4 4:4 6:8'),
  ['brush x---x---x---x---','brush x-.xx-.xx-.xx-.x;h ....x.......x...;k -.......-.......','ride x...x..xx...x..x;h ....x.......x...;k o.......o..o....;brs ....o..-....o.-.'],['r-------5-------','r---3---5---a---','r---3---5---7-a-/r---5---3---a---'],
  [('ep','x--...x-........',62,.34,0,3),('vibes','....0.1.2.3.....',70,.12,1,1),('strs','x---------------',64,.20,2,3)],'soft','up',.33,wet=.34,fill='snr ........x.oxx.ox',fx=0)
song('pepper','Hot Pepper Hop','Hot club swing',112,9,'harm','a:nylon:0 a:nylon:1 b:clar:1:b a:nylon:1 c:fiddle:2:c b:clar:2:b d:nylon:0 a:nylon&clar:2 c:fiddle:2:c b:clar&fiddle:2:b d:nylon:1 c:fiddle&clar:2:c a:nylon&fiddle:2',
  dict(a='Am6 Am6 E7 Am6',b='Dm6 Am6 E7 Am6',c='Am6,A7 Dm6 Am6,E7 Am6'),dict(a='7:1 4:1 2:1 0:1 2:1 4:1 7:2 5:1 4:1 2:2 0:4|0:1 2:1 4:1 5:1 7:2 9:2 7:2 4:2 r:4|6:1 4:1 2:1 0:1 2:1 4:1 6:2 8:2 6:2 4:4|7:1 5:1 4:1 2:1 1:1 2:1 0:2 r:8',b='7:2 5:1 4:1 5:2 7:2 9:2 7:2 5:4|4:2 2:1 1:1 2:2 4:2 7:2 4:2 2:4|6:2 4:1 2:1 4:2 6:2 8:2 6:2 4:4|7:1 7:1 9:2 7:2 4:2 7:4 r:4',
   c='7:3 7:1 5:2 4:2 6:2 4:2 2:2 0:2|2:1 4:1 5:1 7:1 5:2 4:2 2:4 r:4|7:3 7:1 5:2 4:2 6:2 4:2 2:2 1:2|0:1 1:1 2:1 4:1 7:2 4:2 7:4 r:4',d='0:2 r:2 0:1 1:1 2:2 r:2 4:2 2:4|0:2 r:2 0:1 2:1 4:2 r:2 7:2 4:4|2:2 r:2 2:1 4:1 6:2 r:2 8:2 6:4|7:2 r:2 4:2 r:2 0:8'),
  ['brush x...x...x...x...','brush x.o.x.o.x.o.x.o.;h ..x...x...x...x.','brs x.o.x.o.x.o.x.o.;h ..x...x...x...x.;k x...x...x...x...;snr ..............ox'],['r---5---r---5---','r---5---r---5-a-','r-3-5-3-r-5-7-a-'],
  [('steelg','x.o.x.o.x.o.x.o.',60,.42,0,3),('nylon','..x...x...x...x.',64,.22,1,3)],'soft','up',.2,wet=.16,lift=1,fx=0,fill='snr ........x.x.x.xx')
# ---------- Latin
song('fuego','Fuego Lento','Reggaeton',94,9,'min','a:nylon:0 a:nylon:1 b:flute:1:b c:lead&flute:2 a:nylon:1 b:flute:1:b c:lead&flute:2 d:nylon:0:b c:lead&flute:2 c:lead&flute:2:b a:nylon&lead:2',
  dict(a='Am F C G',b='Dm Am E7 Am'),dict(a='4:1 5:1 4:1 2:1 r:2 0:2 2:1 4:1 2:2 r:4|%|4:1 5:1 7:1 5:1 r:2 4:2 5:1 4:1 2:2 r:4|2:1 4:1 2:1 1:1 r:2 0:2 1:2 2:2 r:4',b='7:3 5:3 4:2 5:2 4:2 2:4|7:3 5:3 4:2 2:2 4:2 7:4|6:3 4:3 2:2 4:2 6:2 8:4|7:3 4:3 2:2 0:4 r:4',c='7:3 7:3 9:2 7:2 5:2 4:4|7:3 7:3 9:2 11:2 9:2 7:4|4:3 4:3 5:2 7:2 5:2 4:4|4:2 4:1 5:1 4:2 2:2 1:2 2:2 4:4',d='0:4 2:4 4:4 7:4|2:4 4:4 5:4 4:4|%|7:4 5:4 4:8'),
  ['shk x-o-x-o-x-o-x-o-','k x...x...x...x...;rim ...x..x....x..x.;shk x-o-x-o-x-o-x-o-','k x...x...x...x...;s ...x..x....x..x.;h x-o-x-o-x-o-x-o-;clap ............x...;tim ..............xo'],['r---------------','r-----r---r-5-a-','r--r--r-5--5--a-'],
  [('nylon','0.2.1.2.0.2.1.2.',64,.20,0,3),('soft','x---------------',62,.24,1,3),('stab','x..x..x...x..x..',67,.30,2,3)],'e9','808',duck_=.45)
song('cumbia','Marigold Cumbia','Cumbia',98,4,'harm','a:acc:0 a:acc:1 b:acc:2:b a:acc:1 c:tpt:1 b:acc&tpt:2:b d:marim:0:b a:acc:1 c:tpt:2 b:acc&tpt:2:b a:acc:2 b:acc&tpt:2:b',
  dict(a='Em B7 B7 Em',b='Am Em B7 Em'),dict(a='4:2 4:1 5:1 4:2 2:2 0:2 2:2 4:4|2:2 2:1 4:1 2:2 1:2 0:2 2:2 4:4|6:2 6:1 7:1 6:2 4:2 2:2 4:2 6:4|7:2 4:1 2:1 0:2 2:2 0:4 r:4',b='7:2 9:2 7:1 5:1 4:2 7:2 9:2 7:4|4:2 7:2 4:1 2:1 0:2 4:2 7:2 4:4|6:2 8:2 6:1 4:1 2:2 6:2 8:2 6:4|7:2 r:2 4:2 r:2 0:4 r:4',c='0:1 0:1 2:2 4:2 7:2 r:2 7:2 4:4|0:1 0:1 2:2 4:2 6:2 r:2 6:2 4:4|%|7:1 7:1 4:2 2:2 0:2 r:8',d='0:1 2:1 4:1 7:1 4:2 2:2 0:1 2:1 4:1 7:1 4:4|%|0:1 2:1 4:1 6:1 4:2 2:2 0:1 2:1 4:1 6:1 4:4|0:2 2:2 4:2 7:2 4:8'),
  ['guira x.oox.oox.oox.oo','guira x.oox.oox.oox.oo;k x.......x.......;clo ......xx......xx;chi ....x.......x...','guira x.oox.oox.oox.oo;k x.......x.......;clo ......xx......xx;chi ....x.......x...;cow x...x...x...x...;timl ............o.xx'],['r-----5-5---5---','r-------3---5---','r-------3---5-a-'],
  [('nylon','....x.......x...',62,.34,0,3),('acc','....x.......x...',66,.18,1,3),('organ','....x..x....x..x',62,.18,2,3)],'soft','up',.1,wet=.18,fill='timl ........x.xxx.xx;chi x.x.x.x.')
song('salsa','Noche de Salsa','Salsa',96,2,'harm','a:ep:0 a:tpt:1 b:tpt&brass:2:b a:flute:1 c:tpt:1 b:tpt&brass:2:b d:tpt:0 e:flute:1:b b:tpt&brass:2:b c:tpt&brass:2 e:flute&tpt:2:b b:tpt&brass:2:b',
  dict(a='Dm7 Gm7 A7 Dm7',b='Gm7 C7 FM7 A7'),dict(a='r:2 0:2 2:1 4:1 r:2 4:2 5:1 4:1 2:4|r:2 2:2 4:1 7:1 r:2 7:2 5:1 4:1 2:4|r:2 4:2 6:1 7:1 r:2 8:2 7:1 6:1 4:4|7:1 5:1 4:2 2:2 0:2 r:8',b='7:3 7:3 9:2 r:2 7:2 5:2 4:2|6:3 6:3 8:2 r:2 6:2 4:2 2:2|4:3 4:3 7:2 r:2 9:2 7:2 4:2|6:2 6:1 6:1 r:2 7:2 6:4 r:4',c='7:1 7:1 r:1 7:1 r:2 4:2 5:1 7:1 r:2 4:4|%|6:1 6:1 r:1 6:1 r:2 4:2 6:1 8:1 r:2 6:4|7:2 4:2 7:2 9:2 7:8',d='0:3 2:3 4:2 r:2 2:2 0:4|2:3 4:3 7:2 r:2 5:2 4:4|%|7:4 4:4 0:8',
   e='4:1 5:1 7:1 9:1 r:1 7:1 5:1 4:1 7:2 5:2 4:4|2:1 4:1 6:1 7:1 r:1 6:1 4:1 2:1 6:2 4:2 2:4|%|4:1 6:1 8:1 6:1 4:1 2:1 1:1 0:1 2:2 4:2 6:4'),
  ['clave x..x..x...x.x...','clave x..x..x...x.x...;clo ......xx......xx;chi ....x.......x...;shk x-o-x-o-x-o-x-o-','clave x..x..x...x.x...;clo ......xx......xx;chi ....x.......x...;cow x.o.x.oox.o.x.oo;k ...x..x....x..x.;tim x..x.xx.x..x.xx.'],['...r--5---------','...r--5-...3--8-','...r--5-...3--8-'],
  [('piano_','x.xx.xx.x.xx.xx.',67,.34,0,3),('organ','x---------------',62,.12,2,3)],'soft','up',wet=.18,fill='tim ........x.xxxxxx;k x...x...x.x.x...')
song('rio','Luna de Río','Bossa nova',72,5,'maj','a:flute:0 a:nylon:1 b:flute:1:b a:nylon:1 c:flute&vibes:2:c b:flute:1:b a:sax:1 c:sax&flute:2:c b:flute&vibes:2:b',
  dict(a='FM9 G9 Gm9 C9',b='Am7 D7 Gm9 C9',c='BbM9 Bbm6 FM9,Dm7 Gm7,C7'),dict(a='4:3 2:1 4:2 2:2 r:2 4:2 7:4|4:3 2:1 4:2 2:2 r:2 1:2 0:4|%|2:3 1:1 2:2 4:2 6:4 r:4',b='7:2 6:1 4:1 2:2 4:4 2:2 4:4|6:2 4:1 2:1 1:2 2:4 1:2 2:4|7:2 6:1 4:1 2:2 4:4 6:2 7:4|6:2 4:2 2:2 1:2 0:8',c='4:4 6:2 7:2 9:4 7:4|4:4 5:2 7:2 9:4 7:4|7:3 6:1 4:4 2:3 4:1 7:4|6:2 4:2 2:4 6:2 4:2 2:4'),
  ['shk x-o-x-o-x-o-x-o-','shk x-o-x-o-x-o-x-o-;rim x..x..x...x..x..;k o..oo..oo..oo..o','shk x-o-x-o-x-o-x-o-;rim x..x..x...x..x..;k o..oo..oo..oo..o;h ....x.......x...'],['r-------5-------','r--55--5r--55-a-','r--55--5r--55-a-'],
  [('nylon','x.xx.x.xx.x.xx.x',62,.42,0,3),('strs','x---------------',66,.18,2,3),('ep','x-------------..',62,.16,1,3)],'soft','up',wet=.32,fx=0,fill='shk x-o-x-o-xoxoxoxo')
# ---------- Arcade and J-pop
song('shrine','Pixel Shrine','Chiptune festival',138,4,'min','a:koto:0 a:koto:1 b:chip&koto:2:b a:chip2:1 c:chip:1:b b:chip&koto:2:b d:koto:0 e:chip2:1:b b:chip&koto:2:b c:chip&chip2:2 d:koto:1 e:chip2:2:b b:chip&koto:2:b b:chip&koto:2:b',
  dict(a='Em C D Em',b='C D Em G'),dict(a='7:2 4:1 5:1 4:2 2:2 0:2 2:2 4:4|7:2 9:1 7:1 4:2 2:2 4:4 r:4|%|7:1 5:1 4:1 2:1 0:2 2:2 0:4 r:4',b='7:3 9:1 11:2 9:2 7:2 4:2 7:4|7:3 9:1 11:2 9:2 7:2 9:2 11:4|9:3 7:1 4:2 7:2 9:2 7:2 4:4|7:2 9:2 11:2 9:2 7:4 r:4',c='0:1 0:1 4:1 7:1 r:1 7:1 4:1 2:1 0:1 0:1 4:1 7:1 9:2 7:2|%|%|7:1 9:1 7:1 4:1 2:2 4:2 7:4 r:4',d='0:4 4:2 5:2 7:4 4:4|2:4 4:2 7:2 9:4 7:4|%|7:4 4:4 0:8',e='4:1 7:1 9:1 7:1 4:1 7:1 9:1 7:1 11:2 9:2 7:4|%|2:1 4:1 7:1 4:1 2:1 4:1 7:1 4:1 9:2 7:2 4:4|7:1 4:1 2:1 4:1 7:1 9:1 11:1 9:1 7:4 r:4'),
  ['wood x..x..x.x..x..x.','k x...x...x...x...;s ....x.......x...;h ..x...x...x...x.','k x...x.x.x...x.x.;s ....x.......x..x;h x.x.x.x.x.x.x.x.;taiko x.......x.......;tk2 ..............xx'],['r---r---r---r---','r-r-8-r-r-r-8-r-','rr8rr8r8rr8rr8r8'],
  [('chipa','0121012301210123',72,.22,1,3),('koto','0...2...1...3...',69,.24,0,2),('soft','x---------------',64,.18,2,3)],'chip','tri',duck_=.2,wet=.15,lift=2)
song('sakura','Sakura Overdrive','J-pop rock',164,2,'maj','c:lead:2 a:ep:0:b a:lead:1:b b:lead:1:c c:lead&bells:2 c:lead&bells:2 d:dlead:2:b a:ep:1:b b:lead:1:c c:lead&bells:2 e:ep:0 e:lead:1 d:dlead:2:b c:lead&bells:2 c:lead&bells:2 d:dlead:2 c:lead&bells:2',
  dict(a='G A F#m Bm',b='Bm G D A',c='Em F#m G A'),dict(a='4:2 4:2 5:2 4:2 2:4 r:4|4:2 4:2 5:2 7:2 4:4 r:4|%|4:2 5:2 4:2 2:2 1:4 r:4',b='2:4 4:4 5:2 4:2 2:4|2:4 4:4 7:2 5:2 4:4|4:4 5:4 7:4 9:4|7:2 7:2 8:2 9:2 11:8',c='7:3 9:3 7:2 4:4 7:4|7:3 9:3 11:2 9:4 7:4|7:3 9:3 7:2 4:4 2:4|4:2 7:2 9:2 7:2 7:4 r:4',d='7:1 9:1 11:2 9:2 7:2 4:2 7:2 9:4|7:1 9:1 11:2 9:2 7:2 11:4 9:4|%|7:2 6:2 4:2 2:2 4:8',e='7:8 9:8|7:8 4:8|7:8 9:8|11:8 9:4 7:4'),
  ['h x...x...x...x...','k x...x...x...x...;s ....x.......x...;h x.x.x.x.x.x.x.x.','k x.x...x.x.x...x.;s ....x.......x...;o x...x...x...x...'],['r---------------','r-r-r-r-r-r-r-r-','r-r-8-r-r-r-8-a-'],
  [('dist','x-------x-------',50,.8,1,1),('dist','x-x-x-x-x-x-x-x-',50,.9,2,3),('ep','x---..x---..x---',66,.24,0,3),('strs','x---------------',69,.24,2,3)],'rock','pick',duck_=.15,lift=1)
song('shibuya','Last Train Shibuya','City pop',108,10,'maj','a:ep:0 a:sax:1 b:sax:1:b c:lead&ep:2 a:sax:1 b:sax:1:b c:lead&ep:2 d:sax:1:b e:ep:0 c:lead&sax:2 c:lead&sax:2 d:sax:2:b',
  dict(a='EbM9 F9 Dm7 Gm9',b='Cm9 F9 BbM9 G7'),dict(a='4:3 2:1 4:2 7:2 r:2 6:2 4:4|4:3 2:1 4:2 6:2 r:2 4:2 2:4|%|2:2 4:2 6:2 7:2 4:4 r:4',b='7:2 6:2 4:2 2:2 4:4 r:4|6:2 4:2 2:2 1:2 2:4 r:4|4:2 6:2 7:2 9:2 7:4 4:4|2:2 4:2 6:4 r:2 7:2 6:4',c='7:3 7:3 9:2 7:2 4:2 7:4|7:3 7:3 9:2 11:2 9:2 7:4|7:3 7:3 9:2 7:2 4:2 2:4|4:2 6:2 7:2 9:2 11:4 r:4',d='4:1 6:1 7:1 9:1 7:2 4:2 r:2 9:2 7:4|2:1 4:1 6:1 8:1 6:2 4:2 r:2 8:2 6:4|%|7:1 6:1 4:1 2:1 4:2 6:2 8:4 r:4',e='7:6 4:2 6:8|6:6 4:2 2:8|%|4:4 6:4 7:8'),
  ['shk x-o-x-o-x-o-x-o-','k x..x..x...x.....;s ....x.......x..-;h x-xxx-xxx-xxx-xx','k x..x..x...x..x..;s ....x.......x..-;h x-xxx-xxx-xxx-xx;clap ....x.......x...;tamb ..x...x...x...x.'],['r-------5-------','r..r..8.r..5.8a.','r..r8.r8r..58.a.'],
  [('ep','x--x--......x--.',63,.36,0,3),('clav','..x..x.x..x..x.x',62,.15,1,3),('strs','x---------------',70,.22,2,3),('brass','..............xx',66,.26,2,3)],'ac','slap',lift=2,wet=.24)
song('kaiju','Kaiju Kart','Arcade racing',172,0,'mix','a:chip:0 a:chip:1 a:chip&chip2:2 b:chip2:1:b c:chip&lead:2:c a:chip:1 b:chip2:2:b c:chip&lead:2:c d:chip2:0 d:lead:1 a:chip&lead:2 e:chip2:2:b c:chip&lead:2:c e:chip2:2:b a:chip&lead:2 c:chip&lead:2:c',
  dict(a='C Bb F C',b='Am G F G',c='F G Em Am'),dict(a='0:2 2:1 4:1 7:2 4:2 r:2 5:2 4:4|%|%|7:2 4:1 2:1 4:2 2:2 0:4 r:4',b='7:2 r:2 5:2 r:2 4:2 5:2 7:4|%|7:2 r:2 5:2 r:2 4:2 2:2 0:4|2:2 4:2 5:2 6:2 7:4 r:4',c='4:3 7:3 9:2 7:2 5:2 4:4|4:3 7:3 9:2 11:2 9:2 7:4|%|7:2 9:2 7:2 4:2 2:4 r:4',d='0:2 0:2 4:4 0:2 0:2 7:4|%|0:2 0:2 4:4 5:2 4:2 2:4|0:2 2:2 4:2 7:2 9:4 r:4',e='7:1 4:1 7:1 9:1 7:2 4:2 7:1 4:1 7:1 9:1 11:4|%|4:1 2:1 4:1 7:1 4:2 2:2 4:1 2:1 4:1 7:1 9:4|7:2 6:2 4:2 2:2 4:8'),
  ['h x...x...x...x...','k x...x...x...x...;s ....x.......x...;h ..x...x...x...x.','k x...x...x...x...;s ....x..x....x.xx;h x.x.x.x.x.x.x.x.;cow x...x...x...x...'],['r---r---r---r---','r-8-r-8-r-8-r-8-','r-8-r-8-5-8-r-a-'],
  [('chipa','012.012.012.0123',72,.26,0,3),('stab','x...x..x..x.x...',66,.24,2,3)],'chip','tri',duck_=.25,wet=.12,lift=2)
# ---------- Orchestral and cinematic
song('palace','Winter Palace','Epic strings',122,7,'harm','a:pizz:0 a:strs:1 b:strs&tpt:2:b a:clar:1 c:fiddle:1:c b:strs&tpt:2:b d:flute:0:b d:harp:0:b c:fiddle:1:c b:strs&tpt:2:b e:fiddle&strs:2 b:brass&strs:2:b e:fiddle&tpt:2',
  dict(a='Gm Eb Cm D',b='Gm F Eb D',c='Cm Gm D7 Gm'),dict(a='0:2 2:2 4:4 r:2 2:2 4:4|0:2 2:2 7:4 r:2 4:2 2:4|%|4:2 2:2 1:2 0:2 2:8',b='7:4 4:2 5:2 7:4 9:4|7:4 4:2 5:2 7:4 4:4|9:4 7:2 5:2 7:4 11:4|7:4 6:4 4:8',c='4:1 5:1 7:1 5:1 4:2 2:2 4:2 7:2 5:4|2:1 4:1 7:1 4:1 2:2 0:2 2:2 4:2 7:4|6:1 7:1 8:1 6:1 4:2 2:2 4:2 6:2 4:4|7:2 4:2 2:2 1:2 0:8',d='4:6 5:2 7:8|7:6 5:2 4:8|%|4:4 2:4 4:8',e='7:1 4:1 7:1 9:1 11:2 9:2 7:1 4:1 7:1 9:1 11:4|7:1 4:1 7:1 9:1 11:2 9:2 7:2 4:2 7:4|%|6:1 7:1 8:1 7:1 6:2 4:2 7:4 r:4'),
  ['sleigh x.x.x.x.x.x.x.x.','taiko x.....x.x.......;sleigh x.x.x.x.x.x.x.x.;snr ..............oo','taiko x..x..x.x..x..x.;tk2 ....x.......x.xx;sleigh x.x.x.x.x.x.x.x.;snr x-oox-oox-oox-xx;timp x.......x.....5.'],['r-------5-------','r-r-r-r-r-r-r-r-','r-r-r-r-r-r-r-r-'],
  [('pizz','0.1.2.1.0.1.2.1.',62,.30,0,1),('stac','x.xxx.xxx.xxx.xx',60,.46,1,3),('choir','x---------------',66,.30,2,3),('brass','x-------x-------',55,.30,2,3)],'soft','cello',duck_=.1,wet=.3,lift=2,room=1.5,fill='tk2 ........x.xxxxxx;taiko x...x...x...x...;snr x-oox-ooxxxxxxxx')
song('marionette','Marionette March','Dark carnival',116,0,'harm','a:pizz:0 a:clar:1 b:clar&bells:2:b a:harpsi:1 c:clar:1 b:tpt&bells:2:b d:bells:0:b a:clar:1 c:harpsi:2 b:clar&tpt:2:b d:bells:1:b b:tpt&bells:2:b a:clar&tpt:2',
  dict(a='Cm Cm G7 Cm',b='Fm Cm G7 Cm'),dict(a='0:2 r:1 0:1 2:2 r:2 4:2 r:1 4:1 7:2 r:2|7:1 6:1 7:1 6:1 4:2 2:2 0:4 r:4|1:2 r:1 1:1 2:2 r:2 4:2 r:1 4:1 6:2 r:2|7:2 4:2 2:2 1:2 0:4 r:4',b='4:3 5:1 7:2 5:2 4:2 2:2 4:4|2:3 4:1 7:2 4:2 2:2 1:2 2:4|4:3 6:1 8:2 6:2 4:2 2:2 1:4|7:2 4:2 7:2 9:2 7:4 r:4',c='7:1 5:1 4:1 5:1 7:1 5:1 4:1 5:1 7:2 9:2 7:4|%|6:1 4:1 2:1 4:1 6:1 4:1 2:1 4:1 6:2 8:2 6:4|7:1 5:1 4:1 2:1 1:2 2:2 0:8',d='7:4 4:4 2:4 4:4|%|6:4 4:4 2:4 1:4|0:4 4:4 7:8'),
  ['wood x...o...x...o...','k x.......x.......;snr ....x.......x.oo;wood x...x...x...x...','k x...x...x...x...;s ....x.......x..x;tamb ..x...x...x...x.;wood x.x.x.x.x.x.x.x.;timp x.......5.......'],['r---5---r---5---','r---5---r---5---','r---5---r---5-a-'],
  [('pizz','..x...x...x...x.',63,.46,0,3),('stac','..x...x...x...x.',60,.34,2,3),('harpsi','0.1.2.1.0.1.2.1.',67,.16,1,3)],'soft','cello',.1,duck_=.1,wet=.24,room=1.2,lift=1,fill='snr x-oox-ooxxxxxxxx;timp x...x...x.x.x...')
song('crescendo','The Last Crescendo','Epic finale',144,2,'harm','a:pizz:0 a:strs:1 b:choir&brass:2:b c:fiddle:1:c b:choir&brass:2:b d:harp:0:c e:fiddle:1 c:dlead:2:c b:dlead&brass:2:b d:choir:0:c d:strs:1:c e:dlead:2 c:fiddle&tpt:2:c b:dlead&brass:2:b b:dlead&choir:2:b',
  dict(a='Dm Bb Gm A',b='Dm C Bb A',c='Bb C Dm F'),dict(a='0:1 2:1 4:1 2:1 0:1 2:1 4:1 2:1 7:2 5:2 4:4|%|%|2:2 4:2 6:2 7:2 6:4 r:4',b='7:6 5:2 4:4 7:4|7:6 5:2 4:4 2:4|9:6 7:2 5:4 7:4|7:4 6:4 4:4 7:4',c='7:2 7:1 9:1 11:2 9:2 7:2 5:2 4:4|%|7:2 7:1 9:1 11:2 9:2 7:2 9:2 11:4|9:2 7:2 4:2 7:2 9:4 r:4',d='4:8 7:8|4:8 9:8|7:8 4:8|2:4 4:4 7:8',e='7:1 4:1 2:1 4:1 7:1 4:1 2:1 4:1 9:1 7:1 5:1 7:1 9:4|7:1 5:1 4:1 5:1 7:1 5:1 4:1 5:1 9:2 7:2 4:4|%|7:1 6:1 4:1 6:1 7:1 8:1 9:1 8:1 7:4 r:4'),
  ['h x...x...x...x...','taiko x..x..x.x..x..x.;snr ....x.......x.oo;h x.x.x.x.x.x.x.x.','k x.xx..x.x.xx..x.;s ....x.......x...;o x...x...x...x...;taiko x.......x.......;tk2 ......x.......xx;timp x.......5.......'],['r-------5-------','r-r-r-r-r-r-r-r-','r.rr.rr.r.rr.rr.'],
  [('stac','x.xxx.xxx.xxx.xx',60,.42,1,3),('dist','x.oox.oox.oox.x-',50,.9,2,3),('choir','x---------------',66,.40,2,3),('pipe','x---------------',62,.22,2,3),('harp','0123210123210123',66,.18,0,1)],'metal','cello',duck_=.15,wet=.28,room=1.4,lift=2,fill='tk2 ........xxxxxxxx;taiko x...x...x.x.x.x.;s ....x...x.x.xxxx')
song('fugue','Moonlit Fugue','Baroque electro',124,9,'harm','a:harpsi:0 a:harpsi:1 b:harpsi:1:b c:harpsi&lead:2:c a:harpsi:1 b:harpsi:1:b c:harpsi&lead:2:c d:pipe:0:b d:pipe:1:b e:harpsi:2:c c:harpsi&lead:2:c a:harpsi&lead:2 e:lead:2:c',
  dict(a='Am Dm E7 Am',b='Am G F E',c='Dm,G C,F Dm6,E7 Am'),dict(a='0:1 1:1 2:1 3:1 4:2 2:2 7:2 4:2 5:1 4:1 3:1 2:1|%|4:1 5:1 6:1 7:1 8:2 6:2 4:2 2:2 4:4|7:1 6:1 7:1 4:1 2:2 1:2 0:8',b='7:2 4:1 2:1 4:1 2:1 0:2 2:2 4:2 7:4|7:2 4:1 2:1 4:1 2:1 0:2 4:2 2:2 7:4|%|7:1 6:1 4:1 2:1 4:2 6:2 7:8',c='7:1 5:1 4:1 2:1 4:2 7:2 6:1 4:1 2:1 1:1 2:2 4:2|7:1 5:1 4:1 2:1 4:2 7:2 7:1 5:1 4:1 2:1 4:2 7:2|7:1 5:1 4:1 2:1 4:2 5:2 6:1 4:1 2:1 1:1 2:2 4:2|7:4 4:4 0:4 r:4',d='7:8 9:4 7:4|6:8 7:4 4:4|7:8 5:4 4:4|2:4 4:4 6:8',e='4:2 4:1 5:1 7:2 4:2 6:2 6:1 7:1 8:2 4:2|4:2 4:1 5:1 7:2 4:2 4:2 5:2 7:2 9:2|%|7:1 4:1 2:1 4:1 7:1 9:1 11:1 9:1 7:4 r:4'),
  ['','k x...x...x...x...;h ..x...x...x...x.','k x...x...x...x...;s ....x.......x...;o ..x...x...x...x.;h x-xxx-xxx-xxx-xx'],['r-------5-------','r-..r-..r-..r-a-','.rr8.rr8.rr8.rra'],
  [('harpsi','0.1.2.1.0.1.2.1.',62,.24,0,3),('pipe','x---------------',62,.26,2,3),('stab','..x...x...x...x.',69,.20,2,3)],'e9','sub',duck_=.5,wet=.26,room=1.3,lift=2)
# ---------- two more for each of the first five albums
song('mango','Mango Season','Island reggae',96,2,'maj','a:ukel:0 a:pan:1 a:pan:1 b:pan&brass:2:b c:pan&brass:2:b d:ukel:1 a:pan:1 d:marim:1 b:pan&brass:2:b c:pan&brass:2:b a:pan&ukel:2',
  dict(a='D G D A',b='G A D Bm'),dict(a='0:1 2:1 4:2 r:2 4:1 5:1 7:2 5:2 4:4|2:1 4:1 7:2 r:2 7:1 5:1 4:2 2:2 4:4|%|2:1 4:1 6:2 r:2 6:1 4:1 2:2 1:2 0:4',b='7:3 7:1 9:2 7:2 4:4 7:4|7:3 7:1 9:2 11:2 9:4 7:4|%|4:2 7:2 9:2 7:2 4:4 r:4',c='4:2 5:1 7:1 r:2 7:2 9:2 7:2 5:4|4:2 5:1 7:1 r:2 7:2 9:2 11:2 9:4|%|7:1 5:1 4:2 2:2 4:2 7:4 r:4',d='4:1 r:1 4:1 5:1 4:2 2:2 0:2 2:2 4:4|%|4:1 r:1 4:1 5:1 7:2 9:2 7:2 5:2 4:4|2:2 4:2 6:2 4:2 2:4 r:4'),
  ['shk x.o.x.o.x.o.x.o.','k ....x.......x...;s ....x.......x...;h x.oxx.o.x.oxx.o.;shk x-o-x-o-x-o-x-o-','k x...x...x...x...;s ....x..-.-..x...;h x-oxx-o-x-oxx-ox;clo ..............xx;chi ...x..x...x.....;tamb ..x...x...x...x.'],['r-----5-8---5---','r---5-r-8---5-7-','r--r8-5-r--r8-5-'],
  [('ukel','..x...x...x...x.',69,.42,0,3),('twang','..x...x...x...x.',66,.16,1,3),('organ','.x.x.x.x.x.x.x.x',64,.15,1,3),('brass','..............xx',66,.18,2,3)],'isle','dub',.16,wet=.24)
song('lagoon','Midnight Lagoon','Island dub',84,11,'min','a:slide:0 a:slide:1 b:slide:1:b a:slide:1 c:pan:2:c b:slide&pan:2:b d:marim:0 a:slide:1 c:pan&slide:2:c b:slide&pan:2:b',
  dict(a='Bm G D A',b='Em Bm G F#',c='G A Bm D'),dict(a='4:4 7:2 5:2 4:4 r:2 2:2|4:4 7:2 9:2 7:4 r:4|%|2:2 4:2 6:2 4:2 2:8',b='7:3 5:1 4:4 r:2 4:2 5:4|7:3 5:1 4:4 r:2 2:2 4:4|%|2:2 1:2 0:4 2:4 4:4',c='0:1 2:1 4:1 7:1 r:2 7:2 5:2 4:2 7:4|0:1 2:1 4:1 7:1 r:2 9:2 7:2 5:2 4:4|%|7:2 5:2 4:2 2:2 4:8',d='0:1 2:1 4:2 2:1 4:1 7:2 4:2 2:2 0:4|%|%|2:2 4:2 6:4 4:4 r:4'),
  ['shk x...o...x...o...','k ........x.......;rim ........x.......;h x.oxx.o.x.oxx.o.;shk x-o-x-o-x-o-x-o-','k x...x...x...x...;s ........x..-....;h x.oxx.o.x.oxx.ox;clo ......xx......xx;chi ....x.......x...'],['r-------5-------','r--r--5---r-8---','r--r--5---r-8-7-'],
  [('twang','..x...x...x...x.',66,.24,0,3),('organ','.xx..xx..xx..xx.',64,.17,1,3),('soft','x---------------',62,.22,1,3)],'isle','dub',.14,wet=.38,dl=3)
song('lagos','Golden Hour Lagos','Afrobeats',104,6,'min','a:kalim:0 a:kalim:1 b:sax:1:b c:marim&lead:2 a:kalim:1 b:sax:1:b c:marim&lead:2 d:flute:0:b a:marim:1 c:marim&lead:2 b:sax&tpt:2:b c:marim&lead:2',
  dict(a='F#m D A E',b='D E F#m C#m'),dict(a='0:1 4:1 2:1 r:1 4:2 2:1 0:1 r:2 2:2 4:4|%|%|2:1 4:1 6:1 r:1 4:2 2:1 1:1 r:2 0:2 2:4',b='4:3 5:3 7:2 r:2 5:2 4:4|4:3 5:3 7:2 r:2 9:2 7:4|%|7:3 5:3 4:2 2:4 r:4',c='7:1 7:1 r:1 7:1 r:2 9:2 7:2 4:2 7:4|7:1 7:1 r:1 7:1 r:2 9:2 11:2 9:2 7:4|%|4:2 6:2 r:2 7:2 6:2 4:2 2:4',d='4:6 7:2 5:4 4:4|4:6 7:2 9:4 7:4|%|7:4 5:4 4:8'),
  ['shk x-oxx-oxx-oxx-ox','k x...x...x...x...;rim ...x..x....x....;shk x-oxx-oxx-oxx-ox;clo ..............xo','k x...x...x...x...;rim ...x..x....x..x.;snap ....x.......x...;shk x-oxx-oxx-oxx-ox;chi ..x..x....x..x..;clo .......x......xo;cow x..x..x...x.x...'],['r---------------','r..r..5...r.5.a.','r..r..5.8..r5.a.'],
  [('ep','x..x..x.....x...',63,.34,0,3),('nylon','0.2.3.1.0.2.3.1.',66,.18,1,3),('strs','x---------------',69,.18,2,3)],'e9','log',.08,wet=.22)
song('skate','Rollerblade Summer','Nu disco',118,0,'maj','a:clav:0 a:clav:1 b:lead:1:b c:lead&strs:2 a:clav:1 b:lead:1:b c:lead&strs:2 d:ep:0:b a:clav:1 c:lead&strs:2 e:brass:2:b c:lead&brass:2 c:lead&strs:2',
  dict(a='Dm7 G7 CM7 Am7',b='FM7 Em7 Dm7 G7'),dict(a='0:2 0:1 2:1 r:1 4:1 r:2 6:2 4:2 2:1 0:1 r:2|%|%|0:2 0:1 2:1 r:1 4:1 r:2 7:2 4:2 2:4',b='4:2 6:2 7:4 r:2 6:2 4:4|4:2 6:2 7:4 r:2 4:2 2:4|%|6:2 7:2 8:2 6:2 4:4 r:4',c='7:3 7:3 9:2 7:4 4:4|6:3 6:3 8:2 6:4 4:4|7:3 7:3 9:2 11:2 9:2 7:4|7:2 6:2 4:2 2:2 4:4 r:4',d='7:8 6:4 4:4|7:8 4:4 2:4|%|4:4 6:4 7:8',e='7:1 7:1 r:2 7:1 r:1 9:2 7:2 r:2 4:4|%|7:1 7:1 r:2 7:1 r:1 9:2 11:2 9:2 7:4|6:2 6:1 6:1 r:2 7:2 6:4 r:4'),
  ['h x-x-x-x-x-x-x-x-','k x...x...x...x...;clap ....x.......x...;o ..x...x...x...x.','k x...x...x...x...;s ....x.......x...;o ..x...x...x...x.;h x-xxx-xxx-xxx-xx;tamb x.x.x.x.x.x.x.x.;cow ......x.......x.'],['r-------5-------','r.8.r.8.r.8.5.8.','r.8.r.8rr.8.5.a.'],
  [('twang','x.xx.xx.x.xx.xx.',66,.17,1,3),('ep','x---..x---......',64,.28,0,3),('strs','x---------------',72,.20,2,3)],'e9','slap',duck_=.4,lift=2)
song('concrete','Concrete Pulse','Techno',134,0,'phr','a:chipa:0 a:chipa:1 b:stab:1 b:stab:2 a:chipa&bells:2 c:lead:0:b c:lead:1:b d:stab:2:b b:stab&lead:2 a:bells:1 e:lead:2:b d:stab&lead:2:b b:stab&lead:2 e:lead:2:b',
  dict(a='Cm Cm Cm Db',b='Cm Ab Fm Db'),dict(a='0:1 r:1 0:1 2:1 r:1 0:1 r:1 4:1 0:1 r:1 0:1 2:1 7:2 4:2|%|%|0:1 r:1 2:1 r:1 4:2 2:2 7:4 r:4',b='0:3 0:3 2:2 r:2 0:2 4:4|%|0:3 0:3 2:2 r:2 4:2 7:4|4:3 2:3 0:2 r:2 2:2 0:4',c='0:8 2:4 4:4|4:8 2:4 0:4|%|2:8 4:8',d='7:2 r:1 7:1 r:2 4:2 7:2 r:1 7:1 9:4|%|7:2 r:1 7:1 r:2 4:2 2:2 4:2 7:4|4:2 r:1 4:1 r:2 2:2 0:4 r:4',e='7:1 4:1 2:1 7:1 4:1 2:1 7:1 4:1 9:1 7:1 4:1 7:1 9:4|%|%|7:1 4:1 2:1 4:1 7:2 9:2 7:4 r:4'),
  ['h ..x...x...x...x.','k x...x...x...x...;h ..x...x...x...x.;rim .......x......x.','k x...x...x...x...;clap ....x.......x...;o ..x...x...x...x.;h x-xxx-xxx-xxx-xx;rim ...x..x....x..x.;ride x.x.x.x.x.x.x.x.'],['','.rr..rr..rr..rr.','.rrr.rr8.rrr.r8r'],
  [('soft','x---------------',60,.26,0,3),('chipa','...0..1....2..1.',72,.20,1,3)],'e9','acid',duck_=.6,wet=.3,dl=3)
song('wobble','Wobble Theory','Dubstep',140,5,'min','a:bells:0 a:bells:1 a:bells&lead:1 b:lead:2 b:lead:2:b c:stab&lead:2 d:ep:0:b d:bells:0:b a:lead:1:b b:lead:2 c:stab&lead:2 e:chip2:2:b b:lead&bells:2 c:stab&lead:2',
  dict(a='Fm Db Ab Eb',b='Fm Fm Db Eb'),dict(a='4:2 7:2 5:2 4:2 r:2 2:2 4:4|4:2 7:2 9:2 7:2 r:2 5:2 4:4|%|2:2 4:2 6:4 4:4 r:4',b='7:4 r:2 7:2 9:2 7:2 4:4|7:4 r:2 7:2 9:2 11:2 9:4|%|4:4 2:4 4:4 r:4',c='0:2 r:2 0:1 0:1 2:2 r:2 4:2 7:4|%|0:2 r:2 0:1 0:1 2:2 r:2 4:2 9:4|7:2 4:2 2:2 4:2 7:8',d='7:8 4:8|7:8 9:8|%|6:8 4:8',e='7:1 7:1 4:2 7:1 7:1 9:2 7:1 7:1 4:2 2:4|%|7:1 7:1 4:2 7:1 7:1 9:2 11:2 9:2 7:4|4:2 2:2 4:2 6:2 7:8'),
  ['h x...x...x...x...','k x...x...x...x...;h x.x.x.x.x.x.x.x.;clap ........x.......','k x.....x...x.....;s ........x.......;h x.x.x.xxx.x.x.xx;clap ........x.......;tim ..............xx'],['r---------------','r---------------','r---r-r-r---r---/r-----r-r---8---/r---r---r-r-r---/r-------r---r---'],
  [('soft','x---------------',62,.30,0,3),('strs','x---------------',69,.22,2,3),('bells','0.1.2.1.3.1.2.1.',74,.10,0,1)],'trap','wob',duck_=.5,wet=.28,room=1.3,fill='s x.x.x.x.xxxxxxxx;k x...x...')
song('gravel','Gravel Throat','Southern hard rock',98,4,'dor','a:dlow:0 a:dlow:1 a:dlow:2 b:dlead:1:b c:dlead:2:c a:dlow:1 b:dlead:1:b c:dlead:2:c d:organ:0:b d:dlead:1:b e:dlead:2 c:dlead:2:c a:dlow:2',
  dict(a='E5 E5 G5 A5',b='Em D A Em',c='G D A Em'),dict(a='0:2 0:1 0:1 2:2 3:1 2:1 0:2 r:2 5:2 6:2|0:2 0:1 0:1 2:2 3:2 4:4 r:4|%|0:1 0:1 2:2 3:2 4:2 0:4 r:4',b='4:3 5:1 7:4 r:2 7:2 5:2 4:2|4:3 5:1 7:4 r:2 5:2 4:4|%|7:2 5:2 4:2 2:2 0:8',c='7:3 9:3 7:2 4:4 7:4|7:3 9:3 7:2 9:4 r:4|7:3 9:3 11:2 9:4 7:4|7:2 5:2 4:2 2:2 4:4 r:4',d='0:6 2:2 4:8|2:6 4:2 5:8|%|4:4 2:4 0:8',e='7:1 6:1 7:1 6:1 4:2 2:2 4:1 5:1 7:2 9:4|%|9:1 7:1 5:1 7:1 9:2 11:2 9:2 7:2 5:4|7:1 5:1 4:1 2:1 0:2 2:2 4:4 r:4'),
  ['cow x...x...x...x...','k x..x..x.x.x.....;s ....x.......x...;h x.x.x.x.x.x.x.x.','k x..x..x.x.xx....;s ....x..-....x..-;o x...x...x...x...;cow x...x...x...x...'],['r---------------','r.rr3.5.r.rr..a.','r.rr3.5.r.rr5.a.'],
  [('dist','x.ox--..x.oox---',50,.9,1,2),('organ','x---------------',62,.24,0,3)],'rock','pick',.1,duck_=.1)
song('cathedral','Black Cathedral','Symphonic metal',152,2,'harm','a:pipe:0 a:dlead:1 b:dlead&choir:2:b e:dlow:2 c:dlead:1:c b:dlead&choir:2:b d:choir:0:b d:harpsi:0:b e:dlow:1 f:dlead:2:c f:dlead&harpsi:2 b:dlead&choir:2:b e:dlow:2 b:dlead&choir:2:b b:dlead&pipe:2:b',
  dict(a='Dm Gm A Dm',b='Bb C Dm A',c='Dm Bb F C'),dict(a='7:2 4:1 5:1 7:2 4:2 9:2 7:2 5:2 4:2|%|6:2 4:1 5:1 6:2 8:2 6:4 4:4|7:4 4:4 0:4 r:4',b='7:4 9:4 7:4 4:4|7:4 9:4 11:4 9:4|7:6 5:2 4:8|7:4 6:4 4:4 r:4',c='4:3 5:3 7:2 4:4 2:4|%|4:3 5:3 7:2 9:4 7:4|4:2 5:2 7:2 5:2 4:8',d='4:8 5:8|4:8 7:8|7:8 5:8|6:8 4:8',e='0:1 0:1 0:2 0:1 0:1 2:2 0:1 0:1 0:2 5:2 4:2|%|0:1 0:1 0:2 0:1 0:1 2:2 4:2 5:2 4:4|0:1 0:1 0:2 2:2 1:2 0:4 r:4',f='7:1 4:1 2:1 4:1 7:1 4:1 2:1 4:1 9:1 5:1 4:1 5:1 9:2 7:2|%|11:1 9:1 7:1 9:1 11:1 9:1 7:1 4:1 7:2 9:2 7:4|7:1 6:1 7:1 9:1 7:2 4:2 7:8'),
  ['timp x.......x.......','k xx.xxx.xxx.xxx.x;s ....x.......x...;o x...x...x...x...','k xxxxxxxxxxxxxxxx;s ....x.......x...;o x...x...x...x...;timp x...............'],['r---------------','rr.rrr.rrr.rrr.r','r-r-r-r-r-r-r-r-'],
  [('dist','oo.ooo.ooo.ooo.o',50,.9,1,1),('dist','x-ox-ox-x-ox-ox-',50,.9,2,3),('pipe','x---------------',62,.24,0,3),('strs','x-------x-------',69,.28,1,3)],'metal','pick',duck_=.08,room=1.3,lift=1,fill='k xxxxxxxxxxxxxxxx;s x...x...x.x.xxxx;a ........xx......;b ..........xx....')
song('drill','Cold Drill','Drill',142,1,'harm','a:ep:0 a:ep:1 a:ep&strs:2 b:strs:1:b b:flute&strs:2:b c:bells:2 a:ep:1 d:choir:0:b b:flute&strs:2:b c:bells&ep:2 d:flute:0:b a:ep:1 c:bells:2 b:flute&strs:2:b',
  dict(a='C#m A F#m G#7',b='C#m C#m A G#7'),dict(a='7:3 5:3 4:2 r:2 2:2 4:4|7:3 5:3 4:2 r:2 5:2 4:4|%|6:3 4:3 2:2 4:4 r:4',b='4:6 5:2 7:4 4:4|4:6 5:2 9:4 7:4|%|6:4 4:4 2:8',c='7:1 7:1 r:1 4:1 r:2 7:2 9:1 7:1 r:2 4:4|%|7:1 7:1 r:1 4:1 r:2 7:2 9:2 11:2 9:4|6:1 6:1 r:1 4:1 r:2 2:2 4:8',d='7:8 4:8|7:8 9:8|%|6:8 4:8'),
  ['h x..x..x.x..x..x.','k x.......-..x....;s ......x.......x.;h x..x..x.x..x..xx','k x..x....x..x....;s ......x.......x./......x......x..;h x..x..xxx..x..x./x..xx.x.x..xxxxx;rim ..............o.;clap ......x.......x.'],['r---------------','r-----r---5-----','r--r----5--r--8-/r-----8-r--3----/r--r----5--r--8-/r-----8---5-a---'],
  [('ep','x-------..x-----',62,.30,0,3),('strs','x---------------',66,.22,1,3),('pizz','0...2...1...2...',69,.22,1,2)],'trap','808',duck_=.25,wet=.32,fill='h xxxxxxxxxxxxxxxx;s ......x...x.x.xx;k x..x')
song('cruise','West Coast Cruise','G-funk',94,4,'dor','a:gfunk:0 a:gfunk:1 b:gfunk:1:b c:gfunk&ep:2 a:gfunk:1 b:tpt:1:b c:gfunk&ep:2 d:ep:0:b a:vibes:1 c:gfunk&brass:2 c:gfunk&ep:2 a:gfunk:2',
  dict(a='Em7 A7 Em7 A7',b='CM7 Bm7 Am7 Bm7'),dict(a='7:4 6:1 7:1 4:2 r:2 2:2 4:4|7:4 6:1 7:1 4:2 r:2 2:2 1:4|%|2:2 4:2 6:2 4:2 2:4 r:4',b='4:3 6:3 7:2 r:2 6:2 4:4|4:3 6:3 7:2 r:2 4:2 2:4|%|2:2 4:2 6:2 7:2 9:4 r:4',c='7:2 7:1 9:1 r:2 7:2 6:2 4:2 7:4|7:2 7:1 9:1 r:2 7:2 6:2 4:2 2:4|7:2 7:1 9:1 r:2 7:2 9:2 11:2 9:4|7:2 6:2 4:2 2:2 1:4 r:4',d='0:3 2:3 4:2 6:4 4:4|%|0:3 2:3 4:2 7:4 6:4|4:4 2:4 4:8'),
  ['h x.o.x.o.x.o.x.o.','k x......x..x.....;s ....x.......x...;h x-oxx-o-x-oxx-o-','k x..x...x..x..x..;s ....x.......x...;clap ....x.......x...;h x-oxx-o-x-oxx-o-;o ..............x.;tamb ..x...x...x...x.;cow ......x..x......'],['r-------5-------','r--r..8.7.5.r.a.','r--r8.7.5.r.3.a.'],
  [('ep','x-----..x-x-....',62,.34,0,3),('twang','....x..x....x..x',68,.18,1,3),('strs','x---------------',72,.16,2,3)],'lo','sub',.12,wet=.26)
INS['piano_']=lambda q,L:(lambda n,t,f:sum(np.sin(2*np.pi*f*k*np.sqrt(1+.0004*k*k)*t)/k**1.25*np.exp(-t*(.9+.55*k)) for k in range(1,9))*np.minimum(t/.001,1)*np.clip(1-(t-L)/.12,0,1))(int((L+.12)*SR),T_(int((L+.12)*SR)),hz(q))*.6
if __name__=='__main__':
    ks=sys.argv[1:] or list(SONGS)
    for k in ks:
        CACHE.clear();r=render(SONGS[k]);json.dump(r,open(HERE+f'build/s5_{k}.json','w'));print(k,'length',r['length'],flush=True)
