import json,csv
d=json.load(open('public/targets.json',encoding='utf8'))
g=json.load(open('gaia_g_mags.json'))
def hms(deg):
    s=round(deg/15*3600,2)%86400; h=int(s//3600); m=int(s%3600//60); return f"{h:02d} {m:02d} {s%60:05.2f}"
def dms(deg):
    sg='-' if deg<0 else '+'; s=round(abs(deg)*3600,2); dd=int(s//3600); m=int(s%3600//60); return f"{sg}{dd:02d} {m:02d} {s%60:05.2f}"
with open('Pandora_Targets_NINA.csv','w',newline='',encoding='utf-8') as f:
    # NINA ExoPlanets plugin "Manual" catalog = strict, case-sensitive lowercase headers (ManualVarStarMap).
    # EVERY mapped column must be in the header (.Default() does NOT make a header optional).
    # epoch/period 0 => no events computed => star listed by all-night observability.
    w=csv.writer(f,lineterminator='\r\n')
    w.writerow(['name','v','amplitude','ra','dec','epoch','period','ocrange','phase','type','comments'])
    for t in sorted(d,key=lambda t:t['name']):
        v=t.get('vm') if t.get('vm') is not None else (round(g[t['name']][1],2) if t['name'] in g else 12.0)
        w.writerow([t['name'],v,1,hms(t['ra']),dms(t['dec']),0,0,0,0,'--',''])
