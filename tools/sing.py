import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/';os.makedirs(HERE+'build',exist_ok=True)
import numpy as np, pyworld as pw
from scipy.signal import resample_poly
from kokoro_onnx import Kokoro
K=Kokoro(HERE+'build/kokoro-v1.0.onnx',HERE+'build/voices-v1.0.bin');FP=5.0
import os,pickle
C=pickle.load(open(HERE+'build/ana.pkl','rb')) if os.path.exists(HERE+'build/ana.pkl') else {}
def ana(ipa,voice):
    if (ipa,voice) in C:return C[ipa,voice]
    a,sr=K.create(ipa+'.',voice=voice,speed=.95,is_phonemes=True);a=a.astype(np.float64)
    e=np.convolve(a**2,np.ones(240)/240,'same')**.5;on=np.where(e>e.max()*.03)[0];a=a[max(0,on[0]-240):on[-1]+480]
    f0,t=pw.harvest(a,sr,f0_floor=65 if voice[1]=='m' else 90,f0_ceil=500,frame_period=FP);sp=pw.cheaptrick(a,f0,t,sr);ap=pw.d4c(a,f0,t,sr)
    n=len(f0);h=int(sr*FP/1000);en=np.array([np.sqrt((a[max(0,i*h-h):i*h+h]**2).mean()) for i in range(n)])
    lo=sp[:,:int(1000/sr*sp.shape[1]*2)].sum(1)/sp.sum(1)
    good=(f0>0)&(en>en.max()*.42);best=(0,0);i=0
    while i<n:
        if good[i]:
            j=i
            while j<n and (good[j] or good[j+1:j+4].any()):j+=1
            if j-i>best[1]-best[0]:best=(i,j)
            i=j
        else:i+=1
    C[ipa,voice]=(f0,sp,ap,best,n,sr);pickle.dump(C,open(HERE+'build/ana.pkl','wb'));return C[ipa,voice]
def sing(ipa,midi,length,prev=None,voice='af_heart',cents=0,vib=.35,crisp=1.0):
    """returns audio at 44100 and the seconds before the vowel starts"""
    f0,sp,ap,(v0,v1),n,sr=ana(ipa,voice);ms=1000/FP
    pre=min(v0,int(.17*ms));cod=min(n-v1,int((.22 if crisp>1 and length>.3 else .14)*ms));L=max(int(length*ms)-cod,int(.09*ms));nv=v1-v0
    if L>=nv:   # natural attack and glide, long steady middle
        a,b=int(nv*.38),int(nv*.6);mid=L-a-(nv-b);vm=np.concatenate([np.arange(a),np.linspace(a,b,max(mid,1)),np.arange(b,nv)])[:L]
    else:vm=np.linspace(0,nv-1,L)
    m=np.concatenate([np.arange(v0-pre,v0),v0+vm,np.arange(v1,v1+cod)]);m=np.clip(m,0,n-1);i0=m.astype(int);i1=np.minimum(i0+1,n-1);fr=(m-i0)[:,None]
    S=np.ascontiguousarray(np.exp(np.log(sp[i0])*(1-fr)+np.log(sp[i1])*fr));A=np.ascontiguousarray(ap[i0]*(1-fr)+ap[i1]*fr)
    N=len(m);t=(np.arange(N)-pre)*FP/1000;nt=np.full(N,midi+cents/100)
    if prev is not None:nt+=(prev-midi)*np.exp(-np.maximum(t+.03,0)/.03)*(t<.3)
    nt+=vib*np.sin(2*np.pi*5.5*t)*np.clip((t-.28)/.3,0,1)
    F=440*2**((nt-69)/12);F[f0[i0]==0]=0
    y=pw.synthesize(F,S,A,sr,FP);y=resample_poly(y,147,80);y=y*np.interp(np.arange(len(y))/44100*ms,[0,max(pre-3,0),pre+4,max(N-cod-6,pre+5),max(N-cod+2,pre+6),N],[crisp,crisp,1,1,crisp,crisp]);r=int(.012*44100);y[:r]*=np.linspace(0,1,r);y[-r:]*=np.linspace(1,0,r)
    return y,pre*FP/1000
