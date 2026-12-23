import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/';os.makedirs(HERE+'build',exist_ok=True)
from music import *
import music as M, sys
rng=M.rng
def bufadd(s,tag,p,xL,xR,g):
    b=s.b(tag);i=int(round((PRE+s.T(p))*SR));k=min(len(xL),s.n-i);b[0,i:i+k]+=xL[:k]*g;b[1,i:i+k]+=xR[:k]*g
def supersaw(s,tag,p,d,qs,g,cut=2500,a=.01,r=.15,dets=(-.12,-.05,.03,.11)):
    L=d*s.st;n=int((L+r)*SR);x=np.zeros((2,n))
    for q in qs:
        for i,dt in enumerate(dets):x[i%2]+=saw(hz(q+dt),n,rng.random())
    e=env(n,a,9,1,r,L);bufadd(s,tag,p,filt(x[0],'low',cut)*e,filt(x[1],'low',cut)*e,g)
def subbass(s,p,q,d,g=.4,drive=1.5,rel=.05):
    n=int((d*s.st+rel)*SR);t=np.arange(n)/SR;f=hz(q)
    s.add('bass',p,(np.tanh(drive*np.sin(2*np.pi*f*t))+.2*filt(saw(f,n),'low',900))*env(n,.003,.6,.7,rel,d*s.st*.95),g)
def bell(s,tag,p,d,qs,g=.3,pan=0,dec=.55):
    for q in qs:
        n=int(dec*3.2*SR);t=np.arange(n)/SR;f=hz(q)
        x=np.sin(2*np.pi*f*t+1.1*np.exp(-t/.1)*np.sin(2*np.pi*f*3.5*t))*np.exp(-t/dec)+.25*np.sin(2*np.pi*f*2.76*t)*np.exp(-t/.12)
        s.add(tag,p,x*np.minimum(t/.0015,1),g,pan)
def piano(s,tag,p,d,qs,g=.2):
    for j,q in enumerate(qs):
        L=d*s.st;n=int((L+.3)*SR);t=np.arange(n)/SR;f=hz(q)
        x=sum(np.sin(2*np.pi*f*k*np.sqrt(1+.0004*k*k)*t)/k**1.25*np.exp(-t*(.9+.55*k)) for k in range(1,10) if f*k<15000)+.12*filt(rng.normal(size=n),'low',2500)*np.exp(-t/.008)
        s.add(tag,p,x*np.minimum(t/.001,1)*np.clip(1-(t-L)/.25,0,1),g,(j-len(qs)/2)*.15)
def syn(s,tag,p,d,qs,g=.17,cut=3000):
    for q in qs:
        L=d*s.st*.95;n=int((L+.15)*SR);t=np.arange(n)/SR;f=hz(q);x=saw(f*1.004,n,.1,.005)+saw(f*.996,n,.6,.005)
        s.add(tag,p,(filt(x,'low',cut)+.9*filt(x,'low',7500)*np.exp(-t/.07))*env(n,.003,.3,.7,.1,L),g)
def basic(kitargs=None):
    return kit(kick(48,170,.16),snare(190,.16,1000,.9),hat(.028),hat(.12),(.95,.62,.17,.13,.17),.45)
