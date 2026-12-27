# Builds public/ephemeris.json: transit ephemerides for Pandora Targets from the NASA Exoplanet Archive
# (pscomppars = confirmed planets; toi = TESS candidates for targets with no confirmed planet).
import requests, json, re, csv, io
T=json.load(open('public/targets.json',encoding='utf8'))
def tap(q):
    r=requests.get('https://exoplanetarchive.ipac.caltech.edu/TAP/sync',params={'query':q,'format':'csv'},timeout=90); r.raise_for_status()
    return list(csv.DictReader(io.StringIO(r.text)))
norm=lambda s:re.sub(r'[^a-z0-9]','',s.lower())
conf=tap("select pl_name,hostname,gaia_dr3_id,tic_id,pl_orbper,pl_orbpererr1,pl_tranmid,pl_tranmiderr1,pl_trandur,pl_ratror,pl_trandep from pscomppars where tran_flag=1 and pl_tranmid is not null and pl_orbper is not null")
toi=tap("select toi,tid,pl_tranmid,pl_tranmiderr1,pl_orbper,pl_orbpererr1,pl_trandurh,pl_trandep,tfopwg_disp from toi where pl_tranmid is not null and pl_orbper is not null")
f=lambda x:float(x) if x not in ('',None) else None
# Hosts whose transits a fixed period + epoch cannot predict: TOI-1338 b is circumbinary (transit times shift by days).
NO_LINEAR={'TOI-1338 A'}
# Planets whose archive default ephemeris is wrong for prediction, replaced with a published linear ephemeris (BJD_TDB).
# GJ 436 b: the default row (Maciejewski et al. 2014) pairs T0 from that paper's linear fit (Table 2) with the
# osculating period of its two-planet dynamical model (Table 3, 2.64388312 d); propagated to 2026 that puts mid-transit
# ~55 min early. Kokori et al. 2023 (ExoClock III) linear ephemeris agrees with the other recent papers within ~1 min.
OVERRIDE={'GJ 436 b':dict(t0=2455290.751684,t0Err=0.000052,per=2.643897621,perErr=0.000000096,ref='Kokori et al. 2023')}
out={}
for t in T:
    n=t['name']; host=re.sub(r' [b-i]$','',re.sub(r'\s*\([^)]*\)$','',n)); hn=norm(host); res=[]
    for r in conf:
        gid=(r['gaia_dr3_id'] or '').replace('Gaia DR3 ','')
        if norm(r['hostname'])==hn or (host.startswith('Gaia DR3') and gid==host.replace('Gaia DR3 ','')) or (host=='TIC 289673491' and r['tic_id']=='TIC 289673491'):
            ratio=f(r['pl_ratror']); dep=f(r['pl_trandep'])
            res.append(dict(pl=r['pl_name'],per=f(r['pl_orbper']),perErr=f(r['pl_orbpererr1']) or 0,t0=f(r['pl_tranmid']),t0Err=f(r['pl_tranmiderr1']) or 0,
                            dur=f(r['pl_trandur']),depth_ppt=(dep*10 if dep else (ratio**2*1000 if ratio else None)),status='confirmed'))
    if not res:
        m=re.match(r'TOI-(\d+)$',host)
        for r in toi:
            if (m and int(float(r['toi']))==int(m[1])) or (host=='TIC 289673491' and r['tid']=='289673491'):
                if r['tfopwg_disp'] in ('FP','FA'): continue
                res.append(dict(pl=f"TOI-{r['toi']}",per=f(r['pl_orbper']),perErr=f(r['pl_orbpererr1']) or 0,t0=f(r['pl_tranmid']),t0Err=f(r['pl_tranmiderr1']) or 0,
                                dur=f(r['pl_trandurh']),depth_ppt=(f(r['pl_trandep'])/1000 if f(r['pl_trandep']) else None),status='TESS candidate ('+(r['tfopwg_disp'] or 'unvetted')+')'))
    for x in res:
        if x['pl'] in OVERRIDE: x.update(OVERRIDE[x['pl']])
    res=[x for x in res if x['per'] and x['t0'] and x['dur']]
    if host in NO_LINEAR: res=[]
    if res: out[n]=res
json.dump(out,open('public/ephemeris.json','w'),indent=1)
for n in [t['name'] for t in T]: print(f"{n:36s}",[(x['pl'],round(x['per'],4),round(x['dur'],2),x['status'][:9]) for x in out.get(n,[])] or '-')
