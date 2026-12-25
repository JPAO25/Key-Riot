"""Combine the small note and gear pictures in icons/ into ../icons.js, so the game loads one file instead of sixty."""
import base64,glob,json,os
HERE=os.path.dirname(os.path.abspath(__file__))+'/'
R=[f"  {os.path.basename(f)[:-5]}: 'data:image/webp;base64,{base64.b64encode(open(f,'rb').read()).decode()}'" for f in sorted(glob.glob(HERE+'icons/*.webp'))]
open(HERE+'../icons.js','w').write("'use strict';\n// Made by tools/pack_icons.py. The note and gear pictures, in one file.\nconst ICON = {\n"+',\n'.join(R)+' };\n')
print(len(R),'icons')
