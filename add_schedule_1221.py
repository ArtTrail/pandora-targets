# Adds the MAIN targets of the 12/21-12/28 (R002) Pandora schedule chart and the 12/28-01/10 science calendar that were
# not yet on the page (Art, 2026-12-22: main targets only). Positions: TIC 8.2 (VizieR IV/39/tic82, RAJ2000/DEJ2000 at
# epoch 2000), because SIMBAD was down 2026-12-22. Identifications:
#   TOI hosts by TIC ID from the NASA Exoplanet Archive TOI table; TIC 30016911 by ID;
#   TYC 1766-1431-1 and HD 240629 (= TYC 110-1206-1, Tycho-2 HD index IV/25) by Tycho-2 position (match < 0.5");
#   GJ 380 = HD 88230 = HIP 49908 and GJ 338 B = HD 79211 (Gliese catalogue V/70A), TIC by Tycho-2 position;
#   BD-16 251: SBD (I/119) position, the only TIC star brighter than V 13.5 within 3' (4.6" away, V 11.3 vs SBD 10.0);
#   WD 0227+050 = Feige 22 (McCook-Sion III/235B); TIC has a duplicate HIP-based entry, the Gaia-based one is used.
# Idempotent. Run after add_schedule_1214.py, before apply_vsx_names.py / build_ephemeris.py.
import json
L=[
[
"TOI-1670 c",
259.0173378,
72.1611584,
"441739020",
"1651911084230149248",
"9.889"
],
[
"TOI-216 c",
73.9802301,
-63.2600875,
"55652896",
"4664811297844004352",
"12.324"
],
[
"TOI-1338 A b",
92.1331996,
-59.5411334,
"260128333",
"5494443978353833088",
"11.722"
],
[
"TIC 30016911",
43.1338674,
-12.7697141,
"30016911",
"5160075762132996992",
"6.050"
],
[
"TYC 1766-1431-1",
35.8610257,
22.7352116,
"246975019",
"101612981989146752",
"11.276"
],
[
"HD 240629",
76.4182279,
6.4651784,
"373420734",
"3240238398866400256",
"9.860"
],
[
"BD-16 251",
22.3797131,
-16.0126379,
"257422252",
"2451773941958712192",
"11.317"
],
[
"WD 0227+050",
37.569282,
5.2640829,
"422888592",
"2516322146457318144",
"12.889"
],
[
"GJ 380",
152.8422501,
49.4542359,
"371520835",
"823773494718931968",
"6.600"
],
[
"GJ 338 B",
138.6028457,
52.6863627,
"251078597",
"1022456104850892928",
"7.700"
]
]
T=json.load(open('public/targets.json',encoding='utf8')); have={t['name'] for t in T}; n0=len(T)
for n,ra,dec,tic,gaia,v in L:
    if n in have: continue
    T.append(dict(name=n,ra=ra,dec=dec,v=None,groups=['schedule']))
T.sort(key=lambda t:t['name'])
json.dump(T,open('public/targets.json','w',encoding='utf8'),ensure_ascii=False,indent=1); print(n0,'->',len(T))