def D(_s,_b,_K,**p): _s.drums(_b,p,_K)
# ---- 4 funk
def funk():
    s=Song('strut','Sunday Strut','Funk',108,50,.12);K=kit(kick(55,150,.11,.8),snare(215,.11,1400,.9),hat(.022,8000),hat(.12,7000),(.95,.62,.2,.17,.2),.2)
    clav={}
    def cl(p,d,ms):
        for q in ms:
            n=int((d*s.st*.8+.03)*SR);x=string(q,False,2)[:n]*1.0;x=np.tanh(3*filt(x,'high',350));t=np.arange(n)/SR
            s.add('pl',p,x*np.clip((d*s.st*.8+.03-t)/.02,0,1)*np.minimum(t/.0008,1),.5,-.15)
    def brass(p,d,ms):
        q=ms[-1];L=d*s.st*.85;n=int((L+.07)*SR);t=np.arange(n)/SR
        for i,(iv,pan) in enumerate(((0,-.3),(0.04,.3),(-12,0),(-5 if d>=3 else 0,.15))):
            x=saw(hz(q+iv),n,rng.random(),.004);y=filt(x,'low',1500)*.7+filt(x,'low',5200)*(np.exp(-t/.12)*.8+.25)
            s.add('pl',p,y*env(n,.006,.2,.75,.06,L),.13,pan)
    def slap(p,q,d,g=1):
        n=int((d*s.st+.02)*SR);x=string(q,False,3)[:n];t=np.arange(n)/SR
        s.add('bass',p,(np.tanh(2.2*x)*.6+.8*np.sin(2*np.pi*hz(q)*t)*np.exp(-t/.4))*np.clip((n/SR-t)/.015,0,1)*np.minimum(t/.001,1),.5*g)
    C1='E4:2 E4:1 G4:1 r:1 E4:1 D4:2 E4:2 r:2 G4:1 A4:1 B4:2|E4:2 E4:1 G4:1 r:1 E4:1 D4:2 B3:2 r:2 D4:2 E4:2|A4:2 A4:1 B4:1 r:1 A4:1 G4:2 A4:2 r:2 E4:1 G4:1 A4:2|A4:2 A4:1 C#5:1 r:1 A4:1 G4:2 E4:2 r:2 D4:2 B3:2'
    B1='B4:3 D5:1 E5:4 r:2 E5:2 D5:2 B4:2|G5:4 E5:4 D5:3 B4:5|C#5:3 E5:1 G5:4 r:2 G5:2 E5:2 C#5:2|A5:4 G5:4 E5:8|G5:2 G5:2 E5:4 G5:2 A5:2 B5:4|A5:2 F#5:2 D#5:4 F#5:4 B4:4|E5:3 G5:1 B5:4 A5:2 G5:2 E5:4|E5:8 r:8'
    B2='E5:1 G5:1 A5:2 B5:4 A5:2 G5:2 E5:4|D5:1 E5:1 G5:2 E5:4 D5:2 B4:2 D5:4|E5:1 G5:1 A5:2 C#6:4 B5:2 A5:2 G5:4|A5:2 G5:2 E5:2 C#5:2 E5:8|B5:3 B5:3 G5:2 E5:4 G5:4|A5:3 A5:3 F#5:2 D#5:4 B4:4|E5:2 G5:2 B5:2 D6:2 B5:2 A5:2 G5:4|E5:8 r:8'
    ch={'E':([64,67,71,74],28),'A':([61,64,67,71],33),'C':([64,67,71,72],24+12),'B':([63,66,69,71],35)};CV='EEAA';CB='EEAACBEE'
    form=[('E',0)]*0
    def bass(b,c):
        r=ch[c][1]
        for p,q,d,g in((0,r,3,1),(3,r+12,1,.7),(6,r,2,.9),(8,r+10,2,.8),(10,r+12,2,.9),(13,r+7,1,.7),(14,r+10,2,.8)):slap(b*16+p,q,d,g)
    def gtr(b,c):
        for i,v in enumerate('x.-xx.-.x.-xx-x.'):
            if v!='.':
                for q in ch[c][0][1:]:
                    x=string(q+12,True,4)[:int((.09 if v=='x' else .03)*SR)];s.add('ch',b*16+i,x*np.linspace(1,0,len(x)),.22 if v=='x' else .1,.45)
    def sect(b0,txt,fn,hot,cs):
        s.play(s.seq(b0,txt),fn,hot)
        for i in range(len(txt.split('|'))):
            c=cs[i%len(cs)];b=b0+i
            if b>=2:bass(b,c)
            if b>=4:gtr(b,c);supersaw(s,'pad',b*16,15,ch[c][0],.022,1600,.05)
    sect(0,C1,cl,0,CV);sect(4,C1,cl,0,CV);sect(8,C1,cl,0,CV);sect(12,B1,brass,1,CB);sect(20,C1,cl,0,CV);sect(24,C1,cl,0,CV);sect(28,B2,brass,1,CB)
    s.play(s.seq(36,'E5:2 r:6 E5:1 G5:1 E5:2 r:4|A5:2 r:6 A5:1 B5:1 A5:2 r:4|E5:2 r:2 G5:2 r:2 A5:2 r:2 B5:4|D#5:2 F#5:2 A5:2 B5:2 D#6:8'),brass,1);sect(40,B1,brass,1,CB)
    s.play(s.seq(48,C1.split('|')[0]+'|E4:2 G4:2 A4:2 B4:2 E5:8'),cl);bass(48,'E');bass(49,'E');s.play([(800,8,[64,76])],brass,1);slap(800,28,10);D(s,50,K,k='x',c='x')
    for b in range(50):
        if b<2:D(s,b,K,h='x.x.x.x.x.x.x.x.')
        elif b in(3,11,19,27,39,47):D(s,b,K,k='x..x....x.......',s='....x..o....x.xx',h='x-x-x-x-x-......')
        elif 36<=b<39:D(s,b,K,k='x...x...x...x...',o='..x...x...x...x.',s='....x.......x...')
        else:D(s,b,K,k='x..x..x...x..-..',s='....x..-.-..x..-',h='x-x-x-x-x-x-x-..',o='..............x.')
        if b in(4,12,20,28,40):D(s,b,K,c='x')
    B=s.bus;back=B['dr']*.66+duck(s,B['bass'],.3,.08)*.62+B['ch']*.8+B['pad']+reverb(B['rv'],.5)*.4+reverb(B['ch'],.5)*.1
    pl=B['pl'];return s,back,(pl*.9+reverb(pl,.9)*.16)*1.3
