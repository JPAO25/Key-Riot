"""Make the smaller copy of the songs for the hosted page, in build/page/. usage: pack_page.py

The hosted page may hold 512 files and 256 MB, which the full songs in ../audio no longer fit. Here each song becomes one file: the
backing at 96 kbps, then the lead at 80 kbps. songs.json gains `cut`, the byte where the lead starts, and teasers.json points into the
smaller files. Songs are encoded from the renders in build/ where they are still there, or else from the MP3s in the folder given as
KEYRIOT_MASTERS, or else from ../audio."""
import json,os,subprocess
from multiprocessing import Pool
import teasers
HERE=os.path.dirname(os.path.abspath(__file__))+'/';OUT=HERE+'build/page/';MASTERS=os.environ.get('KEYRIOT_MASTERS','')
KBPS=dict(back=96,lead=80)
def source(k,p):
    for f in(HERE+f'build/{k}_{p}.wav',MASTERS and f'{MASTERS}/{k}-{p}.mp3',HERE+f'../audio/{k}-{p}.mp3'):
        if f and os.path.exists(f):return f
def one(s):
    k=s['key'];parts=[]
    for p in('back','lead'):
        f=OUT+f'tmp/{k}-{p}.mp3';subprocess.run(['ffmpeg','-y','-loglevel','error','-i',source(k,p),'-map_metadata','-1','-ar','44100','-c:a','libmp3lame','-b:a',f'{KBPS[p]}k','-compression_level','0',f],check=True);parts.append(open(f,'rb').read())
    open(OUT+f'audio/{k}.mp3','wb').write(b''.join(parts));return k,len(parts[0]),len(parts[0])+len(parts[1]),os.path.splitext(source(k,'back'))[1]
if __name__=='__main__':
    for d in('audio','tmp'):os.makedirs(OUT+d,exist_ok=True)
    songs=json.load(open(HERE+'../songs.json'))
    with Pool(4) as p:R=p.map(one,songs,1);cut={k:c for k,c,*_ in R};teasers.AUDIO=OUT+'tmp/'
    for s in songs:s['cut']=cut[s['key']]
    json.dump(songs,open(OUT+'songs.json','w'),separators=(',',':'),ensure_ascii=False)
    with Pool(4) as p:T=p.map(teasers.one,songs)
    json.dump({k:v for k,v,_ in T},open(OUT+'teasers.json','w'),separators=(',',':'))
    print(len(R),'songs,',round(sum(n for *_,n,_ in R)/1e6,1),'MB,',sum(e=='.wav' for *_,e in R),'from the renders')
