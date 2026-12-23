import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/';os.makedirs(HERE+'build',exist_ok=True)
from songs2 import *
LEN=16
def uke(s,tag,p,d,qs,g=.3,pan=0,up=False,strum=.009):
    qs=sorted(qs,reverse=up)
    for j,q in enumerate(qs):
        x=string(q,False,6)[:int((min(d*s.st,1.1)+.05)*SR)];n=len(x);t=np.arange(n)/SR
        y=(filt(x,'low',5200)+.35*np.sin(2*np.pi*hz(q)*t)*np.exp(-t/.25))*np.exp(-t/.38)*np.clip((n/SR-t)/.03,0,1);k=int(j*strum*SR)
        s.add(tag,p,np.concatenate([np.zeros(k),y]),g,pan)
def organ(s,p,d,qs,g=.05,pan=.25):
    for q in qs:
        n=int((d*s.st+.02)*SR);t=np.arange(n)/SR;f=hz(q);x=sum(a*np.sin(2*np.pi*f*k*t+k) for k,a in((.5,.6),(1,1),(1.5,.5),(2,.6),(3,.25),(4,.3)))
        s.add('ch',p,x*np.minimum(t/.004,1)*np.clip((n/SR-t)/.02,0,1)*(1+.15*np.sin(2*np.pi*6.2*t)),g,pan)
def skank(s,p,qs,g=.3,L=.085):
    for j,q in enumerate(qs):
        x=string(q,False,5)[:int(L*SR)];n=len(x);s.add('ch',p,np.concatenate([np.zeros(int(j*.003*SR)),filt(x,'high',450)*np.linspace(1,0,n)**.6]),g,-.35)
def dub(s,p,q,d,g=.5):
    n=int((d*s.st+.05)*SR);t=np.arange(n)/SR;f=hz(q);x=np.tanh(1.5*(np.sin(2*np.pi*f*t)+.3*np.sin(4*np.pi*f*t)*np.exp(-t/.2)))+.25*filt(saw(f,n),'low',500)*np.exp(-t/.1)
    s.add('bass',p,x*env(n,.004,.7,.75,.05,d*s.st*.92),g)
def steel(s,p,d,ms,g=.34):
    for q in ms:
        L=d*s.st*.97;n=int((L+.25)*SR);t=np.arange(n)/SR;slide=-1.6*np.exp(-t/.03) if d>=4 else -.5*np.exp(-t/.015)
        nt=q+slide+.28*np.sin(2*np.pi*5.2*t)*np.clip((t-.2)/.25,0,1);ph=2*np.pi*np.cumsum(hz(nt))/SR
        x=sum(a*np.sin(k*ph)*np.exp(-t*r) for k,a,r in((1,1,.5),(2,.55,.9),(3,.4,1.4),(4,.2,2),(5,.12,3),(6,.08,4)));x+=.35*filt(rng.normal(size=n),'band' if 0 else 'high',2500)*np.exp(-t/.006)
        s.add('pl',p,np.tanh(1.2*x)*np.minimum(t/.002,1)*np.clip(1-(t-L)/.2,0,1),g)
def melodica(s,p,d,ms,g=.2):
    for q in ms:
        L=d*s.st*.93;n=int((L+.06)*SR);t=np.arange(n)/SR;f=hz(q);x=np.sign(np.sin(2*np.pi*f*t))*.0+saw(f*1.003,n,.1,.003)-.8*saw(f*1.003,n,.4,.003)+.5*saw(f*.997,n,.7)
        s.add('pl',p,filt(x,'low',3300)*env(n,.007,.3,.8,.05,L)*(1+.12*np.sin(2*np.pi*5*t)),g)
def horns(s,p,d,ms,g=.12):
    q=ms[-1];L=d*s.st*.85;n=int((L+.07)*SR);t=np.arange(n)/SR
    for iv,pan in((0,-.3),(.05,.3),(-12,0),(-5 if d>=2 else 0,.15)):
        x=saw(hz(q+iv),n,rng.random(),.004);s.add('pl',p,(filt(x,'low',1500)*.7+filt(x,'low',5000)*(np.exp(-t/.12)*.8+.25))*env(n,.006,.2,.75,.06,L),g,pan)
