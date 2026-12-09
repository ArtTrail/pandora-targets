"""Add Gaia DR3 G mag ('g') to every target in public/targets.json.
Source: local StarFix catalog (%AppData%\StarFix\gaia_catalog, nested HEALPix nside 4, field 'mag' = Gaia G),
so no Gaia archive access is needed. Cache/overrides: gaia_g_mags.json {name: [source_id, G]}.
Match: brightest star within 10 arcsec of the target position, either at the catalog epoch (2016.0)
or proper-motion-corrected back to 2000.0 (targets are J2000). Prints G-V so mismatches are visible.
Run after build_targets.py / add_new_targets.py / apply_vsx_names.py / build_ephemeris.py."""
import json,os,math,numpy as np
import astropy.units as u
from astropy_healpix import HEALPix
d=json.load(open('public/targets.json',encoding='utf8'))
g=json.load(open('gaia_g_mags.json'))
hp=HEALPix(nside=4,order='nested'); cat=os.path.join(os.environ['APPDATA'],'StarFix','gaia_catalog')
for t in d:
    if t['name'] in g: continue
    px=hp.cone_search_lonlat(t['ra']*u.deg,t['dec']*u.deg,120*u.arcsec)
    best=None; c=math.cos(math.radians(t['dec']))
    for p in px:
        z=np.load(os.path.join(cat,f'pixel_{int(p):04d}.npz'))
        for ep,sc in (('2016',0),('2000',-16)):
            ra=z['ra']+z['pmra']*sc/3.6e6/c; dec=z['dec']+z['pmdec']*sc/3.6e6
            dist=np.hypot((ra-t['ra'])*c,dec-t['dec'])*3600
            for i in np.where(dist<10)[0]:
                if best is None or z['mag'][i]<best[1]: best=(str(z['source_id'][i]),float(z['mag'][i]),float(dist[i]),ep)
    if best is None: print('NO MATCH',t['name']);continue
    g[t['name']]=[best[0],best[1]]
    print(t['name'],best[0],round(best[1],2),'sep',round(best[2],1),best[3],'V=',t['v'],'G-V=',None if t['v'] is None else round(best[1]-t['v'],2))
json.dump(g,open('gaia_g_mags.json','w'))
for t in d: t['g']=round(g[t['name']][1],2) if t['name'] in g else None
json.dump(d,open('public/targets.json','w',encoding='utf8'),indent=1,ensure_ascii=False)
print('with g:',sum(1 for t in d if t['g'] is not None),'of',len(d))
