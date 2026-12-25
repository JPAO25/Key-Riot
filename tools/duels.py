"""Write ../duels.json: the call and response phrases for every song. usage: duels.py [keys...]

A duel plays over a song's backing track, so it needs no new audio. For each song this picks four notes, one per lane from low
to high, that sit well on the backing under every phrase. Then it cuts one phrase per round, on five difficulties, out of the
song's own tune: its rhythm and shape at that moment, reduced to the four notes.

In the file, L is the phrase length in bars, lead the bars before round one, sw the swing of the off sixteenths, notes the four
MIDI notes, and r one list per round with a phrase for each difficulty. A phrase is pairs of characters: the sixteenth it falls
on (base 36) and the lane."""
import json,os,re,subprocess,sys,zlib
from itertools import combinations
from multiprocessing import Pool
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__))+'/'
RATE=11025;D36='0123456789abcdefghijklmnopqrstuvwxyz'
MAJOR=(0,2,4,5,7,9,11);SHIFT=dict(maj=0,min=3,dor=10,mix=5,harm=3,phr=8)      # from a mode's tonic to the major scale it shares
# difficulty: notes in the first round, notes added by the last round, shortest gap in seconds
LEVEL=[(3,2,.42),(4,3,.29),(5,3,.21),(6,4,.16),(7,5,.125)]
def load(k,part):
    x=np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',HERE+f'../audio/{k}-{part}.mp3','-ac','1','-ar',str(RATE),'-f','f32le','-'],capture_output=True,check=True).stdout,'f4')
    i=int(np.argmax(np.abs(x[:int(.42*RATE)])>.3));return x[i+int(.4*RATE):]     # beat one is 0.4 s after the marker spike
