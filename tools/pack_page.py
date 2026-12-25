"""Make the smaller copy of the songs for the hosted page, in build/page/. usage: pack_page.py [part of parts]

The hosted page may hold 512 files and 256 MB, which the full songs in ../audio no longer fit. Here each song becomes one file, the
backing and then the lead. songs.json gains `cut`, the byte where the lead starts, and teasers.json points into the smaller files.

Some songs lose more than others when they are squeezed, so they do not all get the same bitrate. Each stem is encoded in several ways,
and the noise that adds is measured against the full song in 24 bands of hearing. Then the space is shared out so that the worst song
sounds as good as it can. `pack_page.py 0 4` to `pack_page.py 3 4` do the slow first half in four parts, which can run side by side.

Songs are encoded from the renders in build/ where they are still there, or else from the MP3s in the folder given as KEYRIOT_MASTERS,
or else from ../audio."""
import json,os,shutil,subprocess,sys
from multiprocessing import Pool
import numpy as np
import teasers,loudness
HERE=os.path.dirname(os.path.abspath(__file__))+'/';OUT=HERE+'build/page/';MASTERS=os.environ.get('KEYRIOT_MASTERS','')
SPACE=251.0e6                                      # bytes for all the songs, which leaves room for the pictures and code
WAYS=dict(back=['b80','b96','b112','q6','q5'],lead=['b64','b80','b96','q7','q6','q5'])   # b is a fixed kbps, q a LAME quality level, lower is better
BANDS=np.array([0,100,200,300,400,510,630,770,920,1080,1270,1480,1720,2000,2320,2700,3150,3700,4400,5300,6400,7700,9500,12000,15500])
band=np.digitize(np.fft.rfftfreq(2048,1/44100),BANDS)-1;INTO=np.array([band==k for k in range(24)],'f4').T;HANN=np.hanning(2048)[:,None].astype('f4')
def source(k,p):
    for f in(HERE+f'build/{k}_{p}.wav',MASTERS and f'{MASTERS}/{k}-{p}.mp3',HERE+f'../audio/{k}-{p}.mp3'):
        if f and os.path.exists(f):return f
def pcm(f,at):                                     # two stretches of seven seconds
    r=['ffmpeg','-loglevel','error'];return np.concatenate([np.frombuffer(subprocess.run(r+['-i',f,'-ss',f'{t:.3f}','-t','7','-f','f32le','-ac','2','-ar','44100','-'],capture_output=True,check=True).stdout,'f4').reshape(-1,2)[:int(6.9*44100)] for t in at])
def power(x):return (np.abs(np.fft.rfft(np.stack([x[i:i+2048]*HANN for i in range(0,len(x)-2048,6144)]),axis=1))**2).sum(2)@INTO
def tryall(s):
    k=s['key'];note=OUT+f'tmp/{k}.json'
    if os.path.exists(note):return
    at=[s['length']*.3,s['length']*.62];x={p:pcm(source(k,p),at) for p in WAYS};whole=power(x['back']+x['lead']);loud=whole>whole.max(1,keepdims=True)*1e-5;size={};noise={}
    for p in WAYS:
        for w in WAYS[p]:
            f=OUT+f'tmp/{k}-{p}-{w}.mp3';subprocess.run(['ffmpeg','-y','-loglevel','error','-i',source(k,p),'-map_metadata','-1','-ar','44100','-c:a','libmp3lame',*(['-b:a',w[1:]+'k'] if w[0]=='b' else ['-q:a',w[1:]]),'-compression_level','0',f],check=True)
            size[p,w]=os.path.getsize(f);noise[p,w]=power(pcm(f,at)-x[p])
    json.dump([[b,l,size['back',b]+size['lead',l],float(10*np.log10((noise['back',b]+noise['lead',l]+1e-9)/(whole+1e-9))[loud].mean())] for b in WAYS['back'] for l in WAYS['lead']],open(note,'w'));print(k,flush=True)
def share(R):                                      # spend the space where it removes the most noise, with the noisiest songs first
    lo,hi=0.,1e3
    pick=lambda v:{k:min(r,key=lambda q:np.exp(q[3]/1.5)*1e6+v*q[2]/1e6) for k,r in R.items()}
    for _ in range(60):
        v=(lo+hi)/2
        if sum(q[2] for q in pick(v).values())>SPACE:lo=v
        else:hi=v
    return pick(hi)
def build(a):
    s,(b,l,*_)=a;k=s['key'];F=[OUT+f'tmp/{k}-back-{b}.mp3',OUT+f'tmp/{k}-lead-{l}.mp3']
    for f,p in zip(F,('back','lead')):shutil.copy(f,OUT+f'tmp/{k}-{p}.mp3')
    B=[open(f,'rb').read() for f in F];open(OUT+f'audio/{k}.mp3','wb').write(b''.join(B));return k,len(B[0]),loudness.gain(*F)
if __name__=='__main__':
    for d in('audio','tmp'):os.makedirs(OUT+d,exist_ok=True)
    songs=json.load(open(HERE+'../songs.json'))
    if len(sys.argv)>2:
        for s in songs[int(sys.argv[1])::int(sys.argv[2])]:tryall(s)
        sys.exit()
    teasers.AUDIO=OUT+'tmp/'
    with Pool(4) as p:
        p.map(tryall,songs,1);R=share({s['key']:json.load(open(OUT+f"tmp/{s['key']}.json")) for s in songs});done={k:v for k,*v in p.map(build,[(s,R[s['key']]) for s in songs],1)}
        for s in songs:s['cut'],s['gain']=done[s['key']]
        T=p.map(teasers.one,songs)
    json.dump(songs,open(OUT+'songs.json','w'),separators=(',',':'),ensure_ascii=False);json.dump({k:v for k,v,_ in T},open(OUT+'teasers.json','w'),separators=(',',':'))
    # the host sets its own content policy and adds its own script, which the page's stricter one would block
    h=open(HERE+'../index.html').read().splitlines(True);open(OUT+'index.html','w').writelines(x for x in h if 'Content-Security-Policy' not in x)
    n=[q[3] for q in R.values()];print(len(R),'songs,',round(sum(q[2] for q in R.values())/1e6,1),'MB, noise under the music: average %.1f dB, worst %.1f dB'%(np.mean(n),max(n)))
    for w in sorted({q[0]+' + '+q[1] for q in R.values()}):print(w,sum(q[0]+' + '+q[1]==w for q in R.values()))
