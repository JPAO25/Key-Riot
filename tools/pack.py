import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/';os.makedirs(HERE+'build/people/anim',exist_ok=True)
import json,glob,os,re,numpy as np
from PIL import Image
O=HERE+'../img/';hd={'nova':(354,196),'riff':(356,135),'koa':(356,148),'dazzle':(353,159),'scratch':(355,123)}
lut=lambda a,g:np.clip((a/255.)**g*255,0,255)
def sv(im,p,q=84):im.save(p,'WEBP',quality=q,method=5)
def lift(im,g):a=np.asarray(im.convert('RGBA')).astype(float);a[...,:3]=lut(a[...,:3],g);return Image.fromarray(a.astype(np.uint8))
n=0
for f in glob.glob(HERE+'build/people/*.png'):
    b=os.path.basename(f)[:-4]
    if b.startswith(('test','face')):continue
    im=Image.open(f)
    if b.startswith('thumb_'):
        im=lift(im,.75);im=im.crop(im.getbbox());s=170/max(im.size);im=im.resize((max(1,round(im.width*s)),max(1,round(im.height*s))),Image.LANCZOS);c=Image.new('RGBA',(180,180));c.paste(im,((180-im.width)//2,(180-im.height)//2));sv(c,O+'t_'+b[6:]+'.webp',86)
    elif b.startswith('boss_'):
        a=np.asarray(lift(im,.78)).astype(float);h=a.shape[0];y=np.arange(h)/h;a[...,3]*=np.clip((1-y)/.16,0,1)[:,None]**1.2;sv(Image.fromarray(a.astype(np.uint8)),O+b[5:]+'.webp',86)
    else:sv(lift(im,.82),O+'h_'+b+'.webp');n+=1
    m=re.match(r'riff_(b_\w+)$',b)
    if m:
        t=lift(im,.75);t=t.crop(t.getbbox());t.thumbnail((172,172),Image.LANCZOS);c=Image.new('RGBA',(180,180));c.paste(t,((180-t.width)//2,(180-t.height)//2));sv(c,O+'t_'+m[1]+'.webp',86)
print(n,'layers')
p=HERE+'../heroes.js';s=open(p).read();s=re.sub(r'HEAD = (/\*HEAD\*/)?\{[^}]*\};','HEAD = { '+', '.join(f'{k}: [{a}, {b}]' for k,(a,b) in hd.items())+' };',s);open(p,'w').write(s)
# playing poses: one sheet per hero and instrument, picking arm on the first row and fretting hand on the second
MODE=dict(i_start='strum',i_flame='strum',i_uke='strum',i_keytar='keys',i_boom='tap',i_mic='grip');RC={};A=HERE+'build/people/anim/'
def px(r):                                    # the pixels Blender really renders for a border
    f=np.float32;return [int(f(r[0]/700)*f(700)),700-int(f(1-r[1]/700)*f(700)),int(f(r[2]/700)*f(700)),700-int(f(1-r[3]/700)*f(700))]
for k in hd:
    if not os.path.exists(A+k+'.json'):continue
    R,L=[px(r) for r in json.load(open(A+k+'.json'))];RC[k]=[R,L]
    for g,m in MODE.items():
        if not os.path.exists(A+f'{k}_{g}_L_3.png'):continue
        rw,rh,lw,lh=R[2]-R[0],R[3]-R[1],L[2]-L[0],L[3]-L[1];sh=Image.new('RGBA',(max(5*rw,4*lw),rh+lh))
        for n_,b,side,w_,h_,y in((5,f'body_{m}','R',rw,rh,0),(4,'body_L','L',lw,lh,rh)):
            for i in range(n_):
                a=Image.open(A+f'{k}_{b}_{i}.png').convert('RGBA');a.alpha_composite(Image.open(A+f'{k}_{g}_{side}_{i}.png').convert('RGBA'));assert a.size==(w_,h_),(a.size,w_,h_);sh.paste(a,(i*w_,y))
        sv(lift(sh,.82),O+f'h_{k}_play_{g}.webp')
if RC:
    s=open(p).read();s=re.sub(r'const PLAY = (/\*PLAY\*/)?\{[^}]*\};','const PLAY = { '+', '.join(f'{k}: {json.dumps(v)}' for k,v in RC.items())+' };',s);open(p,'w').write(s)
print(len(RC),'heroes can play')
