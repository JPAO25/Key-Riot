import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/';os.makedirs(HERE+'build/people/anim',exist_ok=True)
import json,glob,os,re,numpy as np
from PIL import Image
O=HERE+'../img/';hd={'nova':(354,196),'riff':(356,135),'koa':(356,148),'dazzle':(353,159),'scratch':(355,123)}
lut=lambda a,g:np.clip((a/255.)**g*255,0,255)
def sv(im,p,q=84):im.save(p,'WEBP',quality=q,method=5)
def lift(im,g):a=np.asarray(im.convert('RGBA')).astype(float);a[...,:3]=lut(a[...,:3],g);return Image.fromarray(a.astype(np.uint8))
def gild(im):                                 # the solid gold guitar renders pale, so its yellow parts are deepened; the white and steel stay
    a=np.asarray(im.convert('RGBA')).astype(float);w=np.clip((a[...,0]-a[...,2])/70,0,1)[...,None];a[...,:3]*=1-w*np.array([.04,.20,.62]);return Image.fromarray(a.astype(np.uint8))
n=0
for f in glob.glob(HERE+'build/people/*.png'):
    b=os.path.basename(f)[:-4]
    if b.startswith(('test','face','full_')):continue
    im=Image.open(f)
    if b.endswith('i_gold'):im=gild(im)
    if b.startswith('thumb_'):
        im=lift(im,.75);im=im.crop(im.getbbox());s=170/max(im.size);im=im.resize((max(1,round(im.width*s)),max(1,round(im.height*s))),Image.LANCZOS);c=Image.new('RGBA',(180,180));c.paste(im,((180-im.width)//2,(180-im.height)//2));sv(c,HERE+'icons/t_'+b[6:]+'.webp',86)
    elif b.startswith('boss_'):
        a=np.asarray(lift(im,.78)).astype(float);h=a.shape[0];y=np.arange(h)/h;a[...,3]*=np.clip((1-y)/.16,0,1)[:,None]**1.2;sv(Image.fromarray(a.astype(np.uint8)),O+b[5:]+'.webp',86)
    else:sv(lift(im,.82),O+'h_'+b+'.webp');n+=1
    m=re.match(r'riff_(b_\w+)$',b)
    if m:
        t=lift(im,.75);t=t.crop(t.getbbox());t.thumbnail((172,172),Image.LANCZOS);c=Image.new('RGBA',(180,180));c.paste(t,((180-t.width)//2,(180-t.height)//2));sv(c,HERE+'icons/t_'+m[1]+'.webp',86)
print(n,'layers')
p=HERE+'../heroes.js';s=open(p).read();s=re.sub(r'HEAD = (/\*HEAD\*/)?\{[^}]*\};','HEAD = { '+', '.join(f'{k}: [{a}, {b}]' for k,(a,b) in hd.items())+' };',s);open(p,'w').write(s)
# playing poses: one sheet per hero and instrument, picking arm on the first row and fretting hand on the second
MODE=dict(i_start='strum',i_flame='strum',i_uke='strum',i_keytar='keys',i_boom='tap',i_mic='grip');RC={};RN={};NEW=['i_coffin','i_katana','i_violin','i_gold','i_painted','i_clock','i_lava']   # the later instruments have their own crop
A=HERE+'build/people/anim/'
def px(r):                                    # the pixels Blender really renders for a border
    f=np.float32;return [int(f(r[0]/700)*f(700)),700-int(f(1-r[1]/700)*f(700)),int(f(r[2]/700)*f(700)),700-int(f(1-r[3]/700)*f(700))]
for k in hd:
  for K_,rc,mo in((k,RC,MODE),(k+'_new',RN,dict.fromkeys(NEW,'strum'))):
    if not os.path.exists(A+K_+'.json'):continue
    R,L=[px(r) for r in json.load(open(A+K_+'.json'))];rc[k]=[R,L]
    for g,m in mo.items():
        if not os.path.exists(A+f'{k}_{g}_L_3.png'):continue
        rw,rh,lw,lh=R[2]-R[0],R[3]-R[1],L[2]-L[0],L[3]-L[1];sh=Image.new('RGBA',(max(5*rw,4*lw),rh+lh))
        for n_,b,side,w_,h_,y in((5,f'body_{m}','R',rw,rh,0),(4,'body_L','L',lw,lh,rh)):
            for i in range(n_):
                a=Image.open(A+f'{K_}_{b}_{i}.png').convert('RGBA');q=Image.open(A+f'{k}_{g}_{side}_{i}.png').convert('RGBA');a.alpha_composite(gild(q) if g=='i_gold' else q);assert a.size==(w_,h_),(a.size,w_,h_);sh.paste(a,(i*w_,y))
        sv(lift(sh,.82),O+f'h_{k}_play_{g}.webp')
for nm,rc in(('PLAY',RC),('PLAY2',RN)):
    if rc:s=open(p).read();s=re.sub(r'const '+nm+r' = \{[^}]*\};','const '+nm+' = { '+', '.join(f'{k}: {json.dumps(v)}' for k,v in rc.items())+' };',s);open(p,'w').write(s)
print(len(RC or RN),'heroes can play')
# bosses and their crew playing: six poses side by side (five strokes, then the attack), cropped alike. FULL holds each cell's size and where the feet are
FU={}
for f in sorted(glob.glob(HERE+'build/people/full_*_0.png')):
    k=os.path.basename(f)[5:-6];fr=[p for p in [HERE+f'build/people/full_{k}_{i}.png' for i in(0,1,2,3,4,'solo')] if os.path.exists(p)];im=[lift(Image.open(p),.78) for p in fr]
    bb=[i.getchannel('A').point(lambda v:255*(v>10)).getbbox() for i in im];x0,y0,x1,y1=min(b[0] for b in bb),min(b[1] for b in bb),max(b[2] for b in bb),max(b[3] for b in bb);sh=Image.new('RGBA',((x1-x0)*len(im),y1-y0))
    for n_,i in enumerate(im):sh.paste(i.crop((x0,y0,x1,y1)),(n_*(x1-x0),0))
    sv(sh,O+f'f_{k}.webp',82);FU[k]=[x1-x0,y1-y0,450-x0,829-y0]
if FU:
    q=HERE+'../tables.js';s=open(q).read();line='const FULL = { '+', '.join(f'{k}: {json.dumps(v)}' for k,v in FU.items())+' };';s=re.sub(r'const FULL = \{[^}]*\};',lambda m:line,s) if 'const FULL' in s else s.rstrip('\n')+'\n'+line+'\n';open(q,'w').write(s)
print(len(FU),'full-length players')
import subprocess,sys;subprocess.run([sys.executable,HERE+'pack_icons.py'],check=True)
