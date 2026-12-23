"""Add 'tic' and 'tois' to public/targets.json from ExoFOP-TESS (https://exofop.ipac.caltech.edu/tess/).
Every TIC star has an ExoFOP page, so only TESS Objects of Interest are recorded:
  tois = [{"toi": "TOI 5094.01", "disp": "KP"}, ...]   (empty list = no TOI on ExoFOP)
  disp = TFOP disposition (falls back to the TESS one): KP known planet, CP confirmed, PC candidate, FP/FA false positive/alarm, APC ambiguous.
Lookup: ExoFOP by name (a "(VSX name)" suffix and a trailing planet letter are dropped); names ExoFOP does not know are
resolved (as are names that match several TIC stars) to a TIC ID by a 10 arcsec cone search of TIC 8.2 (VizieR IV/39/tic82, nearest star).
Answers are cached in exofop_raw.json; run with --refresh to fetch everything again (TOI lists change).
Run after apply_v_mags.py."""
import json,re,sys,time,requests
UA={'User-Agent':'Mozilla/5.0'}
CACHE='exofop_raw.json'
try: cache=json.load(open(CACHE,encoding='utf8'))
except FileNotFoundError: cache={}
if '--refresh' in sys.argv: cache={}

def exofop(id_):
    for k in range(4):
        try:
            r=requests.get('https://exofop.ipac.caltech.edu/tess/target.php',params={'json':'','id':id_},headers=UA,timeout=60)
            if r.text.lstrip().startswith('{'):
                j=r.json()
                return j if 'basic_info' in j else None   # an ambiguous name gives a list of TIC matches, not a target
            if 'No TIC object found' in r.text: return None
        except requests.RequestException: pass
        time.sleep(5)
    raise SystemExit(f'ExoFOP did not answer for {id_}')

def tic_by_cone(ra,dec):
    r=requests.get('https://vizier.cfa.harvard.edu/viz-bin/asu-tsv',params={'-source':'IV/39/tic82','-c':f'{ra} {dec}','-c.rs':'10','-out':'TIC','-out.add':'_r','-sort':'_r'},timeout=90)
    rows=[l.split('\t') for l in r.text.splitlines() if l and not l.startswith('#') and re.match(r'\s*[\d.]+\t\s*\d+',l)]
    return rows[0][1].strip() if rows else None

d=json.load(open('public/targets.json',encoding='utf8'))
for t in d:
    n=t['name']
    if n not in cache:
        q=re.sub(r'\s+[b-h]$','',re.sub(r'\s*\(.*\)$','',n))
        j=exofop(q); how='name'
        if j is None:
            tic=tic_by_cone(t['ra'],t['dec']); how='TIC cone'
            j=exofop(tic) if tic else None
        if j is None: raise SystemExit(f'no ExoFOP/TIC match for {n}')
        cache[n]={'how':how,'tic':j['basic_info']['tic_id'],
                  'tois':[{'toi':o['toi'],'disp':(o.get('disp_tfop') or o.get('disp_tess') or '').strip()} for o in j['tois']]}
        json.dump(cache,open(CACHE,'w',encoding='utf8'),indent=1,ensure_ascii=False)
        time.sleep(0.5)
    c=cache[n]; t['tic']=c['tic']; t['tois']=c['tois']
    print(f"{n[:42]:42} TIC {c['tic']:>10} ({c['how']}) {', '.join(o['toi']+' '+o['disp'] for o in c['tois']) or '-'}",flush=True)
json.dump(d,open('public/targets.json','w',encoding='utf8'),indent=1,ensure_ascii=False)
print(sum(1 for t in d if t['tois']),'of',len(d),'targets have a TOI')
