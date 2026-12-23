import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/';os.makedirs(HERE+'build',exist_ok=True)
from songs3 import *
def pan_(s,p,d,ms,g=.4,pan=0,tag='pl'):          # bright island steel pan
    for q in ms:
        n=int((min(d*s.st,.5)+.5)*SR);t=np.arange(n)/SR;f=hz(q);w=1+.004*np.sin(2*np.pi*6*t)
        x=np.sin(2*np.pi*f*t)*np.exp(-t/.33)+.55*np.sin(2*np.pi*2*f*w*t)*np.exp(-t/.22)+.3*np.sin(2*np.pi*3.01*f*t)*np.exp(-t/.1)+.18*np.sin(2*np.pi*4.02*f*t)*np.exp(-t/.07)+.25*filt(rng.normal(size=n),'high',3000)*np.exp(-t/.004)
        s.add(tag,p,np.tanh(1.3*x)*np.minimum(t/.001,1),g,pan)
def drum1(f,dec,slap=0.):
    n=int(.4*SR);t=np.arange(n)/SR;return np.sin(2*np.pi*np.cumsum(f*(1+.25*np.exp(-t/.02)))/SR)*np.exp(-t/dec)+(.15+slap)*filt(rng.normal(size=n),'high',1800)*np.exp(-t/(.008+slap*.02))
CG=None
def conga(s,p,d,ms,g=.75,tag='pl'):
    global CG
    CG=CG or [drum1(150,.16),drum1(205,.13),drum1(300,.07,.5)]
    q=ms[0];i=0 if q<=60 else 1 if q<=67 else 2;s.add(tag,p,CG[i],g*(1.15 if i==0 else 1),(-.25,.1,.35)[i])
def logdrum(s,p,q,d,g=.62):
    n=int((d*s.st+.12)*SR);t=np.arange(n)/SR;f=hz(q)*(1+.6*np.exp(-t/.018));ph=2*np.pi*np.cumsum(f)/SR
    s.add('bass',p,np.tanh(2.2*np.sin(ph)+.5*np.sin(2*ph)*np.exp(-t/.08))*np.exp(-t/.28)*np.minimum(t/.0015,1),g)
def shaker(s,b,pat='x-o-x-o-x-o-x-o-',g=.1):
    for i,c in enumerate(pat):
        if c!='.':s.add('dr',b*16+i,hat(.018 if c!='x' else .03,5200)*{'x':1,'o':.65,'-':.4}[c],g,-.4)
def riser(s,b,bars=1,g=.13):
    n=int(bars*16*s.st*SR);t=np.arange(n)/n;x=rng.normal(size=n);y=filt(x,'high',1200)*t**2+.4*np.sin(2*np.pi*np.cumsum(220*2**(t*2.5))/SR)*t**2;s.add('fx',b*16,y,g)
def boom(s,b,g=.6):
    n=int(1.2*SR);t=np.arange(n)/SR;s.add('dr',b*16,np.sin(2*np.pi*np.cumsum(38+70*np.exp(-t/.05))/SR)*np.exp(-t/.35),g)