# ---- 5 drum and bass
def dnb():
    s=Song('night','Night Courier','Drum and bass',172,72);K=kit(kick(56,200,.09,.9),snare(225,.12,1300,1.0),hat(.02,8500),hat(.09,7500),(1.0,.72,.2,.16,.2),.3)
    T3={'Fm':[53,56,60],'Db':[53,56,61],'Ab':[51,56,60],'Eb':[51,55,58]};R={'Fm':29,'Db':25,'Ab':32,'Eb':27}
    P=['Fm','Fm','Db','Db','Ab','Ab','Eb','Fm'];prog=[P[i%8] for i in range(72)]
    m1='F5:6 G5:2 Ab5:4 C6:4|Bb5:6 Ab5:2 G5:8|F5:6 G5:2 Ab5:4 Eb5:4|Db5:4 F5:4 Ab5:8|C6:6 Bb5:2 Ab5:4 G5:4|Ab5:6 G5:2 Eb5:8|G5:4 Ab5:4 Bb5:4 G5:4|F5:12 r:4'
    m2='F5:3 F5:3 Ab5:2 G5:4 F5:4|C6:3 C6:3 Bb5:2 Ab5:4 G5:4|Db5:3 F5:3 Ab5:2 F5:4 Ab5:4|Bb5:3 Ab5:3 F5:2 Db5:8|Eb5:3 Ab5:3 C6:2 Bb5:4 Ab5:4|C6:3 Eb6:3 C6:2 Ab5:8|Bb5:3 G5:3 Eb5:2 G5:4 Bb5:4|F5:4 Ab5:4 C6:8'
    m3='F5:4 C6:4 Ab5:4 C6:4|F5:4 C6:4 G5:4 C6:4|Db5:4 Ab5:4 F5:4 Ab5:4|Db5:4 Ab5:4 Bb5:4 Ab5:4|Eb5:4 C6:4 Ab5:4 C6:4|Eb5:4 Bb5:4 Ab5:4 G5:4|Eb5:4 G5:4 Bb5:4 Eb6:4|C6:8 Ab5:8'
    ld=lambda p,d,ms:(syn(s,'pl',p,d,ms,.16,3500),syn(s,'pl',p,d,[ms[0]-12],.08,2000));bl=lambda p,d,ms:bell(s,'pl',p,d,ms,.42);pn=lambda p,d,ms:piano(s,'pl',p,d+3,ms,.42)
    s.play(s.seq(0,m3),bl);s.play(s.seq(8,m1),bl);s.play(s.seq(16,m2),ld,1);s.play(s.seq(24,m2),ld,1);s.play(s.seq(32,m1),pn);s.play(s.seq(40,m3),pn);s.play(s.seq(48,m2),ld,1);s.play(s.seq(56,m1),ld,1);s.play(s.seq(64,m3),bl)
    s.play([(72*16,14,[65,72])],ld,1);subbass(s,1152,29,14,.5);D(s,72,K,k='x',c='x')
    def reese(p,q,d):
        L=d*s.st;n=int((L+.03)*SR);t=np.arange(n)/SR;f=hz(q+12);x=saw(f*1.008,n)+saw(f*.992,n,.4)+saw(f*1.002,n,.7);y=np.tanh(1.3*filt(x,'low',650+0))+.25*filt(x,'low',2200)*(.5+.5*np.sin(2*np.pi*t/(s.st*6)))
        s.add('bass',p,(y*.55+.9*np.sin(np.pi*f*t))*env(n,.004,1,.85,.03,L),.4)
    for b,c in enumerate(prog):
        drop=16<=b<32 or 48<=b<64;supersaw(s,'pad',b*16,16,T3[c],.03 if drop else .042,1300 if not drop else 2200,.08,.3)
        if drop:
            for p,o,d in((0,0,5),(6,0,3),(10,0,3),(13,12 if b%2 else 7,3)):reese(b*16+p,R[c]+o,d)
        elif b>=8 and b<64:subbass(s,b*16,R[c]+12 if R[c]<28 else R[c],14,.32)
        if drop:D(s,b,K,k='x.........x.....' if b%4!=3 else 'x.....x...x.....',s='....x..-.-..x..-' if b%8!=7 else '....x..x..x.x.xx',h='x-o-x-o-x-o-x-o-',o='..............x.' if b%2 else '')
        elif 4<=b<8:D(s,b,K,h='x.o.x.o.x.o.x.o.')
        elif 8<=b<14:D(s,b,K,k='x.......x.......',h='x-o-x-o-x-o-x-o-',s='............x...')
        elif b in(14,46):D(s,b,K,s='x...x...x...x...')
        elif b in(15,47):D(s,b,K,s='x.x.x.x.xxxxxxxx',d='............x.x.')
        elif 40<=b<46:D(s,b,K,k='x...x...x...x...',h='..x...x...x...x.')
        elif 64<=b<70:D(s,b,K,k='x.........x.....',s='....x.......x...',h='x.o.x.o.x.o.x.o.')
        if b in(16,24,32,48,56,64):D(s,b,K,c='x')
    B=s.bus;back=B['dr']*.66+duck(s,B['bass'],.45,.07)*.85+duck(s,B['pad'],.5,.1)*1.2+reverb(B['rv'],.8)*.4+duck(s,reverb(B['pad'],2),.4,.1)*.3
    pl=B['pl'];pl=pl+delay(pl,s.st*6,.35,3)*.5+reverb(pl,1.8)*.25;return s,back,pl*.9
