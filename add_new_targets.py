# Adds the 14 targets first seen on the 12/07-12/14 Pandora schedule (Titan excluded). Idempotent.
# Gaia DR3 positions: Gaia epoch-2016 positions moved back to J2000 with Gaia proper motions. Named stars: CDS Sesame.
import json,re
N=json.load(open(r'C:\Users\Art\AppData\Local\Temp\claude\d63d992948661d5d\333109a1-a4ce-4536-be09-9c01038f7259\scratchpad\new14.json'))
T=json.load(open('public/targets.json',encoding='utf8')); have={t['name'] for t in T}
for o in N:
    name='WASP-12 b' if o['name']=='WASP-12' else o['name']
    if name in have: continue
    T.append(dict(name=name,ra=o['ra'],dec=o['dec'],v=o['v'],groups=['schedule']))
T.sort(key=lambda t:t['name'])
json.dump(T,open('public/targets.json','w',encoding='utf8'),ensure_ascii=False,indent=1); print(len(T))
