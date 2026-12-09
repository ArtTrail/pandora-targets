import json,re,urllib.request,urllib.parse,csv,io,math,time
d=json.load(open('public/targets.json',encoding='utf8'))
URL='https://gea.esac.esa.int/tap-server/tap/sync'
def q(adql):
    data=urllib.parse.urlencode({'REQUEST':'doQuery','LANG':'ADQL','FORMAT':'csv','QUERY':adql}).encode()
    for k in range(5):
        try: return list(csv.DictReader(io.StringIO(urllib.request.urlopen(urllib.request.Request(URL,data),timeout=90).read().decode())))
        except Exception as e: print('retry',e);time.sleep(5)
    return []
res={}
for t in d:
    if t['v'] is not None: continue
    m=re.search(r'Gaia DR3 (\d+)',t['name'])
    if m: rows=q(f"SELECT source_id,phot_g_mean_mag AS gmag,bp_rp,ra,dec FROM gaiadr3.gaia_source WHERE source_id={m.group(1)}")
    else: rows=q(f"SELECT source_id,phot_g_mean_mag AS gmag,bp_rp,ra,dec FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{t['ra']},{t['dec']},0.0125))")
    for r in rows:
        r['dist']=math.hypot((float(r['ra'])-t['ra'])*math.cos(math.radians(t['dec'])),float(r['dec'])-t['dec'])*3600
    rows=sorted([r for r in rows if r['gmag']],key=lambda r:float(r['gmag']))
    res[t['name']]=rows[:3]
    print(t['name'],[(r['source_id'],r['gmag'],r['bp_rp'][:5],round(r['dist'],1)) for r in rows[:3]])
json.dump(res,open('gaia_mags_raw.json','w'))
