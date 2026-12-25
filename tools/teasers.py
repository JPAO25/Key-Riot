"""Write ../teasers.json: where the 5 second sample of each song sits in its two MP3s. usage: teasers.py (after the audio is final)

The menu fetches only those bytes, so a sample is about 160 KB and needs no extra audio files. The sample starts on the bar where
the song is fullest with its tune playing. Each entry is [first byte, byte count] for -back, then the same for -lead. Both start on
the same MP3 frame, three frames early, because a decoder needs a moment of earlier data to get going."""
import json,os,subprocess
from multiprocessing import Pool
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__))+'/';SEC=5;PRE=3;RATE=11025;AUDIO=HERE+'../audio/'
BR=[0,32,40,48,56,64,80,96,112,128,160,192,224,256,320,0]
def frames(b):
    """Byte offset of every audio frame in a 44.1 kHz MP3."""
    i=10+sum((b[6+j]&127)<<7*(3-j) for j in range(4)) if b[:3]==b'ID3' else 0;out=[]
    while i+4<=len(b) and b[i]==255 and b[i+1]>>1==125:
        assert (b[i+2]>>2)&3==0;out.append(i);i+=144000*BR[b[i+2]>>4]//44100+((b[i+2]>>1)&1)
    return out
def pcm(f):return np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',f,'-ac','1','-ar',str(RATE),'-f','f32le','-'],capture_output=True,check=True).stdout,'f4')
def one(s):
    k=s['key'];P=[AUDIO+f'{k}-{p}.mp3' for p in('back','lead')];x=[pcm(f) for f in P];n=min(map(len,x));back,lead=x[0][:n],x[1][:n]
    zero=int(np.argmax(np.abs(back[:int(.42*RATE)])>.3))/RATE+.4;bar=240/s['bpm'];best=None
    for b in range(4,int((s['end']-SEC-1)/bar)):
        a=int((zero+b*bar)*RATE);q=slice(a,a+SEC*RATE);l=lead[q];act=np.mean([np.sqrt((l[i:i+RATE//4]**2).mean())>.02 for i in range(0,len(l),RATE//4)])
        v=np.sqrt(((back+lead)[q]**2).mean())*(.4+.6*act)*(1.04 if b%4==0 else 1)*(1.03 if abs(l[:RATE//8]).max()>.05 else 1)
        if best is None or v>best[0]*1.01:best=(v,zero+b*bar)
    F=[open(f,'rb').read() for f in P];O=[frames(b) for b in F];assert len(O[0])==len(O[1]),k
    # the first frame is the encoder's information frame; ffmpeg has trimmed 1105 samples from the start
    i=1+int((best[1]*44100+1105)//1152)-PRE;j=i+PRE+int(SEC*44100/1152)+3
    return k,[v for o in O for v in(o[i],o[j]-o[i])],round(best[1],1)
if __name__=='__main__':
    with Pool(4) as p:r=p.map(one,json.load(open(HERE+'../songs.json')))
    json.dump({k:v for k,v,_ in r},open(HERE+'../teasers.json','w'),separators=(',',':'));print(len(r),'samples, average KB',round(np.mean([v[1]+v[3] for _,v,_ in r])/1000),'starting at',[t for *_,t in r])