F4='....x.x...x.x...'
def isle(key,title,bpm,plan,mel,sw=.16,minor=False):
    """plan: list of (4-bar section, melody key, instrument, energy, chords)"""
    s=Song(key,title,'Island reggae',bpm,4*len(plan),sw);K=islandkit();HK=basic()
    INS=dict(pan=lambda p,d,m_:(pan_(s,p,d,m_),pan_(s,p,d,[m_[0]-12],.14)),uke=lambda p,d,m_:uke(s,'pl',p,d+1,m_,.8),steel=lambda p,d,m_:steel(s,p,d,m_,.36),horns=lambda p,d,m_:horns(s,p,d,m_,.13),conga=lambda p,d,m_:conga(s,p,d,m_),mel=lambda p,d,m_:melodica(s,p,d,m_,.2),both=lambda p,d,m_:(horns(s,p,d,m_,.09),pan_(s,p,d,m_,.3)))
    for i,(mk,ins,en,ch) in enumerate(plan):
        b0=i*4;hot=en>=3;s.play(s.seq(b0,mel[mk]),INS[ins],1 if hot else 0);nxt=plan[i+1][2] if i+1<len(plan) else 0
        for j in range(4):
            b=b0+j;c=ch[j];qs=CH[c];r=RT[c];last=j==3
            if en>=1:shaker(s,b)
            if en==0:
                uke(s,'ch',b*16,8,qs,.12);shaker(s,b,'x...o...x...o...',.07)
                if j>1:s.drums(b,dict(k='x.......x.......'),K)
                continue
            # chord layer
            for p in(2,6,10,14):
                if en!=2:skank(s,b*16+p,[q+12 for q in qs]);s.hits.append((b*16+p,1,.9))
                if en>=3:uke(s,'ch',b*16+p,1.5,[q+12 for q in qs],.1,.4,p%4==2)
            if en in(1,3,4):
                for p in(1,3,5,7,9,11,13,15):organ(s,b*16+p,.8,qs,.035)
            if en>=3:supersaw(s,'pad',b*16,16,[q+12 for q in qs],.012,2400,.03,.1)
            # bass
            if en==1:BL=((0,0,3),(4,7,2),(6,0,2),(8,0,3),(12,7,2),(14,5,2))
            elif en==2:BL=((0,0,6),(10,0,2),(12,7,3))
            elif en==3:BL=((0,0,2),(3,0,1),(4,12,2),(6,7,2),(8,0,2),(11,0,1),(12,12,2),(14,10 if minor else 7,2))
            else:BL=((0,0,3),(3,0,3),(6,7,2),(8,12,2),(11,7,1),(12,0,2),(14,5,2))
            for p,iv,d in BL:
                o=r+iv;o=o if o<50 else o-12
                logdrum(s,b*16+p,o,d) if en==4 else dub(s,b*16+p,o,d,.52)
            # drums
            if en==1:P=dict(k='....x.......x...',s='....x.......x...',h='x.oxx.o.x.oxx.o.')
            elif en==2:P=dict(k='x...x...x...x...',s='............x...')
            elif en==3:P=dict(k='x...x...x...x..-',s='....x..-.-..x...',h='x-oxx-o-x-oxx-ox',o='..x...x...x...x.')
            else:P=dict(k='x...x...x...x...',s='...x..x....x..x.',h='x-x-x-x-x-x-x-x-',o='......x.......x.')
            if last and nxt>en and nxt>=3:P=dict(k='x...x...x.......',s='x...x...x.x.xxxx');riser(s,b)
            elif last and en>=3:P=dict(P,s='....x...x.x.xoxx' if en==3 else '...x..x.x.x.xxxx',a='........xx......',b='..........xx....',d='............x.x.')
            s.drums(b,P,K)
            if hot:
                for p,q in((3,67),(6,60),(7,60),(10,72),(13,67),(15,60)):conga(s,b*16+p,1,[q],.16,'dr')
        if hot:s.drums(b0,dict(c='x'),K);boom(s,b0)
    e=4*len(plan)*16;root=plan[-1][3][0];last=mel['end'];s.play([(e,14,[m(q) for q in last.split('+')])],lambda p,d,m_:(pan_(s,p,d,m_[-1:]),uke(s,'pl',p,10,m_,.6)),1);dub(s,e,RT[root],10);s.drums(4*len(plan),dict(k='x',c='x'),K)
    a,b,c=finish_mix(s,.24,.34);b=b+s.b('fx')+duck(s,s.b('pad'),.45,.12)*1.0
    return a,b,c
CB1='C4:3 C4:1 G4:2 C5:2 C4:2 G4:1 G4:1 C5:2 G4:2|C4:2 G4:1 G4:1 C5:2 C4:2 G4:2 C5:1 C5:1 G4:2 C4:2|C4:3 C4:1 G4:2 C5:2 C4:2 G4:1 G4:1 C5:2 G4:2|C5:1 C5:1 G4:1 G4:1 C4:2 G4:2 C5:1 G4:1 C5:1 G4:1 C4:2 C5:2'
CB2='C4:2 C5:1 G4:1 C4:2 C5:2 G4:1 G4:1 C5:2 C4:2 G4:2|C4:2 C5:1 G4:1 C4:2 C5:2 G4:1 G4:1 C5:2 G4:4|C4:1 C4:1 G4:2 C5:2 G4:2 C4:1 C4:1 G4:2 C5:4|C4:1 G4:1 C5:1 G4:1 C4:1 G4:1 C5:1 G4:1 C5:2 C5:2 C5:4'
C1=['C','Am','F','G'];C2=['F','G','C','Am'];C3=['F','G','C','C'];G1=['G','D','Em','C'];G2=['C','D','G','Em'];G3=['C','D','G','G'];A1=['Am','G','F','E'];A2=['F','G','Am','Am'];A3=['F','G','Am','E'];A4=['Am','F','C','G']
def salt():
    M_=dict(i='C5:1 E5:1 G5:2 E5:2 G5:2 C6:2 G5:2 E5:4|A4:1 C5:1 E5:2 C5:2 E5:2 A5:2 E5:2 C5:4|F4:1 A4:1 C5:2 A4:2 C5:2 F5:2 C5:2 A4:4|G4:1 B4:1 D5:2 B4:2 D5:2 G5:2 B5:2 D6:4',
     a='E5:1 G5:1 C6:2 G5:2 E5:2 r:2 E5:1 G5:1 A5:2 G5:2|E5:1 A5:1 C6:2 A5:2 E5:2 r:2 D5:1 E5:1 C5:2 A4:2|F5:1 A5:1 C6:2 A5:2 F5:2 r:2 A5:1 C6:1 D6:2 C6:2|B5:2 D6:2 B5:1 A5:1 G5:2 D5:4 G5:4',
     b='C6:3 C6:3 A5:2 F5:2 A5:2 C6:4|D6:3 D6:3 B5:2 G5:2 B5:2 D6:4|E6:2 D6:1 C6:1 G5:2 C6:2 E6:2 D6:2 C6:4|C6:1 B5:1 A5:2 E5:2 A5:2 C6:2 B5:2 A5:4',
     c='A5:1 C6:1 F6:2 C6:2 A5:2 F5:2 A5:2 C6:4|B5:1 D6:1 G6:2 D6:2 B5:2 G5:2 B5:2 D6:4|E6:1 E6:1 D6:2 C6:2 D6:2 E6:2 G6:2 E6:4|C6:2 G5:2 E5:2 G5:2 C6:8',q=CB1,d='E5:2 r:2 E5:1 G5:1 E5:2 r:8|A5:2 r:2 A5:1 C6:1 A5:2 r:8|F5:2 r:2 F5:1 A5:1 C6:2 r:4 A5:2 C6:2|D6:2 B5:2 G5:2 B5:2 D6:2 E6:2 F6:2 G6:2',end='C5+E5+G5+C6')
    return isle('salt','Salt Water Sunday',90,[('i','uke',0,C1),('a','pan',1,C1),('a','pan',1,C1),('b','both',3,C2),('c','both',3,C3),('q','conga',2,C1),('d','steel',2,C1),('a','pan',4,C1),('b','both',4,C2),('c','both',4,C3)],M_)
