import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/';os.makedirs(HERE+'build',exist_ok=True)
import json,subprocess,numpy as np
SR=44100;H=88;Nn=512
for s in json.load(open(HERE+'../songs.json')):
    for part in('lead','back'):
        x=np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',HERE+f"../audio/{s['key']}-{part}.mp3",'-f','f32le','-ac','1','-'],capture_output=True).stdout,np.float32)
        e=int(SR*.42);z=np.argmax(np.abs(x[:e])>np.abs(x[:e]).max()*.5)/SR+.4
        fr=np.lib.stride_tricks.sliding_window_view(x,Nn)[::H]
        L=np.log(1e-3+np.abs(np.fft.rfft(fr*np.hanning(Nn),axis=1)));f=np.maximum(L[2:]-L[:-2],0).sum(1);tt=(np.arange(len(f))*H+H+Nn/2)/SR
        T=np.array(sorted({n[0] for n in s['charts']['hard']}));lag=np.arange(-.1,.1,.001)
        for nm,q in(('1st half',T[:len(T)//2]),('2nd half',T[len(T)//2:])):
            c=np.array([np.interp(q+z+l,tt,f).mean() for l in lag]);print(s['key'],part,nm,'peak lag %+d ms'%round(lag[c.argmax()]*1000),'peak/median %.1f'%(c.max()/np.median(c)))
