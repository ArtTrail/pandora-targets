# Appends the VSX primary name in parentheses to targets whose VSX name differs from the host-star name.
# Source: VSX copy on VizieR (B/vsx/vsx) cone search, 2026-12-03. Idempotent. Run from this folder.
import json
VSX={"HD 189733 b":"V0452 Vul","HD 33793":"VZ Pic","TOI-1268 b":"Gaia DR3 1675923009431370880",
     "TOI-1807 b":"Gaia DR3 1476485996883837184","TOI-181 b":"ASASSN-V J232841.41-342929.1","TOI-500":"NSV 3402",
     "TIC 289673491":"6 Cet","TIC 130645536":"HD 53705","GJ 367 b":"NSV 4609"}  # 6 Cet = HD 693 = HIP 910 (SIMBAD name; this star is NOT in VSX)
tp,ep='public/targets.json','public/ephemeris.json'
T=json.load(open(tp,encoding='utf8')); E=json.load(open(ep,encoding='utf8'))
for t in T:
    if t['name'] in VSX:
        new=f"{t['name']} ({VSX[t['name']]})"
        if t['name'] in E: E[new]=E.pop(t['name'])
        t['name']=new
json.dump(T,open(tp,'w',encoding='utf8'),ensure_ascii=False,indent=1)
json.dump(E,open(ep,'w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
print([t['name'] for t in T if '(' in t['name']])