def trade():
    M_=dict(i='G4:2 B4:2 D5:2 G5:2 D5:2 B4:2 D5:4|F#4:2 A4:2 D5:2 F#5:2 D5:2 A4:2 D5:4|G4:2 B4:2 E5:2 G5:2 E5:2 B4:2 E5:4|G4:2 C5:2 E5:2 G5:2 E5:2 C5:2 D5:4',
     a='D5:2 G5:1 G5:1 B5:2 A5:2 G5:2 E5:2 D5:4|F#5:2 A5:1 A5:1 D6:2 A5:2 F#5:4 D5:4|E5:2 G5:1 G5:1 B5:2 D6:2 B5:2 G5:2 E5:4|E5:2 G5:2 C6:2 B5:2 A5:2 G5:2 E5:4',
     b='G5:1 A5:1 G5:2 E5:2 G5:2 C6:2 B5:2 G5:4|A5:1 B5:1 A5:2 F#5:2 A5:2 D6:2 C6:2 A5:4|B5:2 D6:2 B5:1 A5:1 G5:2 B5:2 D6:2 G6:4|G6:2 E6:2 B5:2 E6:2 D6:2 B5:2 G5:4',
     c='E5:1 G5:1 C6:2 G5:2 C6:2 E6:2 D6:2 C6:4|F#5:1 A5:1 D6:2 A5:2 D6:2 F#6:2 E6:2 D6:4|B5:1 C6:1 D6:2 B5:2 D6:2 G6:2 D6:2 B5:4|A5:2 G5:2 A5:2 B5:2 G5:8',q=CB2,
     d='G5:1 A5:1 B5:1 A5:1 G5:2 D5:2 B5:2 D6:2 B5:4|A5:1 B5:1 A5:1 F#5:1 D5:2 F#5:2 A5:2 D6:2 A5:4|B5:1 C6:1 B5:1 G5:1 E5:2 G5:2 B5:2 E6:2 B5:4|C6:1 D6:1 C6:1 G5:1 E5:2 G5:2 C6:2 D6:2 E6:4',end='B4+D5+G5')
    return isle('trade','Trade Wind Skank',94,[('i','uke',0,G1),('a','steel',1,G1),('d','uke',1,G1),('b','both',3,G2),('c','both',3,G3),('q','conga',2,G1),('a','steel',2,G1),('d','pan',4,G1),('b','both',4,G2),('c','both',4,G3)],M_)