def chroma(x,t0,t1):
    N=8192;f=np.fft.rfftfreq(N,1/RATE);m=(f>110)&(f<2000);pc=np.round(69+12*np.log2(f[m]/440)).astype(int)%12;w=np.hanning(N);c=np.zeros(12)
    for i in range(int(t0*RATE),max(int(t0*RATE)+1,int(t1*RATE)-N//2),N//4):
        s=x[i:i+N]
        if len(s)<N:break
        S=np.abs(np.fft.rfft(s*w))[m];S=np.where((S>np.roll(S,1))&(S>np.roll(S,-1)),S,0);c+=np.bincount(pc,S,12)
    return c/(c.sum()+1e-9)
def known():
    out={}
    for f in('songs5.py','songs6.py','songs7.py'):
        for q in re.finditer(r"^song\('(\w+)','[^']*','[^']*',\d+,(\d+),'(\w+)'",open(HERE+f).read(),re.M):out[q[1]]=(int(q[2])+SHIFT[q[3]])%12
    return out
def fit(c,p):return c[p%12]-.8*(c[(p+1)%12]+c[(p-1)%12])                     # how well a note sits on a moment of the backing
def thin(notes,want,gap,st):
    """Keep the notes that carry the phrase: the first, then the strongest beats and the turns of the tune."""
    power=lambda i:(i==0)*9+(notes[i][0]%16==0)*3+(notes[i][0]%8==0)*2+(notes[i][0]%4==0)+(notes[i][0]%2==0)*.5+(0<i<len(notes)-1 and (notes[i][1]-notes[i-1][1])*(notes[i+1][1]-notes[i][1])<0)*1.6
    got=[]
    for i in sorted(range(len(notes)),key=lambda i:(-power(i),i)):
        if len(got)<want and all(abs(notes[i][0]-notes[j][0])*st>=gap-1e-6 for j in got):got.append(i)
    return [notes[i] for i in sorted(got)]
def make(s):
    k=s['key'];bar=240/s['bpm'];st=bar/16;bars=round(s['end']/bar);rng=np.random.default_rng(zlib.crc32(k.encode()))
    L=1 if bar>2.75 else 2;lead=next(b for b in(4,8,12) if b*bar>=7.2);R=min(8,(bars-lead-2)//(4*L))
    tune={}
    for t,l,_ in s['charts']['hard']:
        q=round(t/st)
        if abs(t/st-q)>.42:q=int(t/st)
        tune.setdefault(q,l)
    odd=[t/st-int(t/st) for t,_,_ in s['charts']['hard'] if int(t/st+.02)%2 and t/st-int(t/st)<.6];sw=round(float(np.median(odd)),2) if len(odd)>8 else 0
    sw=0 if sw<.03 else sw
    back=load(k,'back');whole=back[:len(back)];at=lambda b,n=L:chroma(back,b*bar,(b+n)*bar)
    key=known().get(k)
    if key is None:
        c=chroma(whole,0,s['end'])+chroma(load(k,'lead'),0,s['end']);key=int(np.argmax([sum(c[(t+i)%12] for i in MAJOR) for t in range(12)]))
    win=[[at(lead+r*4*L+j*L) for j in range(4)] for r in range(R)];allc=[c for w in win for c in w]
    pcs=[(key+i)%12 for i in MAJOR];best=None
    for base in range(57,69):
        for iv in combinations(range(2,13),3):
            m=[base]+[base+i for i in iv];gaps=np.diff(m)
            if any(p%12 not in pcs for p in m) or gaps.min()<2 or gaps.max()>5 or not 7<=iv[-1]<=12 or len({p%12 for p in m})<3:continue
            if (gaps==2).sum()>1:continue                                        # leave room between notes, so they can be told apart
            v=np.mean([sum(fit(c,p) for p in m) for c in allc])+.35*np.mean([min(fit(c,p) for p in m) for c in allc])-.004*abs(np.mean(m)-66)
            if best is None or v>best[0]:best=(v,m)
    m=best[1];rounds=[];seen=set()
    for r in range(R):
        b0=(lead+r*4*L)*16;n=16*L;stop=n-3;c=(win[r][0]+win[r][1])/2
        raw=[(q-b0,l) for q,l in sorted(tune.items()) if b0<=q<b0+stop]
        for off in(1,2,3,-1,-2):                                                 # the tune rests here: borrow its next or last phrase
            if len(raw)>=6*L:break
            raw=[(q-b0-off*n,l) for q,l in sorted(tune.items()) if b0+off*n<=q<b0+off*n+stop] or raw
        raw=dict(raw)
        if min(raw,default=9)>0:raw[0]=int(rng.integers(0,3))
        for q in list(range(0,stop,4))+list(range(2,stop,4))+[3,6,11,7,14,19,22,27]:     # fill thin tunes on natural beats
            if len(raw)>=11 or q>=stop:continue
            if q not in raw:raw[q]=int(np.clip(raw[max(x for x in raw if x<q)]+rng.choice([-1,1,2,-2]),0,3))
        full=sorted(raw.items());ls=[]
        for q,l in full:
            if q%4==0 and fit(c,m[l])<-.05:l=max((x for x in range(4) if abs(x-l)<=1),key=lambda x:fit(c,m[x]))
            if len(ls)>1 and ls[-1]==ls[-2]==l:l=l+1 if l<3 else l-1               # never the same note three times running
            ls.append(l)
        full=[(q,l) for (q,_),l in zip(full,ls)];row=[]
        for lo,add,gap in LEVEL:
            want=round((lo+add*r/max(1,R-1))*(1 if L==2 else .85));p=thin(full,max(3,want),gap,st);p=[list(x) for x in p]
            for i in range(2,len(p)):
                if p[i][1]==p[i-1][1]==p[i-2][1]:p[i][1]+=1 if p[i][1]<3 else -1
            if len({x[1] for x in p})<2:p[-1][1]=(p[-1][1]+2)%4
            j=0
            while (len(row),tuple(map(tuple,p))) in seen and j<9:p[-1-j%2][1]=(p[-1-j%2][1]+1)%4;j+=1
            seen.add((len(row),tuple(map(tuple,p))));row.append(''.join(D36[q]+str(l) for q,l in p))
        rounds.append(row)
    return k,dict(L=L,lead=lead,sw=sw,notes=[int(x) for x in m],r=rounds)
if __name__=='__main__':
    songs=json.load(open(HERE+'../songs.json'));path=HERE+'../duels.json';old=json.load(open(path)) if os.path.exists(path) else {}
    with Pool(4) as p:old.update(p.map(make,[s for s in songs if not sys.argv[1:] or s['key'] in sys.argv[1:]]))
    json.dump({s['key']:old[s['key']] for s in songs if s['key'] in old},open(path,'w'),separators=(',',':'))
    print(len(old),'songs,',sum(len(x) for v in old.values() for x in v['r']),'phrases')