def islandkit():
    rim=np.sin(2*np.pi*1650*np.arange(2600)/SR)*np.exp(-np.arange(2600)/SR/.012)+.5*filt(rng.normal(size=2600),'high',1500)*np.exp(-np.arange(2600)/SR/.01)
    sn=snare(230,.12,1200,.8);sn[:2600]+=rim*.7
    return kit(kick(48,110,.18,.35),sn,hat(.024,7500),hat(.1,7000),(1.05,.62,.2,.15,.16),.4)
def waves(s,g=.02):
    n=s.n;t=np.arange(n)/SR;r=np.random.default_rng(3)
    return np.array([filt(filt(r.normal(size=n),'high',300),'low',2600)*(.35+.65*np.sin(2*np.pi*t/9.5+c*.7)**2) for c in(0,1)])*g
def band(s,K,b,qs,root,style,fill=False,bassline=((0,0,3),(4,7,2),(6,0,2),(8,0,3),(12,7,2),(14,5,2))):
    for p in(2,6,10,14):skank(s,b*16+p,[q+12 for q in qs]);uke(s,'ch',b*16+p,1.5,[q+12 for q in qs],.09,.4,p%4==2);s.hits.append((b*16+p,1,.9))
    for p in(1,2,3,5,6,7,9,10,11,13,14,15):organ(s,b*16+p,.7 if p%4!=2 else 1.1,qs,.03 if p%4!=2 else .05)
    for p,iv,d in bassline:
        o=root+iv;dub(s,b*16+p,o if o<48 else o-12,d)
    pat=dict(k='....x.......x...',s='....x.......x...',h='x.oxx.o.x.oxx.o.') if style=='drop' else dict(k='x...x...x...x...',s='....x.......x..-',h='x.o.x.oxx.o.x.ox',o='..............x.')
    if fill:pat=dict(k='....x...x...',s='....x.....o.x.xx',a='........xx......',b='..........x.....',d='............x.x.',h='x.o.x.o.')
    s.drums(b,pat,K)
CH={'C':[52,55,60],'Am':[52,57,60],'F':[53,57,60],'G':[55,59,62],'D':[54,57,62],'Em':[52,55,59],'E':[52,56,59],'Dm':[53,57,62]};RT={'C':36,'Am':33,'F':41,'G':31,'D':38,'Em':40,'E':40,'Dm':38}
def finish_mix(s,lead_wet=.3,dl=.4,vox=None):
    B=s.bus;Z=np.zeros((2,s.n));ch=B['ch']
    back=B['dr']*.64+B['bass']*.62+ch*.85+reverb(ch,1.1)*.14+delay(ch,s.st*3,.45,3)*.12+reverb(B['rv'],1.3)*.45+delay(B['rv'],s.st*3,.5,4)*.2+waves(s)
    n=s.n;back=back*np.clip((n-np.arange(n))/(2.2*SR),0,1)
    pl=B.get('pl',Z);pl=pl+delay(pl,s.st*3,dl,4)*.45+reverb(pl,1.9)*lead_wet
    return s,back,pl if vox is None else vox+pl*.75
