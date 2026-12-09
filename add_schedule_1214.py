# Adds the targets first seen on the 12/14-12/21 Pandora schedule chart (from the Pandora team) that were missing.
# Excluded: Titan (moves); Gaia DR3 303612616839634560 (the ID read from the chart image is wrong: it is a G=14.3 object, no bright one-digit variant exists).
# Coordinates: SIMBAD ICRS, epoch J2000 (proper motion applied), 2026-12-09. NGC 1433 SN uses the galaxy centre (SN position unknown).
# Idempotent. Run after build_targets.py, before apply_vsx_names.py / build_ephemeris.py.
import json
L=[("TOI-3757 b","06 04 00.8904","+55 01 12.5938"),("GJ 367 b","09 44 29.8368","-45 46 35.4276"),("WASP-84 b","08 44 25.7032","+01 51 36.1055"),
("TIC 130645536","07 03 57.3152","-43 36 28.9259"),("GD 71","05 52 27.6199","+15 53 13.2289"),("HD 31128","04 52 09.9097","-27 03 50.9401"),
("WD 0320-539","03 22 14.8201","-53 45 16.4734"),("NGC 1433 SN","03 42 01.4847","-47 13 18.9291"),
("Gaia DR3 2560587969195507968","01 39 00.8064","+03 12 05.9647"),("Gaia DR3 5605320762428007424","07 24 26.4882","-30 55 31.6157"),
("Gaia DR3 2463858571180401024","01 38 38.9995","-10 41 16.7249"),("Gaia DR3 2482164924387290752","01 25 20.1848","-05 01 42.3653"),
("Gaia DR3 2484539938222707968","01 37 23.8596","-02 11 03.2527")]
def deg(s,hours):
    sg=-1 if s.startswith('-') else 1; a,b,c=[float(x) for x in s.lstrip('+-').split()]; v=sg*(a+b/60+c/3600); return round(v*15 if hours else v,7)
T=json.load(open('public/targets.json',encoding='utf8')); have={t['name'] for t in T}; n0=len(T)
for n,ra,dec in L:
    if n in have: continue
    T.append(dict(name=n,ra=deg(ra,True),dec=deg(dec,False),v=None,groups=['schedule']))
T.sort(key=lambda t:t['name'])
json.dump(T,open('public/targets.json','w',encoding='utf8'),ensure_ascii=False,indent=1); print(n0,'->',len(T))