def lava():
    M_=dict(i='A4:2 C5:2 E5:2 A5:2 E5:2 C5:2 E5:4|G4:2 B4:2 D5:2 G5:2 D5:2 B4:2 D5:4|A4:2 C5:2 F5:2 A5:2 F5:2 C5:2 F5:4|G#4:2 B4:2 E5:2 G#5:2 E5:2 B4:2 E5:4',
     a='A5:3 C6:1 B5:2 A5:2 E5:2 r:2 A5:1 B5:1 C6:2|G5:3 B5:1 A5:2 G5:2 D5:2 r:2 G5:1 A5:1 B5:2|F5:2 A5:2 C6:2 A5:2 F5:1 A5:1 C6:2 A5:4|E5:2 G#5:2 B5:2 E6:2 D6:2 B5:2 G#5:4',
     b='C6:2 r:1 C6:1 C6:2 A5:2 C6:2 F6:2 C6:4|D6:2 r:1 D6:1 D6:2 B5:2 D6:2 G6:2 D6:4|E6:2 D6:1 C6:1 A5:2 C6:2 E6:2 D6:2 C6:4|A5:1 B5:1 C6:2 E6:2 C6:2 A5:2 G5:2 A5:4',
     c='F5:1 G5:1 A5:2 C6:2 F6:2 E6:2 D6:2 C6:4|G5:1 A5:1 B5:2 D6:2 G6:2 F6:2 E6:2 D6:4|E6:1 E6:1 C6:2 A5:2 C6:2 E6:2 G6:2 E6:4|E6:2 D6:2 B5:2 G#5:2 B5:2 D6:2 E6:4',q=CB1,d=CB2,end='A4+C5+E5+A5')
    return isle('lava','Lava Rock Steady',100,[('i','uke',0,A1),('a','mel',1,A1),('a','mel',3,A1),('b','horns',3,A2),('c','horns',3,A3),('q','conga',2,A1),('a','mel',2,A1),('d','conga',2,A1),('b','both',4,A2),('c','both',4,A3),('a','pan',4,A1)],M_,.12,True)
def sunset():
    M_=dict(i='A4:1 C5:1 E5:2 A5:2 E5:2 C5:2 E5:2 A5:4|F4:1 A4:1 C5:2 F5:2 C5:2 A4:2 C5:2 F5:4|G4:1 C5:1 E5:2 G5:2 E5:2 C5:2 E5:2 G5:4|G4:1 B4:1 D5:2 G5:2 D5:2 B4:2 D5:2 G5:4',
     a='A5:3 A5:3 C6:2 A5:3 E5:3 G5:2|F5:3 F5:3 A5:2 C6:3 A5:3 F5:2|G5:3 G5:3 C6:2 E6:3 D6:3 C6:2|B5:3 B5:3 D6:2 B5:3 G5:3 B5:2',
     b='E6:3 D6:1 C6:2 A5:2 C6:3 D6:1 E6:4|C6:3 A5:1 F5:2 A5:2 C6:3 D6:1 C6:4|E6:3 D6:1 C6:2 G5:2 C6:3 E6:1 G6:4|D6:3 B5:1 G5:2 B5:2 D6:2 E6:2 D6:4',
     c='A5:1 B5:1 C6:1 D6:1 E6:4 C6:2 E6:2 A6:4|F5:1 G5:1 A5:1 B5:1 C6:4 A5:2 C6:2 F6:4|G5:1 A5:1 B5:1 C6:1 D6:2 E6:2 C6:2 D6:2 E6:4|G6:2 E6:2 D6:2 B5:2 D6:2 B5:2 G5:4',q=CB2,d=CB1,end='A4+C5+E5+A5')
    return isle('sunset','Sunset Riddim',98,[('i','uke',0,A4),('a','pan',4,A4),('a','pan',4,A4),('b','both',4,A4),('c','both',4,A4),('q','conga',2,A4),('i','steel',1,A4),('d','conga',2,A4),('b','both',4,A4),('c','both',4,A4),('a','both',4,A4)],M_,0,True)
def polish(s,pl,wet=.22,dl=3,fb=.34,g=1):
    pl=pl+delay(pl,s.st*dl,fb,3)*.45+reverb(pl,1.7)*wet;return pl*g
