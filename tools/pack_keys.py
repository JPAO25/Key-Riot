"""Put the round, diamond, slab and hex keys made by notes.py into one sheet, ../img/keys.webp: a row per shape and colour, seven pictures across."""
import os
from PIL import Image
HERE=os.path.dirname(os.path.abspath(__file__))+'/';C=256
sh=Image.new('RGBA',(7*C,16*C))
for i,s in enumerate(('round','diamond','slab','hex')):
    for l in range(4):
        for j,k in enumerate(('note','gem','star','rec','grec','hit','ghit')):
            a=Image.open(HERE+f'build/n_{s}_{k}{l}.png').convert('RGBA');a=a.resize((C,round(a.height*C/a.width)),Image.LANCZOS);sh.paste(a,(j*C,(i*4+l)*C+(C-a.height)//2))
sh.save(HERE+'../img/keys.webp','WEBP',quality=88,method=6);print(os.path.getsize(HERE+'../img/keys.webp')//1000,'KB')
