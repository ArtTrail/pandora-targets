"""Query VSX (VizieR B/vsx/vsx via the CfA mirror) for every target; cache to vsx_raw.json."""
import json,urllib.request,time
d=json.load(open('public/targets.json',encoding='utf8'))
out={}
for t in d:
    u=f"https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=B/vsx/vsx&-c={t['ra']:.6f}{t['dec']:+.6f}&-c.rs=20&-out.max=20&-out.all=1&-out.add=_r&-sort=_r"
    for k in range(4):
        try:
            txt=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=60).read().decode(errors='replace'); break
        except Exception as e: txt=None;time.sleep(4)
    if txt is None: out[t['name']]='ERR';print('ERR',t['name']);continue
    lines=[l for l in txt.split('\n') if l and not l.startswith('#')]
    rows=[]
    if lines:
        hdr=lines[0].split('\t')
        for l in lines[1:]:
            if l.startswith('-') or not l.strip(): continue
            r=dict(zip(hdr,l.split('\t')))
            if '_r' in r and r['_r'].strip(): rows.append({k:v.strip() for k,v in r.items()})
    out[t['name']]=rows
    print(t['name'],[(r.get('Name'),r.get('Type'),r.get('max'),r.get('min'),r.get('_r')) for r in rows[:3]],flush=True)
json.dump(out,open('vsx_raw.json','w'),indent=1)
