"""Add V magnitude 'vm' and its source 'vsrc' (plus 'bprp') to public/targets.json.
Priority: 1) 'list'  = V from the original target list (ignored when it equals Gaia G, i.e. a G in disguise)
          2) 'VSX'   = VSX V-band max magnitude (vsx_raw.json from fetch_vsx.py)
          3) 'Gaia synth' = Gaia DR3 synthetic JKC V (synthetic_photometry_gspc)
          4) 'Gaia conv.' = V from G and BP-RP (Riello+2021 Table C.2: G-V = -0.02704+0.01424x-0.2156x^2+0.01426x^3, x=BP-RP, valid -0.5..2.75, rms 0.046)
Also sets 'vsx' (VSX name) and 'vsxType'; vsx=None means the star is not in VSX under any name.
Needs gaia_g_mags.json (source ids) and Gaia archive access. Run after apply_gaia_g.py (and fetch_vsx.py)."""
import json,csv,io,urllib.request,urllib.parse,time
d=json.load(open('public/targets.json',encoding='utf8')); g=json.load(open('gaia_g_mags.json')); vsx=json.load(open('vsx_raw.json'))
URL='https://gea.esac.esa.int/tap-server/tap/sync'
def q(adql):
    data=urllib.parse.urlencode({'REQUEST':'doQuery','LANG':'ADQL','FORMAT':'csv','QUERY':adql}).encode()
    for k in range(8):
        try:
            txt=urllib.request.urlopen(urllib.request.Request(URL,data),timeout=90).read().decode()
            if txt.startswith('source_id'): return list(csv.DictReader(io.StringIO(txt)))
        except Exception as e: pass
        print('retry',flush=True); time.sleep(6)
    raise SystemExit('Gaia query failed')
ids=[g[t['name']][0] for t in d if t['name'] in g]
rows=q("SELECT g.source_id,g.phot_g_mean_mag,g.bp_rp,s.v_jkc_mag FROM gaiadr3.gaia_source AS g LEFT OUTER JOIN gaiadr3.synthetic_photometry_gspc AS s USING (source_id) WHERE g.source_id IN (%s)"%','.join(ids))
G={r['source_id']:r for r in rows}
f=lambda s:float(s) if s not in ('',None) else None
for t in d:
    gi=g.get(t['name']); r=G.get(gi[0]) if gi else None
    gm=gi[1] if gi else None; bprp=f(r['bp_rp']) if r else None; syn=f(r['v_jkc_mag']) if r else None
    t['bprp']=round(bprp,3) if bprp is not None else None
    mm=vsx.get(t['name']); mm=mm[1] if isinstance(mm,list) and len(mm)>1 and float(mm[1]['_r'])<=5 else None   # only a VSX star within 5 arcsec is the target (20 arcsec search also returns unrelated neighbours)
    t['vsx']=mm['Name'] if mm else None; t['vsxType']=(mm['Type'] or None) if mm else None   # None = not in VSX (searched 20 arcsec; re-checked at 2 arcmin 2026-12-09)
    vm=src=None
    if t.get('v') is not None and not (gm is not None and abs(t['v']-gm)<0.006): vm,src=t['v'],'list'
    if vm is None:
        m=mm
        if m and m['n_max']=='V' and m['max']: vm,src=float(m['max']),'VSX'
    if vm is None and syn is not None: vm,src=syn,'Gaia synth'
    if vm is None and gm is not None and bprp is not None and -0.5<=bprp<=2.75:
        vm,src=gm-(-0.02704+0.01424*bprp-0.2156*bprp**2+0.01426*bprp**3),'Gaia conv.'
    t['vm']=round(vm,2) if vm is not None else None; t['vsrc']=src
    print(f"{t['name'][:40]:40} G={gm} bprp={t['bprp']} list={t.get('v')} synth={syn and round(syn,2)} -> V={t['vm']} ({src})")
json.dump(d,open('public/targets.json','w',encoding='utf8'),indent=1,ensure_ascii=False)
