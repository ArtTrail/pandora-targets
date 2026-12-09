# Builds public/targets.json: merged Pandora target list (NINA-plugin exoplanet hosts + schedule targets, no Titan).
import re, json, requests
plugin = [  # name, host, ra_deg_J2000, dec_deg_J2000, V   (from PandoraTargetCatalog.cs, PM-corrected to J2000)
("GJ 3470 b","GJ 3470",119.7743315,15.3914555,12.33),("GJ 436 b","GJ 436",175.5462226,26.7065718,10.67),
("HD 189733 b","HD 189733",300.1821377,22.7108533,7.67),("HD 260655 c","HD 260655",99.2949956,17.5648152,9.63),
("TOI-1807 b","TOI-1807",201.2833161,38.9224850,10.00),("TOI-181 b","TOI-181",352.1719592,-34.4913988,11.19),
("TOI-544 b","TOI-544",82.2899239,-0.3425619,10.78),("TOI-674 b","TOI-674",164.5874378,-36.8580930,14.20),
("V1298 Tau c","V1298 Tau",61.3316300,20.1571010,10.12),("WASP-52 b","WASP-52",348.4948232,8.7612698,12.19),
("HAT-P-11 b","HAT-P-11",297.7093644,48.0808604,9.46),("HAT-P-26 b","HAT-P-26",213.1563875,4.0600327,11.76),
("HD 110067 b","HD 110067",189.8395999,20.0277880,8.42),("L 98-59 d","L 98-59",124.5317562,-68.3129999,11.69),
("TOI-1268 b","TOI-1268",198.3892037,62.3054459,10.92),("TOI-2076 b","TOI-2076",217.3926784,39.7904291,9.14),
("TOI-3884 b","TOI-3884",181.5726544,12.5069128,15.74),("TOI-700 c","TOI-700",97.0967865,-65.5793116,13.15),
("WASP-107 b","WASP-107",188.3868504,-10.1461733,11.59),("WASP-69 b","WASP-69",315.0258205,-5.0944547,9.87),
("WASP-80 b","WASP-80",303.1673716,-2.1442198,11.84)]
sched = [  # display name, Sesame query, matching plugin name or None
("TOI-5293","TOI-5293",None),("TOI-544 b","TOI-544","TOI-544 b"),("WASP-52 b","WASP-52","WASP-52 b"),
("TOI-3714","TOI-3714",None),("HD 33793","HD 33793",None),("HD 38949","HD 38949",None),("TOI-500","TOI-500",None),
("TOI-5349","TOI-5349",None),("Gaia DR3 2646756626745054976","Gaia DR3 2646756626745054976",None),
("NGTS-1","NGTS-1",None),("TOI-270","TOI-270",None),("Gaia DR3 2368552456609447168","Gaia DR3 2368552456609447168",None),
("Gaia DR3 4834587575481479040","Gaia DR3 4834587575481479040",None),("Gaia DR3 2403936286979081472","Gaia DR3 2403936286979081472",None),
("HD 29037","HD 29037",None),("GJ 3470 b","GJ 3470","GJ 3470 b"),
("TIC 289673491","TIC 289673491",None),("Gaia DR3 2545911550549266944","Gaia DR3 2545911550549266944",None),("WD 2341+322","WD 2341+322",None)]
def sesame(q):
    r=requests.get('https://cds.unistra.fr/cgi-bin/nph-sesame/-oI/SNV?'+q,timeout=30).text
    m=re.search(r'%J\s+([\d.]+)\s+([+-][\d.]+)',r); return float(m[1]),float(m[2])
out={}
for n,h,ra,dec,v in plugin: out[n]=dict(name=n,ra=ra,dec=dec,v=v,groups=["exoplanet"])
for n,q,m in sched:
    ra,dec=sesame(q)
    if m:
        p=out[m]; p["groups"].append("schedule")
        print(f"{n}: Sesame vs plugin offset {abs(ra-p['ra'])*3600*__import__('math').cos(__import__('math').radians(dec)):.1f}\" RA, {abs(dec-p['dec'])*3600:.1f}\" Dec")
    else: out[n]=dict(name=n,ra=round(ra,7),dec=round(dec,7),v=None,groups=["schedule"])
lst=sorted(out.values(),key=lambda t:t["name"])
json.dump(lst,open("public/targets.json","w"),indent=1)
print(len(lst),"targets")