# ---- 6 trap
def trap():
    s=Song('marble','Marble Floors','Trap',140,56);K=kit(kick(50,190,.12,.7),snare(200,.1,1500,1.0),hat(.018,9000),hat(.14,8000),(.85,.7,.19,.15,.15),.35)
    P=['Gm','Gm','Eb','Eb','Cm','Cm','D','D'];T3={'Gm':[55,58,62],'Eb':[55,58,63],'Cm':[55,60,63],'D':[54,57,62]};R={'Gm':31,'Eb':27,'Cm':36,'D':26}
    m1='G5:4 Bb5:2 D6:2 C6:4 Bb5:4|A5:4 G5:4 D5:8|G5:4 Bb5:2 Eb6:2 D6:4 Bb5:4|C6:4 Bb5:4 G5:8|Eb5:2 G5:2 C6:4 Bb5:2 G5:2 C6:4|D6:4 C6:2 Bb5:2 G5:8|A5:2 A5:2 F#5:4 A5:2 C6:2 D6:4|F#5:4 A5:4 D6:8'
    m2='D6:3 D6:3 Bb5:2 G5:4 Bb5:4|C6:3 Bb5:3 A5:2 G5:8|Eb6:3 Eb6:3 D6:2 Bb5:4 G5:4|D6:3 C6:3 Bb5:2 G5:4 Bb5:4|C6:2 C6:2 D6:2 Eb6:2 D6:4 C6:4|Bb5:3 C6:3 D6:2 G5:8|A5:3 C6:3 D6:2 F#6:4 D6:4|G6:4 D6:4 A5:8'
    m3='G5:1 A5:1 Bb5:2 D6:4 G5:1 A5:1 Bb5:2 C6:4|A5:3 G5:3 F5:2 D5:8|G5:1 Bb5:1 Eb6:2 D6:4 Bb5:1 C6:1 Bb5:2 G5:4|C6:3 Bb5:3 G5:2 Eb5:8|C6:2 G5:2 Eb5:2 G5:2 C6:2 D6:2 Eb6:4|D6:3 C6:3 Bb5:2 G5:8|F#5:2 A5:2 C6:2 A5:2 D6:2 C6:2 A5:4|D6:4 F#6:4 D6:8'
    bl=lambda p,d,ms:bell(s,'pl',p,d,ms,.42,0,.4)
    def fl(p,d,ms):
        q=ms[0];L=d*s.st*.95;n=int((L+.12)*SR);t=np.arange(n)/SR;v=1+.006*np.sin(2*np.pi*5*t)*np.clip((t-.15)/.2,0,1);ph=2*np.pi*np.cumsum(hz(q)*v)/SR
        x=np.sin(ph)+.35*np.sin(2*ph)+.15*np.sin(3*ph)+.25*filt(rng.normal(size=n),'high',3000)*np.exp(-t/.03);s.add('pl',p,x*env(n,.008,.3,.75,.1,L),.3);bell(s,'pl',p,d,[q-12],.18,0,.3)
    for b,m_,f,h in((0,m1,bl,0),(8,m1,bl,0),(16,m2,fl,1),(24,m3,bl,0),(32,m1,fl,0),(40,m2,fl,1),(48,m3,bl,1)):s.play(s.seq(b,m_),f,h)
    s.play([(56*16,12,[67,79])],bl,1);D(s,56,K,k='x',c='x')
    def b8(p,q,d,to=None):
        L=d*s.st;n=int((L+.06)*SR);t=np.arange(n)/SR;f=hz(q)*np.ones(n)
        if to:f*=2**((to-q)/12*np.clip((t-L*.6)/.09,0,1))
        s.add('bass',p,np.tanh(2.4*np.sin(2*np.pi*np.cumsum(f*(1+.8*np.exp(-t/.012)))/SR))*np.exp(-t/1.1)*np.minimum(t/.002,1)*np.clip((L+.05-t)/.05,0,1),.55)
    b8(896,31,20)
    for b in range(56):
        c=P[b%8];r=R[c];r=r+12 if r<27 else r
        supersaw(s,'pad',b*16,16,T3[c],.036,1100,.1,.3)
        if b%2==0:piano(s,'ch',b*16,14,[q+12 for q in T3[c]],.09)
        if b>=8 and not 32<=b<36:
            b8(b*16,r,6);b8(b*16+7,r,3) if b%2 else b8(b*16+10,r,5,r+(5 if b%4==2 else -2))
            hp=['x-x-x-x-x-x-xxxx','x-x-x-xxx-x-x-x-','x-x-xxxxx-x-x-x-','x-x-x-x-x-xxxxxx'][b%4]
            D(s,b,K,k='x......x..x.....' if b%2 else 'x.........x..x..',s='........x.......' if b%8!=7 else '........x...x.xx',h=hp,o='..............x.' if b%4==1 else '')
        elif b>=4:D(s,b,K,h='x...x...x...x...',s='........x.......')
        if b in(8,16,24,36,40,48):D(s,b,K,c='x')
    B=s.bus;back=B['dr']*.68+duck(s,B['bass'],.25,.05)*.72+B['pad']*1.2+B['ch']+reverb(B['rv'],1.0)*.45+reverb(B['pad']+B['ch'],2.4)*.35
    pl=B['pl'];pl=pl+delay(pl,s.st*3,.33,4)*.5+reverb(pl,2.0)*.25;return s,back,pl*.9
