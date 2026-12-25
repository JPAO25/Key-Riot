"""Work out how much to turn each song up or down, and store it as `gain` in ../songs.json. usage: loudness.py

Every song is brought to the same loudness, and none is left so loud that its two stems together clip. Run it after build_songs.py."""
import json,os,re,subprocess
from multiprocessing import Pool
HERE=os.path.dirname(os.path.abspath(__file__))+'/';LUFS,PEAK=-14.5,-.5
def gain(back,lead):
    e=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',back,'-i',lead,'-filter_complex','[0][1]amix=2:normalize=0,atrim=start=0.5,ebur128=peak=sample','-f','null','-'],capture_output=True,text=True,check=True).stderr
    loud,peak=(float(re.findall(p,e)[-1]) for p in(r'I:\s+(-?[\d.]+) LUFS',r'Peak:\s+(-?[\d.]+) dBFS'))
    return round(10**(min(LUFS-loud,PEAK-peak)/20),3)
def one(k):return k,gain(HERE+f'../audio/{k}-back.mp3',HERE+f'../audio/{k}-lead.mp3')
if __name__=='__main__':
    songs=json.load(open(HERE+'../songs.json'))
    with Pool() as p:G=dict(p.map(one,[s['key'] for s in songs]))
    for s in songs:s['gain']=G[s['key']]
    json.dump(songs,open(HERE+'../songs.json','w'),separators=(',',':'),ensure_ascii=False);print(len(G),'songs, gain',min(G.values()),'to',max(G.values()))