def glitter():
    s=Song('glitter','Glitter Bomb','Disco house',124,56);K=kit(kick(48,180,.16,.7),snare(200,.14,1200,.9),hat(.024,8000),hat(.13,7500),(1.0,.6,.17,.2,.18),.4)
    T3={'Am':[57,60,64,67],'Dm':[57,60,62,65],'G':[55,59,62,65],'C':[55,59,60,64]};R={'Am':33,'Dm':38,'G':31,'C':36};P=['Am','Dm','G','C']
    rf='A4:2 A4:1 C5:1 r:2 D5:2 E5:2 r:2 D5:2 C5:2|A4:2 A4:1 D5:1 r:2 F5:2 E5:2 r:2 D5:2 A4:2|G4:2 G4:1 B4:1 r:2 D5:2 F5:2 r:2 D5:2 B4:2|C5:2 C5:1 E5:1 r:2 G5:2 E5:2 D5:2 C5:2 B4:2'
    h1='E5:3 E5:3 G5:2 A5:4 E5:4|F5:3 F5:3 A5:2 D6:4 A5:4|G5:3 G5:3 B5:2 D6:4 B5:4|C6:2 B5:2 G5:2 E5:2 G5:8';h2='A5:2 C6:2 E6:2 C6:2 A5:2 C6:2 D6:2 C6:2|A5:2 D6:2 F6:2 D6:2 A5:4 D6:4|B5:2 D6:2 G6:2 D6:2 B5:2 A5:2 G5:4|E6:4 D6:2 C6:2 G5:8'
    h3='E6:3 E6:3 D6:2 C6:2 D6:2 E6:4|F6:3 F6:3 E6:2 D6:2 C6:2 A5:4|D6:3 D6:3 B5:2 G5:2 B5:2 D6:4|C6:1 D6:1 E6:2 G6:4 E6:2 D6:2 C6:4'
    def clv(p,d,ms):
        n=int((d*s.st*.8+.03)*SR);x=np.tanh(3*filt(string(ms[0],False,2)[:n],'high',350));t=np.arange(n)/SR;s.add('pl',p,x*np.clip((n/SR-t)/.02,0,1)*np.minimum(t/.0008,1),.5,-.1)
    def stg(p,d,ms):
        for o,g in((0,.055),(12,.03)):supersaw(s,'pl',p,d*.95,[ms[0]+o],g*1.7,5500,.006,.1)
        syn(s,'pl',p,d,ms,.09,3500)
    vb=lambda p,d,m_:bell(s,'pl',p,d,m_,.42,0,.35)
    for b,t,f,h in((0,rf,clv,0),(4,rf,clv,0),(8,h1,stg,0),(12,h1,stg,0),(16,h2,stg,1),(20,h3,stg,1),(24,rf,clv,0),(28,h2,vb,0),(32,h1,vb,0),(36,h2,stg,1),(40,h3,stg,1),(44,rf,clv,1),(48,h2,stg,1),(52,h3,stg,1)):s.play(s.seq(b,t),f,h)
    for b in range(56):
        c=P[b%4];r=R[c];hot=16<=b<24 or b>=36;br=28<=b<36
        if b>=4 and not br:
            for i in range(8):subbass(s,b*16+i*2,r+(12 if i%2 else 0),1.7,.4,1.8)
        elif br:subbass(s,b*16,r,14,.3)
        for p in((2,6,10,14) if not br else (0,)):piano(s,'ch',b*16+p,2 if not br else 14,[q+12 for q in T3[c]],.1)
        supersaw(s,'pad',b*16,16,T3[c],.02 if hot else .028,2600 if hot else 1400,.05,.2)
        if br and b<32:D(s,b,K,h='x...x...x...x...')
        elif br:D(s,b,K,k='x...x...x...x...' if b<35 else 'x.x.x.x.xxxx....',s='....x.......x...' if b<34 else 'x.x.x.x.xxxxxxxx')
        else:D(s,b,K,k='x...x...x...x...',s=('....x.......x...' if b%4!=3 else '....x.....x.x.xx') if b>=4 else '',o='..x...x...x...x.',h='x-x-x-x-x-x-x-x-' if b>=8 else '')
        if b in(15,35):riser(s,b)
        if b in(8,16,24,36,44,48):D(s,b,K,c='x');boom(s,b)
    s.play([(896,12,[69,76,81])],stg,1);subbass(s,896,33,12);D(s,56,K,k='x',c='x')
    B=s.bus;back=B['dr']*.62+duck(s,B['bass'],.6,.12)*.75+duck(s,B['pad'],.6,.15)*1.1+duck(s,B['ch'],.3,.1)*.85+reverb(B['rv'],.8)*.4+duck(s,reverb(B['pad']+B['ch'],1.8),.5,.15)*.25+B['fx'];return s,back,polish(s,B['pl'],g=1.4)
