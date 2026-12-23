"""Merge the composed songs into ../songs.json, in album order."""
import json,re,os
HERE=os.path.dirname(os.path.abspath(__file__))+'/'
songs={}
for f in('m1','m2','m4'):
    for s in json.load(open(HERE+f'build/{f}.json')):s.setdefault('lyrics',[]);songs[s['key']]=s
order=re.findall(r"'(\w+)'",' '.join(re.findall(r'songs: \[(.*?)\]',open(HERE+'../tables.js').read())))
json.dump([songs[k] for k in order],open(HERE+'../songs.json','w'),separators=(',',':'),ensure_ascii=False)
print(len(order),'songs written')