# ---- 7 symphonic metal
def metal():
    s=Song('iron','Iron Overture','Symphonic metal',150,68);K=kit(kick(56,210,.09,1.1),snare(210,.16,1100,1.0),hat(.03,6500),hat(.16,5500),(.95,.8,.18,.16,.27),.45)
    pw=lambda q:[q,q+7,q+12]
    def strum(tag,p,d,qs,mute=False,g=1,seeds=(0,1)):
        for side,sd in enumerate(seeds):
            for q in qs:
                y=string(q,mute,sd);n=min(len(y),int((d*s.st+.02)*SR));y=y[:n].copy();r=int(.02*SR);y[-r:]*=np.linspace(1,0,r);b=s.b(tag);i=int(round((PRE+s.T(p))*SR));b[side,i:i+n]+=y*g
    def rf(p,d,ms):strum('pr',p,d,pw(ms[0]),ms[0]<=38 and d<=2,1.25 if ms[0]<=38 else 1)
    def strs(p,d,ms,g=.075,tag='pl'):
        for q in ms:
            for o,k in((0,1),(-12,.7)):
                for i,dt in enumerate((-.08,.0,.07)):
                    L=d*s.st*.92;n=int((L+.12)*SR);t=np.arange(n)/SR;x=saw(hz(q+o+dt),n,rng.random(),.005);x=filt(filt(x,'low',4200),'high',180)*env(n,.012 if d<=2 else .018,.5,.85,.1,L)*(1+.8*np.exp(-t/.03))
                    s.add(tag,p,x,g*k,(i-1)*.6)
    def lead(p,d,ms):
        strs(p,d,ms,.085)
        q=ms[0];L=d*s.st*.9;n=int((L+.06)*SR);t=np.arange(n)/SR;x=saw(hz(q-12),n,.2);s.add('pl',p,(filt(x,'low',1300)+filt(x,'low',3800)*np.exp(-t/.08))*env(n,.006,.3,.7,.05,L),.16)
    def choir(b,qs,g):
        for q in qs:
            n=int((16*s.st+.4)*SR)
            for i in range(3):
                x=saw(hz(q+rng.uniform(-.1,.1)),n,rng.random(),.006);y=sum(sosfilt(butter(1,[f*.85,f*1.15],'band',fs=SR,output='sos'),x)*a for f,a in((700,1),(1150,.6),(2700,.25)));s.add('pad',b*16,y*env(n,.1,9,1,.35,16*s.st),g,(i-1)*.7)
    P=['Dm','Bb','F','C','Dm','Gm','A','Dm'];T3={'Dm':[62,65,69],'Bb':[62,65,70],'F':[60,65,69],'C':[60,64,67],'Gm':[62,67,70],'A':[61,64,69]};R={'Dm':38,'Bb':46-12,'F':41,'C':36,'Gm':43,'A':45}
    TH='D5:6 E5:2 F5:4 A5:4|Bb5:6 A5:2 F5:8|A5:6 G5:2 F5:4 C5:4|E5:8 G5:8|D5:3 D5:3 F5:2 A5:4 D6:4|D6:4 C6:2 Bb5:2 G5:8|C#6:3 A5:3 E5:2 A5:4 C#6:4|D6:12 r:4'
    T2='D6:3 D6:3 C6:2 A5:4 F5:4|D6:2 C6:2 Bb5:4 F5:4 Bb5:4|C6:3 C6:3 A5:2 F5:4 A5:4|G5:2 A5:2 G5:2 E5:2 C5:4 E5:4|F5:2 E5:2 D5:2 F5:2 A5:4 D6:4|G5:2 A5:2 Bb5:2 D6:2 G6:4 D6:4|E6:3 C#6:3 A5:2 C#6:4 E6:4|F6:4 E6:4 D6:8'
    RF='D2:2 D2:2 D2:2 F2:2 D2:2 D2:2 G2:2 F2:2|D2:2 D2:2 D2:2 F2:2 Bb2:4 A2:4|D2:2 D2:2 D2:2 F2:2 D2:2 D2:2 G2:2 Ab2:2|G2:4 F2:4 E2:4 C3:4'
    OS={'Dm':'D5:2 A4:2 F5:2 A4:2 D5:2 A4:2 E5:2 A4:2','Bb':'D5:2 Bb4:2 F5:2 Bb4:2 D5:2 Bb4:2 E5:2 F5:2','F':'C5:2 A4:2 F5:2 A4:2 C5:2 A4:2 E5:2 F5:2','C':'C5:2 G4:2 E5:2 G4:2 C5:2 G4:2 D5:2 E5:2','Gm':'D5:2 Bb4:2 G5:2 Bb4:2 D5:2 Bb4:2 F5:2 G5:2','A':'C#5:2 A4:2 E5:2 A4:2 C#5:2 E5:2 G5:2 A5:2'}
    for b in range(8):s.play(s.seq(b,OS[P[b]]),strs)
    for b0 in(8,40):
        for k in(0,4):
            ev=s.seq(b0+k,RF);s.play(ev,rf)
            for p,d,ms in ev:subbass(s,p,ms[0]-12 if ms[0]>38 else ms[0],d,.3,2.2)
    for b0,t in((16,TH),(24,T2),(48,TH),(56,T2)):
        s.play(s.seq(b0,t),lead,1)
        for i in range(8):
            r=R[P[i]];b=b0+i;choir(b,T3[P[i]],.05)
            for j in range(8):strum('rg',(b*8+j)*2,2,pw(r),j%4!=0,1.2 if j%4 else 1,(2,3));subbass(s,(b*8+j)*2,r-12 if r>38 else r,2,.3,2.2)
    for b in range(32,40):s.play(s.seq(b,OS[P[b-32]]),lambda p,d,ms:bell(s,'pl',p,d,ms,.34,0,.4));choir(b,T3[P[b-32]],.07);subbass(s,b*16,R[P[b-32]],15,.25)
    s.play(s.seq(64,OS['Dm']+'|'+OS['Bb']+'|'+OS['A']+'|D5:4 F5:4 A5:4 C#6:4'),lead,1)
    for b,c in zip(range(64,68),('Dm','Bb','A','A')):choir(b,T3[c],.06);strum('rg',b*16,15,pw(R[c]),seeds=(2,3));subbass(s,b*16,R[c],15,.3)
    e=68*16;s.play([(e,14,[62,69,74])],lead,1);strum('rg',e,16,pw(38),seeds=(2,3));subbass(s,e,38,14,.35);choir(68,T3['Dm'],.05);D(s,68,K,k='x',c='x',s='x')
    for b in range(68):
        if b<4:p=dict(d='x.......x.......') if b%2 else dict(d='x...............')
        elif b<8:p=dict(k='x...x...x...x...',s='........x.......' if b<7 else 'x.x.x.x.xxxxxxxx')
        elif 32<=b<36:p=dict(h='x...x...x...x...')
        elif 36<=b<40:p=dict(k='x...x...x...x...',d='............x.x.' if b<39 else '........xxxxxxxx')
        elif b>=64:p=dict(k='x.x.x.x.x.x.x.x.',s='....x.......x...' if b<67 else 'x.x.x.x.xxxxxxxx',c='x')
        elif b in(15,23,31,47,55,63):p=dict(k='x.x.x.x.x.x.x.x.',s='....x.....x.....',a='............xx..',d='..............xx')
        elif 8<=b<16 or 40<=b<48:p=dict(k='x.x.x...x.x.x...',s='....x.......x...',o='x...x...x...x...')
        else:p=dict(k='x.xxx.xxx.xxx.xx',s='....x.......x...',o='x...x...x...x...')
        if b in(8,12,16,20,24,28,40,44,48,52,56,60):p['c']='x'
        s.drums(b,p,K)
    B=s.bus;rg=np.array([amp(B['rg'][c],3) for c in(0,1)]);pr=np.array([amp(B['pr'][c],3) for c in(0,1)])
    back=B['dr']*.64+B['bass']*.7+rg*.19+B['pad']*1.0+reverb(B['pad'],2.4)*.4+reverb(B['rv'],1.1,7000)*.5+reverb(B['dr'],.7)*.07
    pl=B['pl'];return s,back,(pr*.38+pl*.85+reverb(pl,2.2)*.3)*1.55