def trade():
    s=Song('trade','Trade Wind Skank','Island reggae',80,38,.22);K=islandkit();S=lambda p,d,m_:steel(s,p,d,m_);U=lambda p,d,m_:uke(s,'pl',p,d+1,m_,.75)
    U1='G4:2 B4:2 D5:2 G5:2 D5:2 B4:2 D5:4|F#4:2 A4:2 D5:2 F#5:2 D5:2 A4:2 D5:4|G4:2 B4:2 E5:2 G5:2 E5:2 B4:2 E5:4|G4:2 C5:2 E5:2 G5:2 E5:2 C5:2 D5:4'
    U2='G5:1 A5:1 B5:2 G5:2 D5:2 G5:2 B5:2 D6:4|A5:1 B5:1 A5:2 F#5:2 D5:2 F#5:2 A5:2 D6:4|B5:2 G5:2 E5:2 G5:2 B5:1 C6:1 B5:2 G5:4|C6:2 G5:2 E5:2 G5:2 C6:2 B5:2 A5:4|G5:1 A5:1 B5:1 A5:1 G5:2 D5:2 B5:2 D6:2 B5:4|D6:2 A5:2 F#5:2 A5:2 D6:1 C6:1 A5:2 F#5:4|E5:1 G5:1 B5:2 E6:2 B5:2 G5:2 B5:2 E6:4|E6:2 C6:2 G5:2 C6:2 D6:8'
    V='D5:2 G5:2 B5:4 A5:2 G5:2 E5:4|F#5:4 A5:2 F#5:2 D5:8|E5:2 G5:2 B5:4 A5:2 B5:2 G5:4|E5:4 G5:2 E5:2 C5:8|D5:2 G5:2 B5:2 D6:2 B5:4 A5:4|A5:2 F#5:2 D5:4 F#5:4 A5:4|G5:2 E5:2 G5:2 A5:2 B5:4 G5:4|E5:2 G5:2 A5:4 G5:8'
    C='G5:1 A5:1 G5:2 E5:4 G5:2 C6:2 B5:4|A5:1 B5:1 A5:2 F#5:4 A5:2 D6:2 A5:4|B5:2 D6:2 B5:2 G5:2 B5:4 D6:4|B5:3 A5:1 G5:4 E5:8|G5:2 G5:2 E5:2 G5:2 C6:2 B5:2 A5:4|A5:2 A5:2 F#5:2 A5:2 D6:2 C6:2 A5:4|B5:1 C6:1 D6:2 B5:4 A5:2 G5:2 A5:4|G5:12 r:4'
    P=['G','D','Em','C'];Q=['C','D','G','Em','C','D','G','G'];prog=P*3+Q+P*2+Q+['C','D']
    s.play(s.seq(0,U1),U);s.play(s.seq(4,V),S);s.play(s.seq(12,C),S,1);s.play(s.seq(20,U2),U);s.play(s.seq(28,C),S,1);s.play(s.seq(36,'G5:2 C6:2 E6:4 D6:2 C6:2 G5:4|A5:2 D6:2 F#6:4 D6:8'),S,1)
    for b,c in enumerate(prog):
        if b<2:uke(s,'ch',b*16,8,CH[c],.12)
        else:band(s,K,b,CH[c],RT[c],'drop',b in(11,19,27,35,37))
        if b in(4,12,20,28):s.drums(b,dict(c='x'),K)
    e=38*16;s.play([(e,14,[67,71,79])],lambda p,d,m_:(steel(s,p,d,[79]),uke(s,'pl',p,10,m_,.6)),1);dub(s,e,31,10);s.drums(38,dict(k='x',c='x'),K);return finish_mix(s)