def solar():
    s=Song('solar','Solar Drift','Trance',136,60);K=basic();T3={'Em':[55,59,64],'C':[55,60,64],'G':[55,59,62],'D':[54,57,62]};R={'Em':28,'C':36,'G':31,'D':26};P=['Em','C','G','D']
    ar='E5:2 B4:1 E5:1 G5:2 E5:2 B5:2 G5:2 E5:2 G5:2|E5:2 C5:1 E5:1 G5:2 E5:2 C6:2 G5:2 E5:2 G5:2|D5:2 B4:1 D5:1 G5:2 D5:2 B5:2 G5:2 D5:2 G5:2|D5:2 A4:1 D5:1 F#5:2 D5:2 A5:2 F#5:2 D5:2 F#5:2'
    l1='B5:6 A5:2 G5:4 F#5:4|E5:6 G5:2 C6:8|B5:6 A5:2 G5:4 D5:4|F#5:4 A5:4 D6:8';l2='E6:6 D6:2 B5:4 G5:4|C6:6 D6:2 E6:4 G6:4|D6:6 B5:2 G5:4 B5:4|A5:4 D6:4 F#6:8'
    l3='B5:3 E6:3 B5:2 G5:2 B5:2 E6:4|C6:3 E6:3 C6:2 G5:2 C6:2 E6:4|B5:3 D6:3 B5:2 G5:2 B5:2 G6:4|A5:3 D6:3 A5:2 F#5:2 A5:2 F#6:4'
    def big(p,d,ms):supersaw(s,'pl',p,d*.96,[ms[0]],.085,6500,.005,.14,(-.14,-.06,.04,.13));supersaw(s,'pl',p,d*.96,[ms[0]-12],.04,3000,.005,.14)
    pk=lambda p,d,m_:bell(s,'pl',p,d,m_,.42,.2 if (p//2)%2 else -.2,.22);pn=lambda p,d,m_:piano(s,'pl',p,d+3,m_,.42)
    for b,t,f,h in((0,ar,pk,0),(4,ar,pk,0),(8,l1,pn,0),(12,ar,pk,0),(16,l1,big,1),(20,l3,big,1),(24,l2,big,1),(28,l3,big,1),(32,l1,pn,0),(36,l2,pn,0),(40,ar,pk,0),(44,l1,big,1),(48,l3,big,1),(52,l2,big,1),(56,ar,pk,0)):s.play(s.seq(b,t),f,h)
    for b in range(60):
        c=P[b%4];r=R[c];r=r+12 if r<28 else r;hot=16<=b<32 or 44<=b<56;br=32<=b<44
        supersaw(s,'pad',b*16,16,T3[c]+([q+12 for q in T3[c]] if hot else []),.02 if hot else .036,3200 if hot else 1100+(b%16)*60,.06,.25)
        if hot or 4<=b<8 or 12<=b<16:
            for i in range(4):
                for o in(1,2,3):subbass(s,b*16+i*4+o,r+(12 if o==2 and hot else 0),.8,.34,2)
        elif b>=8:subbass(s,b*16,r,14,.26)
        if hot:
            for i in range(16):
                if i%4:bell(s,'ch',b*16+i,1,[T3[c][i%3]+24],.05,.5 if i%2 else -.5,.1)
        if b in(15,43):D(s,b,K,s='x.x.x.x.xxxxxxxx',k='x...x...x...');riser(s,b-1,2)
        elif br and b>=40:D(s,b,K,k='x...x...x...x...',s='x...x...x...x...' if b<42 else 'x.x.x.x.x.x.x.x.')
        elif br or b<4:D(s,b,K,h='..x...x...x...x.')
        else:D(s,b,K,k='x...x...x...x...',s='....x.......x...' if hot or b>=12 else '',o='..x...x...x...x.',h='x-x-x-x-x-x-x-x-' if hot else '')
        if b in(8,16,24,32,44,52,56):D(s,b,K,c='x');boom(s,b)
    s.play([(960,14,[64,71,76])],big,1);subbass(s,960,28,14);D(s,60,K,k='x',c='x')
    B=s.bus;back=B['dr']*.6+duck(s,B['bass'],.35,.07)*.8+duck(s,B['pad'],.65,.16)*1.15+duck(s,B['ch'],.4,.1)+reverb(B['rv'],1)*.4+duck(s,reverb(B['pad'],2.4),.5,.16)*.35+B['fx'];return s,back,polish(s,B['pl'],.28,3,.38)
def thunder():
    s=Song('thunder','Thunder Alley','Punk rock',168,72);K=kit(kick(54,200,.11,1.0),snare(215,.14,1200,1.0),hat(.03,6800),hat(.14,5800),(1.0,.82,.2,.18,.26),.3);pw=lambda q:[q,q+7,q+12]
    def strum(tag,p,d,qs,mute=False,g=1,seeds=(0,1)):
        for side,sd in enumerate(seeds):
            for q in qs:
                y=string(q,mute,sd);n=min(len(y),int((d*s.st+.02)*SR));y=y[:n].copy();r=int(.018*SR);y[-r:]*=np.linspace(1,0,r);b=s.b(tag);i=int(round((PRE+s.T(p))*SR));b[side,i:i+n]+=y*g
    rf=lambda p,d,m_:strum('pr',p,d,pw(m_[0]),m_[0]<=45 and d<=2,1.25 if m_[0]<=45 else 1)
    def ld(p,d,ms):
        q=ms[0];L=d*s.st;n=int((L+.05)*SR);t=np.arange(n)/SR;f=hz(q)*(1+.007*np.sin(2*np.pi*5.8*t)*np.clip((t-.2)/.2,0,1));ph=np.cumsum(f)/SR
        for w,g in((1,.5),(1.498 if d>=4 else 1.0,.2)):s.add('ld',p,(sum(np.sin(2*np.pi*k*ph*w+.4*k)/k**.9*np.exp(-t*.35*k) for k in range(1,11))+.5*filt(rng.normal(size=n),'high',1500)*np.exp(-t/.006))*env(n,.002,1.5,.6,.05,L*.96),g)
    RA='A2:2 A2:2 C3:2 D3:2 A2:2 A2:2 E3:2 D3:2|A2:2 A2:2 C3:2 D3:2 G3:4 E3:4|A2:2 A2:2 C3:2 D3:2 A2:2 A2:2 E3:2 D3:2|C3:2 C3:2 D3:2 D3:2 E3:4 G3:4'
    L1='A5:4 C6:2 D6:2 E6:4 D6:4|C6:6 A5:2 F5:4 A5:4|G5:4 A5:2 C6:2 E6:4 C6:4|D6:4 B5:4 G5:8';L2='E6:3 E6:3 D6:2 C6:4 A5:4|C6:3 C6:3 D6:2 C6:4 A5:4|E6:3 G6:3 E6:2 C6:4 G5:4|D6:2 E6:2 D6:2 B5:2 G5:8'
    SO='A5:2 C6:2 D6:2 E6:2 D6:2 C6:2 A5:4|A5:2 C6:2 F6:2 E6:2 C6:2 A5:2 C6:4|G5:2 C6:2 E6:2 G6:2 E6:2 D6:2 C6:4|B5:2 D6:2 G6:2 D6:2 B5:2 A5:2 G5:4'
    CHd=['Am','F','C','G'];Rt={'Am':45,'F':41,'C':48,'G':43}
    for b,t,f,h in((0,RA,rf,0),(4,RA,rf,0),(8,RA,rf,0),(12,RA,rf,0),(16,L1,ld,1),(20,L2,ld,1),(24,L1,ld,1),(28,L2,ld,1),(32,RA,rf,0),(36,RA,rf,0),(40,SO,ld,1),(44,SO,ld,1),(48,L1,ld,0),(52,L1,ld,0),(56,L2,ld,1),(60,L1,ld,1),(64,L2,ld,1),(68,SO,ld,1)):s.play(s.seq(b,t),f,h)
    for b in range(72):
        ch=(16<=b<32 or 40<=b<72);soft=48<=b<56;r=Rt[CHd[b%4]]
        if ch:
            for j in range(8):
                if soft:
                    if j%4==0:strum('rg',b*16+j*2,8,pw(r),False,.7,(2,3))
                else:strum('rg',b*16+j*2,2,pw(r),False,.9,(2,3))
                subbass(s,b*16+j*2,r-12,1.8,.32,2.4)
        elif b>=4:
            for p,d,m_ in s.seq(b-b%4,RA):
                if p//16==b:subbass(s,p,m_[0]-12,d*.9,.32,2.4)
        if b<4:P=dict(h='x...x...x...x...') if b<3 else dict(a='x.x.....',b='....x.x.',d='........x.x.xxxx')
        elif soft:P=dict(k='x.......x.x.....',s='........x.......' if b<55 else 'x.x.x.x.xxxxxxxx',o='x...x...x...x...')
        elif b%8==7:P=dict(k='x...x...x...x...',s='....x...x.x.xxxx')
        else:P=dict(k='x...x.x.x...x.x.' if ch else 'x.x...x.x.x...x.',s='..x...x...x...x.' if 40<=b<48 or b>=68 else '....x.......x...',o='x...x...x...x...' if ch else '',h='' if ch else 'x.x.x.x.x.x.x.x.')
        if b in(4,8,16,20,24,28,32,40,44,56,60,64,68):P['c']='x'
        s.drums(b,P,K)
    e=72*16;s.play([(e,14,[81])],ld,1);strum('rg',e,16,pw(45),seeds=(2,3));subbass(s,e,33,14);s.drums(72,dict(k='x',c='x',s='x'),K)
    B=s.bus;f_=lambda k,dr:np.array([amp(B[k][c],dr) for c in(0,1)]);ld_=np.array([amp(B['ld'][c],2.4,200,5400) for c in(0,1)]);ld_=ld_+delay(ld_,s.st*4,.28,3)*.5+reverb(ld_,1.3)*.22
    return s,B['dr']*.62+B['bass']*.7+f_('rg',3.2)*.19+reverb(B['rv'],.7,7000)*.45+reverb(B['dr'],.5)*.06,f_('pr',3.2)*.42+ld_*.42
def corner():
    s=Song('corner','Corner Store','Boom bap',92,40,.3);lp=lambda x,f:filt(x,'low',f);K=kit(lp(kick(52,120,.16,.5),4000),lp(snare(190,.13,900,1.0),8000),lp(hat(.028,6000),11000),hat(.11,6000),(1.15,.8,.2,.16,.12),.3)
    T3={'Dm':[53,57,60,64],'Bb':[50,53,57,60],'Gm':[50,53,55,58],'A':[49,52,55,58]};R={'Dm':38,'Bb':34,'Gm':31,'A':33};P=['Dm','Bb','Gm','A']
    a='D5:2 F5:1 A5:1 C6:2 A5:2 r:2 G5:2 F5:2 D5:2|D5:2 F5:1 Bb5:1 D6:2 Bb5:2 r:2 A5:2 F5:4|G5:2 Bb5:1 D6:1 F6:2 D6:2 r:2 C6:2 Bb5:2 G5:2|A5:2 C#6:2 E6:4 C#6:2 A5:2 E5:4'
    h='D6:3 C6:1 A5:4 F5:2 G5:2 A5:4|D6:3 C6:1 Bb5:4 F5:2 A5:2 Bb5:4|D6:3 F6:1 D6:2 C6:2 Bb5:2 G5:2 Bb5:4|C#6:2 E6:2 G6:2 E6:2 C#6:4 A5:4';q='A5:1 C6:1 D6:2 r:4 A5:1 C6:1 D6:2 F6:4|F5:1 Bb5:1 D6:2 r:4 D6:1 C6:1 Bb5:2 F5:4|G5:1 Bb5:1 D6:2 r:4 G5:1 Bb5:1 D6:2 G6:4|E6:1 D6:1 C#6:2 A5:2 E5:2 A5:2 C#6:2 E6:4'
    keys=lambda p,d,m_:(piano(s,'pl',p,d+1,m_,.4),bell(s,'pl',p,d,m_,.12,0,.3));hn=lambda p,d,m_:horns(s,p,d,m_,.14);vb=lambda p,d,m_:bell(s,'pl',p,d,m_,.42,0,.4)
    for b,t,f,x in((0,a,keys,0),(4,a,keys,0),(8,a,keys,0),(12,h,hn,1),(16,q,vb,0),(20,h,hn,1),(24,a,vb,0),(28,q,keys,0),(32,h,hn,1),(36,h,hn,1)):s.play(s.seq(b,t),f,x)
    for b in range(40):
        c=P[b%4];r=R[c];hot=12<=b<16 or 20<=b<24 or b>=32;br=24<=b<28
        for p,d in((0,5),(6,2),(10,5)):piano(s,'ch',b*16+p,d,T3[c],.12)
        if b>=4 and not br:
            for p,o,d in((0,0,3),(3,0,2),(7,12,1),(8,0,2),(10,7,3),(14,5 if b%2 else 10,2)):subbass(s,b*16+p,r+o,d,.46,1.5)
        elif b>=4:subbass(s,b*16,r,12,.35)
        if hot:supersaw(s,'pad',b*16,16,[q_+12 for q_ in T3[c][:3]],.016,2200,.05,.2)
        if b<2:pass
        elif b<4:D(s,b,K,h='x.o.x.o.x.o.x.o.')
        elif br:D(s,b,K,k='x.......x.......' if b<27 else 'x...x...',h='x.o.x.o.x.o.x.o.',s='' if b<27 else '........x.x.xoxx')
        else:D(s,b,K,k='x.o....x.xx.....' if b%2 else 'x......x..x..o..',s='....x..-.-..x...' if b%4!=3 else '....x..-.x..x.ox',h='x-oxx-o-x-oxx-o-',o='..............x.' if b%2 else '')
        if b in(4,12,20,32,36):D(s,b,K,c='o')
    s.play([(640,10,[69,74,77])],keys,1);subbass(s,640,38,12);D(s,40,K,k='x',c='o')
    B=s.bus;n=s.n;cr=np.zeros(n);ix=rng.integers(0,n,int(n/SR*7));cr[ix]=rng.uniform(-1,1,len(ix))**3;back=B['dr']*.72+duck(s,B['bass'],.35,.1)*.8+duck(s,B['ch'],.3,.14)*.95+duck(s,B['pad'],.4,.14)+reverb(B['rv'],.6)*.35+reverb(B['ch'],1.4)*.15+filt(cr,'high',900)*.3
    return s,back*np.clip((n-np.arange(n))/(2.2*SR),0,1),polish(s,B['pl'],.2,3,.3)
if __name__=='__main__':
    ks=sys.argv[1:] or ['salt','trade','lava','sunset','glitter','solar','thunder','corner'];out=json.load(open(HERE+'build/m4.json')) if M.os.path.exists(HERE+'build/m4.json') else []
    for k in ks:
        r=render(globals()[k]);out=[o for o in out if o['key']!=r['key']]+[r];json.dump(out,open(HERE+'build/m4.json','w'))