# ---- 8 vocal pop
VERSE1='''strˈiːts/streets:4:A4 ɑːɹ/are:2:A4 wˈɛt/wet:4:C5 ænd/and:2:B4 ðə/the:2:A4 r:2|sˈaɪnz/signs:4:A4 bˈɜːn/burn:4:G4 blˈuː/blue:6:A4 r:2
aɪ/I:2:G4 stˈɪl/still:2:G4 hˈɪɹ/hear:4:E4 ðˈæt/that:2:G4 sˈɔŋ/song:4:C5 r:2|fɹˈʌm/from:4:B4 jˈuː/you:8:G4 r:4
ˈɛv/eve-:2:A4 ɹi/ry:2:A4 stˈɛp/step:4:C5 lˈændz/lands:2:B4 ɔn/on:2:A4 ðə/the:2:C5 r:2|bˈiːt/beat:8:A4 r:8
dɹˈʌmz/drums:2:G4 ɑːɹ/are:2:G4 wˈeɪ/wa-:4:E5 kɪŋ/king:2:D5 ˈʌp/up:2:C5 maɪ/my:2:C5 r:2|fˈiːt/feet:8:D5 r:8'''
VERSE2='''klˈɑːks/clocks:4:A4 ɹˈʌn/run:2:A4 fˈæst/fast:4:C5 wˈɛn/when:2:B4 ðə/the:2:A4 r:2|bˈeɪs/bass:4:A4 ɹˈʌnz/runs:4:G4 dˈiːp/deep:6:A4 r:2
ðˈɪs/this:2:G4 hˈoʊl/whole:2:G4 tˈaʊn/town:4:E4 fɔːɹ/for-:2:G4 ɡˈɑːt/got:4:C5 r:2|tˈuː/to:4:B4 slˈiːp/sleep:8:G4 r:4
ˈɛv/eve-:2:A4 ɹi/ry:2:A4 hˈɑːɹt/heart:4:C5 kˈiːps/keeps:2:B4 pˈɜː/per-:2:A4 fɛkt/fect:2:C5 r:2|tˈaɪm/time:8:A4 r:8
jˈʊɹz/yours:2:G4 ɪz/is:2:G4 fˈɔː/fall-:4:E5 lɪŋ/ing:2:D5 ɪn/in:2:C5 wɪð/with:2:C5 r:2|mˈaɪn/mine:8:D5 r:8'''
PREC='''ænd/and:2:A4 ɪf/if:2:A4 ðə/the:2:A4 nˈaɪt/night:6:C5 ɡˈɛts/gets:4:A4|kˈoʊld/cold:12:F4 r:4
wiː/we:2:B4 hˈæv/have:2:B4 ɐ/a:2:B4 hˈænd/hand:6:D5 tˈuː/to:4:B4|hˈoʊld/hold:12:D5 r:4'''
CHOR='''hˈoʊld/hold:3:A4 ðə/the:1:G4 lˈaɪt/light:4:A4 hˈoʊld/hold:3:C5 ɪt/it:1:A4 hˈaɪ/high:4:C5|wiː/we:2:B4 kˈæn/can:2:B4 dˈæns/dance:2:D5 ʌn/un-:2:B4 tˈɪl/til:2:A4 ðə/the:2:G4 skˈaɪ/sky:4:B4
tˈɜːnz/turns:3:C5 tʊ/to:1:B4 ɡˈoʊld/gold:4:A4 tˈɜːnz/turns:3:C5 tʊ/to:1:D5 fˈaɪ/fi-:2:E5 ɚ/re:2:C5|tˈeɪk/take:2:G4 maɪ/my:2:G4 hˈænd/hand:2:E5 ænd/and:2:D5 tˈeɪk/take:2:C5 miː/me:2:D5 hˈaɪ/high-:2:E5 ɚ/er:2:C5
hˈoʊld/hold:3:A4 ðə/the:1:G4 lˈaɪt/light:4:A4 hˈoʊld/hold:3:C5 ɪt/it:1:A4 lˈaʊd/loud:4:C5|wˈʌn/one:2:B4 mˈɔːɹ/more:2:B4 vˈɔɪs/voice:2:D5 ɐ/a-:2:B4 bˈʌv/bove:2:A4 ðə/the:2:G4 kɹˈaʊd/crowd:4:B4
dˈoʊnt/don't:2:C5 lˈɛt/let:2:C5 ɡˈoʊ/go:4:A4 dˈoʊnt/don't:2:E5 lˈɛt/let:2:D5 ɡˈoʊ/go:4:C5|hˈoʊld/hold:2:D5 ðə/the:2:C5 lˈaɪt/light:2:D5 ænd/and:2:B4 lˈɛt/let:2:G4 ɪt/it:2:A4 ɡlˈoʊ/glow:4:B4'''
def pop():
    from sing import sing
    s=Song('light','Hold the Light','Pop, with vocals',116,52);K=basic()
    T3={'Am':[57,60,64],'F':[57,60,65],'C':[55,60,64],'G':[55,59,62]};R={'Am':33,'F':29,'C':36,'G':31}
    V=['Am','F','C','G'];Ch=['F','G','Am','C','F','G','Am','G'];prog=V+V*2+['F','F','G','G']+Ch+V*2+Ch+['F','G','Am','G']+Ch
    scale=[0,2,4,5,7,9,11]
    def below(q,k=2):
        o,d=divmod(q,12);i=scale.index(d)-k;return 12*(o+i//7)+scale[i%7]
    def vocals(b0,txt,hot,harm=0):
        b=b0
        for line in txt.split('\n'):
            words=[];prev=None;t0=None
            for bar in line.split('|'):
                p=b*16
                for tok in bar.split():
                    if tok[0:2]=='r:':p+=int(tok[2:]);prev=None;continue
                    w,d,n=tok.rsplit(':',2);ipa,txt_=w.split('/');d=int(d);q=m(n);L=d*s.st*(.97 if d<8 else .9)
                    y,pre=sing(ipa,q,L,prev);k=int(round((PRE+s.T(p)-pre)*SR));Y=s.b('vox');Y[:,k:k+len(y)]+=y
                    y2,pr2=sing(ipa,q,L,prev,'af_bella',9);k=int(round((PRE+s.T(p)-pr2+.014)*SR));W=s.b('dbl');W[0,k:k+len(y2)]+=y2*.45;W[1,k:k+len(y)]+=y*.0
                    if hot:
                        y3,pr3=sing(ipa,below(q),L,None,'af_bella',-6);k=int(round((PRE+s.T(p)-pr3+.01)*SR));W[1,k:k+len(y3)]+=y3*(.6 if harm else .38)
                    s.ev.append(dict(p=p,d=d,n=q,hot=hot));words.append([round(s.T(p),3),txt_]);prev=q;p+=d
                b+=1
            txtl=' '.join(x[1] for x in words).replace('- ','')
            s.lyr.append([words[0][0],round(s.T(p),3),txtl,words])
    ld=lambda p,d,ms:syn(s,'pl',p,d,ms,.17,3000)
    HK='A5:3 G5:1 A5:4 C6:3 A5:1 C6:4|A5:3 G5:1 A5:4 F5:4 G5:4|G5:3 E5:1 G5:4 C6:3 B5:1 G5:4|B5:4 A5:4 G5:8'
    s.play(s.seq(0,HK),ld);vocals(4,VERSE1,0);vocals(12,PREC,0);vocals(16,CHOR,1);vocals(24,VERSE2,0);vocals(32,CHOR,1)
    s.play(s.seq(40,'A5:2 C6:2 A5:2 G5:2 F5:4 A5:4|B5:2 D6:2 B5:2 A5:2 G5:4 B5:4|C6:2 E6:2 C6:2 B5:2 A5:4 C6:4|D6:4 B5:4 G5:8'),ld,1);vocals(44,CHOR,1,1);
    vocals(52,"lˈaɪt/light:14:C5",0,1)
    e=52*16;supersaw(s,'pad',e,14,[60,64,67,72],.05,2500);piano(s,'ch',e,16,[48,60,64,67],.25);subbass(s,e,36,14);D(s,52,K,k='x',c='x')
    for b,c in enumerate(prog):
        hot=16<=b<24 or 32<=b<40 or 44<=b<52;big=hot or 40<=b<44
        if big:
            supersaw(s,'pad',b*16,16,[q+12 for q in T3[c]]+T3[c],.026,3200,.02,.12)
            for i in range(8):subbass(s,b*16+i*2,R[c]+(12 if i in(3,6) else 0),2,.42)
        else:
            supersaw(s,'pad',b*16,16,T3[c],.03,1300,.12,.3)
            if b>=4:
                for p,d in((0,6),(6,2),(8,6),(14,2)):subbass(s,b*16+p,R[c],d,.36)
        for p in((0,3,6,8,11,14) if big else (0,4,8,12) if b>=4 else (0,8)):piano(s,'ch',b*16+p,3 if big else 4,[q+(12 if big else 0) for q in T3[c]],.13)
        for i,o in enumerate((0,1,2,1,0,2,1,2)):
            if 24<=b<32 or b<4 or big:bell(s,'ch',b*16+i*2,2,[T3[c][o]+24],.055,.5 if i%2 else -.5,.2)
        if 4<=b<12:D(s,b,K,k='x.....x.x.......',s='....x.......x...' if b>=8 else '',h='x.x.x.x.x.x.x.x.')
        elif 12<=b<15:D(s,b,K,k='x...x...x...x...',h='x-x-x-x-x-x-x-x-')
        elif b in(15,43):D(s,b,K,s='x.x.x.x.xxxxxxxx',k='x...x...x...')
        elif big:D(s,b,K,k='x...x...x...x...' if b%4!=3 else 'x...x...x..xx...',s='....x.......x...' if b%8!=7 else '....x.....x.x.xx',h='x-o-x-o-x-o-x-o-',o='..x...x...x...x.')
        elif 24<=b<32:D(s,b,K,k='x.....x.x.x.....',s='....x.......x...',h='x-x-x-x-x-x-x-x-')
        if b in(4,16,24,32,40,44,48):D(s,b,K,c='x')
    B=s.bus
    def comp(x,amt=.55):
        e=np.sqrt(filt(np.maximum(x.mean(0)**2,0),'low',8,1).clip(1e-9));g=(e/(np.percentile(e,95)))**(-amt);return x*np.minimum(g,3.2)
    v=B['vox'];v=np.array([filt(c,'high',140) for c in v]);v=v+.45*np.array([filt(c,'high',2800) for c in v]);v=comp(v);v/=np.percentile(np.abs(v),99.5)
    d=np.array([filt(c,'high',220) for c in B['dbl']]);d/=np.percentile(np.abs(d),99.5)
    v=v*.82+d*.15;wavfile.write(HERE+'build/vox.wav',SR,(np.clip(v[0],-1,1)*32000).astype(np.int16))
    lead_=B['pl'];lead_=lead_+delay(lead_,s.st*3,.35,3)*.5+reverb(lead_,1.6)*.2
    pl=v+delay(v,s.st*4,.22,2)*.35+reverb(v,1.7,6000,5)*.2+lead_*.8
    back=B['dr']*.46+duck(s,B['bass'],.5,.12)*.56+duck(s,B['pad'],.55,.15)*.55+duck(s,B['ch'],.25,.1)*.6+reverb(B['rv'],.9)*.35+duck(s,reverb(B['pad']+B['ch'],2),.5,.15)*.25
    return s,back,pl
if __name__=='__main__':
    out=json.load(open(HERE+'build/m2.json')) if len(sys.argv)>1 else [];ks=sys.argv[1:] or ['pop','funk','dnb','trap','metal']
    for k in ks:
        r=render(globals()[k]);out=[o for o in out if o['key']!=r['key']]+[r]
    json.dump(out,open(HERE+'build/c2.json' if M.os.environ.get('CHARTS') else HERE+'build/m2.json','w'))