def lava():
    s=Song('lava','Lava Rock Steady','Island reggae',88,40,.2);K=islandkit();M_=lambda p,d,m_:melodica(s,p,d,m_);H=lambda p,d,m_:horns(s,p,d,m_);U=lambda p,d,m_:uke(s,'pl',p,d+1,m_,.75)
    U1='A4:2 C5:2 E5:2 A5:2 E5:2 C5:2 E5:4|G4:2 B4:2 D5:2 G5:2 D5:2 B4:2 D5:4|A4:2 C5:2 F5:2 A5:2 F5:2 C5:2 F5:4|G#4:2 B4:2 E5:2 G#5:2 E5:2 B4:2 E5:4'
    A='A5:3 C6:1 B5:2 A5:2 E5:8|G5:3 B5:1 A5:2 G5:2 D5:8|F5:2 A5:2 C6:4 B5:2 A5:2 F5:4|E5:4 G#5:4 B5:8|A5:2 A5:2 C6:2 E6:2 D6:4 C6:4|B5:2 G5:2 B5:2 D6:2 B5:4 G5:4|A5:2 F5:2 A5:2 C6:2 A5:4 F5:4|E5:2 G#5:2 B5:4 E6:8'
    B_='C6:2 r:2 C6:2 A5:2 C6:4 A5:4|D6:2 r:2 D6:2 B5:2 D6:4 B5:4|E6:2 D6:2 C6:2 B5:2 A5:4 C6:4|A5:1 B5:1 C6:2 A5:4 E5:8|F5:1 G5:1 A5:2 C6:4 A5:2 C6:2 F6:4|G5:1 A5:1 B5:2 D6:4 B5:2 D6:2 G6:4|E6:3 D6:1 C6:2 B5:2 A5:4 E6:4|E6:4 D6:4 B5:8'
    D_='A5:2 C6:2 E6:4 r:8|G5:2 B5:2 D6:4 r:4 D6:2 B5:2|F5:2 A5:2 C6:4 r:4 C6:2 A5:2|E5:2 G#5:2 B5:2 E6:2 B5:2 G#5:2 E5:4'
    P=['Am','G','F','E'];Q=['F','G','Am','Am','F','G','Am','E'];prog=P*3+Q+P+P*2+Q
    s.play(s.seq(0,U1),U);s.play(s.seq(4,A),M_);s.play(s.seq(12,B_),H,1);s.play(s.seq(20,D_),M_);s.play(s.seq(24,A),lambda p,d,m_:(melodica(s,p,d,m_),uke(s,'pl',p,2,[m_[0]-12],.35)));s.play(s.seq(32,B_),H,1)
    BL=((0,0,2),(3,0,1),(4,7,2),(7,10,1),(8,12,2),(10,7,2),(12,0,3))
    for b,c in enumerate(prog):
        if b<2:uke(s,'ch',b*16,8,CH[c],.12)
        elif 20<=b<23:
            dub(s,b*16,RT[c],6);dub(s,b*16+10,RT[c]+7 if RT[c]<38 else RT[c]-5,4);skank(s,b*16+2,[q+12 for q in CH[c]]);s.drums(b,dict(k='x...x...x...x...',s='....x...........'),K)
        else:band(s,K,b,CH[c],RT[c],'step',b in(11,19,23,31),BL)
        if b in(4,12,24,32,36):s.drums(b,dict(c='x'),K)
    e=40*16;s.play([(e,14,[69,72,81])],H,1);dub(s,e,33,10);s.drums(40,dict(k='x',c='x'),K);a,b,c=finish_mix(s,.28,.45);return a,b,c*1.5
