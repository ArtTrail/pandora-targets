import urllib.request,urllib.parse,csv,io,json,time,sys
URL='https://gea.esac.esa.int/tap-server/tap/sync'
ra,dec,rad=float(sys.argv[1]),float(sys.argv[2]),0.30
q=f"""SELECT g.source_id,g.ra,g.dec,g.pmra,g.pmdec,g.phot_g_mean_mag AS g,g.bp_rp,g.ruwe,g.phot_variable_flag AS varflag,g.phot_bp_rp_excess_factor AS exc,
s.v_jkc_mag AS v,s.r_jkc_mag AS r,s.i_jkc_mag AS i,s.b_jkc_mag AS b
FROM gaiadr3.gaia_source AS g LEFT JOIN gaiadr3.synthetic_photometry_gspc AS s ON g.source_id=s.source_id
WHERE 1=CONTAINS(POINT('ICRS',g.ra,g.dec),CIRCLE('ICRS',{ra},{dec},{rad})) AND g.phot_g_mean_mag<18"""
data=urllib.parse.urlencode({'REQUEST':'doQuery','LANG':'ADQL','FORMAT':'csv','QUERY':q}).encode()
for k in range(6):
    try:
        t=urllib.request.urlopen(urllib.request.Request(URL,data),timeout=180).read().decode();break
    except Exception as e: print('retry',e);time.sleep(8)
else: sys.exit('failed')
rows=list(csv.DictReader(io.StringIO(t)))
out=[]
for r in rows:
    f=lambda k:float(r[k]) if r[k] not in('','null') else None
    out.append({'id':r['source_id'],'ra':f('ra'),'dec':f('dec'),'pmra':f('pmra'),'pmdec':f('pmdec'),'g':f('g'),'bprp':f('bp_rp'),'ruwe':f('ruwe'),'var':r['varflag'],'exc':f('exc'),'v':f('v'),'r':f('r'),'i':f('i'),'b':f('b')})
json.dump(out,open(''+sys.argv[3]+'','w'))
print(len(out),'stars;',sum(1 for o in out if o['v'] is not None),'with synthetic V')
