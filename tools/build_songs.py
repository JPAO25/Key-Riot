"""Merge the composed songs into ../songs.json, in album order. Songs you haven't re-rendered keep their current entry."""
import glob,json,re,os
HERE=os.path.dirname(os.path.abspath(__file__))+'/'
songs={s['key']:s for s in json.load(open(HERE+'../songs.json'))}
for f in sorted(glob.glob(HERE+'build/m[0-9].json')+glob.glob(HERE+'build/s[567]_*.json')):
    d=json.load(open(f))
    for s in d if isinstance(d,list) else[d]:s.setdefault('lyrics',[]);songs[s['key']]=s
order=re.findall(r"'(\w+)'",' '.join(re.findall(r'songs: \[(.*?)\]',open(HERE+'../tables.js').read())))
json.dump([songs[k] for k in order],open(HERE+'../songs.json','w'),separators=(',',':'),ensure_ascii=False)
print(len(order),'songs written')