V1='''sˈɔlt/salt:2:C4 ɑn/on:1:C4 maɪ/my:1:D4 skˈɪn/skin:3:E4 ænd/and:1:D4 sˈænd/sand:2:E4 ɑn/on:1:D4 maɪ/my:1:C4 fˈiːt/feet:4:G3
ðə/the:1:A3 ɹˈoʊd/road:2:C4 ɹˈʌnz/runs:2:C4 slˈoʊ/slow:3:E4 ɪn/in:1:D4 ðə/the:1:C4 mˈɪd/mid-:2:C4 dˈeɪ/day:2:A3 hˈiːt/heat:2:A3
wˈɪnd/wind:2:C4 ɪn/in:1:C4 ðə/the:1:D4 pˈɑːmz/palms:3:F4 lˈaɪk/like:1:E4 æn/an:1:D4 ˈoʊld/old:2:C4 ɡɪ/gui-:1:A3 tˈɑːɹ/tar:4:C4
wiː/we:1:B3 dˈoʊnt/don't:2:D4 nˈiːd/need:1:D4 ʃˈuːz/shoes:3:D4 wiː/we:1:B3 dˈoʊnt/don't:2:D4 nˈiːd/need:1:C4 ɐ/a:1:B3 kˈɑːɹ/car:4:G3
wˈeɪvz/waves:2:E4 ɹˈoʊl/roll:2:E4 ˈɪn/in:3:G4 ænd/and:1:E4 ðeɪ/they:1:D4 ɹˈoʊl/roll:2:E4 bˈæk/back:1:D4 ˈaʊt/out:4:C4
ðˈæt/that:1:A3 ɪz/is:1:C4 ˈɔːl/all:2:C4 ðə/the:1:D4 nˈuːz/news:3:E4 ðæt/that:1:D4 aɪ/I:1:C4 kˈɛɹ/care:2:C4 ɐ/a-:1:B3 bˈaʊt/bout:3:A3
fɹˈɛndz/friends:2:F4 ɑn/on:1:E4 ðə/the:1:D4 wˈɔːl/wall:3:C4 wɪð/with:1:A3 ɐ/a:1:C4 sˈɔŋ/song:2:D4 tʊ/to:1:D4 plˈeɪ/play:4:F4
ðə/the:1:D4 sˈʌn/sun:2:D4 ɡˈoʊz/goes:1:D4 dˈaʊn/down:3:E4 æt/at:1:D4 ðə/the:1:C4 ˈɛnd/end:1:B3 əv/of:1:C4 ðə/the:1:D4 dˈeɪ/day:4:D4'''
CH1='''sˈɔlt/salt:3:F4 wˈɔː/wa-:3:F4 tɚ/ter:2:E4 sˈʌn/sun-:4:D4 dˈeɪ/day:4:C4
lˈɛt/let:2:D4 ɪt/it:2:D4 ˈɔːl/all:4:G4 ɡˈoʊ/go:2:F4 bˈaɪ/by:6:D4
nˈʌ/no-:1:E4 θɪŋ/thing:1:E4 ɑn/on:1:E4 maɪ/my:1:D4 mˈaɪnd/mind:4:E4 bʌt/but:1:C4 ðə/the:1:D4 wˈaɪd/wide:2:E4 blˈuː/blue:2:G4 skˈaɪ/sky:2:E4
ˈiː/ea-:2:E4 ziː/sy:2:D4 dˈʌz/does:2:C4 ɪt/it:2:D4 jˈuː/you:3:E4 ænd/and:1:D4 ˈaɪ/I:4:C4
sˈɔlt/salt:3:F4 wˈɔː/wa-:3:F4 tɚ/ter:2:E4 sˈʌn/sun-:4:D4 dˈeɪ/day:4:C4
stˈeɪ/stay:4:D4 ɐ/a:2:D4 lˈɪ/lit-:2:G4 təl/tle:2:F4 wˈaɪl/while:6:D4
lˈiːv/leave:2:E4 jʊɹ/your:2:G4 wˈɜː/wor-:2:G4 ɹiz/ries:2:E4 wˈɛɹ/wear:3:D4 ɐ/a:1:D4 smˈaɪl/smile:4:E4
sˈʌn/sun-:4:D4 dˈeɪ/day:4:D4 smˈaɪl/smile:8:C4'''
V2='''stˈɑːɹz/stars:2:E4 kˈʌm/come:2:E4 ˈaʊt/out:3:G4 ænd/and:1:E4 ðə/the:1:D4 fˈaɪ/fi-:2:E4 ɚ/re:1:D4 bˈɜːnz/burns:2:D4 lˈoʊ/low:2:C4
ˈʌŋ/un-:1:A3 kəl/cle:1:C4 sˈɪŋz/sings:2:C4 sˈɔŋz/songs:3:E4 ðæt/that:1:D4 wiː/we:2:C4 ˈɔːl/all:2:C4 nˈoʊ/know:4:A3
fˈiːt/feet:2:F4 ɪn/in:1:E4 ðə/the:1:D4 sˈiː/sea:3:C4 ænd/and:1:A3 ðə/the:1:C4 mˈuːn/moon:2:D4 ˈʌp/up:2:D4 hˈaɪ/high:3:F4
nˈoʊ/no:2:D4 wˈʌn/one:2:D4 hˈɪɹ/here:2:D4 wˈɑːnts/wants:2:E4 tʊ/to:1:D4 sˈeɪ/say:2:C4 ɡʊd/good-:1:C4 bˈaɪ/bye:4:D4'''
def salt():
    from sing import sing
    s=Song('salt','Salt Water Sunday','Island reggae, with vocals',76,36,.18);K=islandkit();S=lambda p,d,m_:steel(s,p,d,m_);sc=[0,2,4,5,7,9,11];s.b('pl')
    def above(q):
        o,d=divmod(q,12);i=sc.index(d)+2;return 12*(o+i//7)+sc[i%7]
    def vocals(b0,txt,hot):
        for b,line in enumerate(txt.split('\n'),b0):
            p=b*16;prev=None;words=[]
            for tok in line.split():
                w,d,n=tok.rsplit(':',2);ipa,tx=w.split('/');d=int(d);q=m(n);L=(s.T(p+d)-s.T(p))*(.97 if d<6 else .85)
                y,pre=sing(ipa,q,L,prev,'am_michael',0,.3,1.9);k=int(round((PRE+s.T(p)-pre)*SR));s.b('vox')[:,k:k+len(y)]+=y
                y,pre=sing(ipa,q,L,prev,'am_puck',8);k=int(round((PRE+s.T(p)-pre+.013)*SR));s.b('dbl')[0,k:k+len(y)]+=y*.35
                if hot:y,pre=sing(ipa,above(q),L,prev,'af_heart',-5);k=int(round((PRE+s.T(p)-pre+.009)*SR));s.b('dbl')[1,k:k+len(y)]+=y*.6
                s.ev.append(dict(p=p,d=d,n=q,hot=hot));words.append([round(s.T(p),3),tx]);prev=q;p+=d
            s.lyr.append([words[0][0],round(s.T(p),3),' '.join(x[1] for x in words).replace('- ',''),words])
    P=['C','Am','F','G'];Q=['F','G','C','Am','F','G','C','C'];prog=P*3+Q+P*2+Q
    s.play(s.seq(0,'G5:3 A5:1 G5:2 E5:2 C5:8|A5:3 C6:1 B5:2 A5:2 E5:8|F5:2 A5:2 C6:4 A5:2 G5:2 F5:4|G5:2 B5:2 D6:4 B5:8'),S)
    vocals(4,V1,0);vocals(12,CH1,1);s.play(s.seq(20,'E5:1 F5:1 G5:2 C6:2 G5:2 E6:4 D6:4|C6:2 A5:2 E5:2 A5:2 C6:2 D6:2 E6:4|F6:3 E6:1 C6:2 A5:2 C6:4 A5:4|G5:1 A5:1 B5:2 D6:2 B5:2 G6:8'),S,1);vocals(24,V2,0);vocals(28,CH1,1)
    for b,c in enumerate(prog):
        if b<2:uke(s,'ch',b*16,8,CH[c],.12);uke(s,'ch',b*16+8,6,CH[c],.09)
        else:band(s,K,b,CH[c],RT[c],'drop',b in(11,19,23,27))
        if b in(4,12,20,28):s.drums(b,dict(c='x'),K)
    e=36*16;s.play([(e,14,[64,67,76])],lambda p,d,m_:(steel(s,p,d,[76]),uke(s,'pl',p,10,m_,.5)),1);dub(s,e,36,10);s.drums(36,dict(k='x',c='x'),K)
    B=s.bus;v=np.array([filt(c,'high',95) for c in B['vox']]);v=v+.8*np.array([filt(c,'high',2400) for c in v]);e_=np.sqrt(filt(np.maximum(v.mean(0)**2,0),'low',8,1).clip(1e-9));v=v*np.minimum((e_/np.percentile(e_,95))**-.55,3.2);v/=np.percentile(np.abs(v),99.5)
    d=np.array([filt(c,'high',200) for c in B['dbl']]);d/=np.percentile(np.abs(d),99.5);v=v*.9+d*.12;v=v+delay(v,s.st*3,.28,3)*.3+reverb(v,1.4,6000,5)*.16
    a,b,c=finish_mix(s,.28,.35,v);return a,b*.8,c
if __name__=='__main__':
    ks=sys.argv[1:] or ['trade','lava','salt'];out=json.load(open(HERE+'build/m3.json')) if M.os.path.exists(HERE+'build/m3.json') else []
    for k in ks:
        r=render(globals()[k]);out=[o for o in out if o['key']!=r['key']]+[r]
    json.dump(out,open(HERE+'build/m3.json','w'))
