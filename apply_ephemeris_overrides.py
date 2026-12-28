# Applies hand-checked corrections to the NASA Exoplanet Archive ephemerides.
# Input:  ephemeris_archive.json  (written by build_ephemeris.py, archive values unchanged)
# Output: public/ephemeris.json          (what the page uses)
#         public/ephemeris_changes.json  (what the page's "Ephemeris corrections" pop-up lists)
# Run after build_ephemeris.py. Every value below was copied from the archive's Planetary Systems
# table (ps), one row = one paper, captured 2026-12-26/27; "was" sources are the archive's
# pscomppars pl_orbper_reflink / pl_tranmid_reflink for the same planet.
import json

ADS = {
 'Maciejewski et al. 2014': 'https://ui.adsabs.harvard.edu/abs/2014AcA....64..323M/abstract',
 'Kokori et al. 2023': 'https://ui.adsabs.harvard.edu/abs/2023ApJS..265....4K/abstract',
 'An et al. 2025': 'https://ui.adsabs.harvard.edu/abs/2025AJ....169...22A/abstract',
 'Bourrier et al. 2023': 'https://ui.adsabs.harvard.edu/abs/2023A&A...669A..63B/abstract',
 'Stassun et al. 2017': 'https://ui.adsabs.harvard.edu/abs/2017AJ....153..136S/abstract',
 'Wang et al. 2026': 'https://ui.adsabs.harvard.edu/abs/2026NatAs..10..818W/abstract',
 'Hedges et al. 2021': 'https://ui.adsabs.harvard.edu/abs/2021AJ....162...54H/abstract',
 'Barber et al. 2025': 'https://ui.adsabs.harvard.edu/abs/2025AJ....170...32B/abstract',
 'Polanski et al. 2024': 'https://ui.adsabs.harvard.edu/abs/2024ApJS..272...32P/abstract',
 'Kaye et al. 2022': 'https://ui.adsabs.harvard.edu/abs/2022MNRAS.510.5464K/abstract',
 'Murgas et al. 2021': 'https://ui.adsabs.harvard.edu/abs/2021A&A...653A..60M/abstract',
 'Tran et al. 2022': 'https://ui.adsabs.harvard.edu/abs/2022AJ....163..225T/abstract',
 'Lubin et al. 2023': 'https://ui.adsabs.harvard.edu/abs/2023ApJ...959L...5L/abstract',
 'Dawson et al. 2021': 'https://ui.adsabs.harvard.edu/abs/2021AJ....161..161D/abstract',
 'Kipping et al. 2019': 'https://ui.adsabs.harvard.edu/abs/2019MNRAS.486.4980K/abstract',
 'Kostov et al. 2020': 'https://ui.adsabs.harvard.edu/abs/2020AJ....159..253K/abstract',
 'Standing et al. 2023': 'https://ui.adsabs.harvard.edu/abs/2023NatAs...7..702S/abstract',
}
def ref(name): return {'name': name, 'url': ADS[name]}

# pl: planet name as in ephemeris.json. was: archive sources of the period and T0. now: replacement (one paper).
REPLACE = [
 dict(pl='GJ 436 b', wasPer='Maciejewski et al. 2014', wasT0='Maciejewski et al. 2014',
      now='Kokori et al. 2023', t0=2455290.751684, t0Err=0.000052, per=2.643897621, perErr=0.000000096,
      why="The archive row takes T0 from the paper's linear fit (its Table 2) but the period from its two-planet dynamical model (its Table 3, 2.64388312 d, an osculating period for JD 2455959). The same paper's linear period is 2.64389754 d. Mixing them puts 2026 transits about 55 minutes early. Turner et al. 2016, Lanotte et al. 2014, Maxted et al. 2022 and Mukherjee et al. 2025 agree with the replacement within 2 minutes. Reported by a user."),
 dict(pl='HAT-P-11 b', wasPer='An et al. 2025', wasT0='Bourrier et al. 2023',
      now='Kokori et al. 2023', t0=2455798.515261, t0Err=0.000023, per=4.88780201, perErr=0.00000017,
      why="The archive takes the period from An et al. 2025, where it is given only as 4.888 d, and the T0 from Bourrier et al. 2023, whose own period is 4.887802443 d. Propagated to 2026 the mix is about 6 hours late. The 16 other published ephemerides in the archive agree with the replacement within 4 minutes (one 2010 paper: 28 minutes)."),
 dict(pl='HAT-P-26 b', wasPer='Stassun et al. 2017', wasT0='Kokori et al. 2023',
      now='Kokori et al. 2023', t0=2456901.059458, t0Err=0.000094, per=4.2345002, perErr=0.00000064,
      why="The archive takes the period from Stassun et al. 2017 (4.23452 d, 5 decimals) and the T0 from Kokori et al. 2023. The replacement uses Kokori et al. 2023 for both. Stevenson et al. 2016, Mancini et al. 2022, Ivshina & Winn 2022 and A-thano et al. 2023 agree with it within 5 minutes."),
 dict(pl='TOI-2076 b', wasPer='Wang et al. 2026', wasT0='Kokori et al. 2023',
      now='Polanski et al. 2024', t0=2458743.744, t0Err=0.001, per=10.355096, perErr=0.000018, spreadMin=295,
      why="The archive takes the period from Wang et al. 2026 and the T0 from Kokori et al. 2023, which has its own, different period. The replacement uses one paper for both. Published ephemerides for this planet do not agree: for late 2026 they span about 5 hours (Osborn et al. 2022 and Frazier et al. 2023 are within 20 minutes of the replacement; Kokori et al. 2023 and ExoFOP are 2 to 5 hours later). Allow a wide window."),
 dict(pl='TOI-2076 c', wasPer='Wang et al. 2026', wasT0='Hedges et al. 2021',
      now='Polanski et al. 2024', t0=2458748.68944, t0Err=0.00063, per=21.015327, perErr=0.000023,
      why="The archive takes the period from Wang et al. 2026 and the T0 from Hedges et al. 2021. Propagated to 2026 the mix is off by almost 2 days. The replacement uses one paper for both; ExoFOP agrees within 2 minutes and Osborn et al. 2022 within 24 minutes."),
 dict(pl='TOI-2076 d', wasPer='Wang et al. 2026', wasT0='Hedges et al. 2021',
      now='Polanski et al. 2024', t0=2458938.2931, t0Err=0.0014, per=35.125686, perErr=0.000086,
      why="The archive takes the period from Wang et al. 2026 and the T0 from Hedges et al. 2021. Propagated to 2026 the mix is off by about 5 days. The replacement uses one paper for both; ExoFOP agrees within 4 minutes and Osborn et al. 2022 within 35 minutes."),
 dict(pl='TOI-2076 e', wasPer='Wang et al. 2026', wasT0='Barber et al. 2025',
      now='Barber et al. 2025', t0=2458740.21306, t0Err=0.00081, per=3.0223445, perErr=0.0000033,
      why="The archive takes the period from Wang et al. 2026 and the T0 from Barber et al. 2025. The replacement uses Barber et al. 2025 for both (the only other published ephemeris in the archive). The two differ by about 40 minutes in late 2026."),
 dict(pl='TOI-270 b', wasPer='Kaye et al. 2022', wasT0='Kaye et al. 2022',
      now='Kokori et al. 2023', t0=2458891.1154, t0Err=0.0013, per=3.360156, perErr=0.000012,
      why="The archive's Kaye et al. 2022 period (3.35992 d) puts 2026 transits about 5 hours early compared with Van Eylen et al. 2021, Kokori et al. 2023 and ExoFOP, which agree with each other within 10 minutes."),
 dict(pl='TOI-270 d', wasPer='Kaye et al. 2022', wasT0='Kaye et al. 2022',
      now='Kokori et al. 2023', t0=2458776.58464, t0Err=0.00037, per=11.379568, perErr=0.000012,
      why="The archive's Kaye et al. 2022 period (11.38194 d) puts 2026 transits about 15 hours late compared with Van Eylen et al. 2021 and Kokori et al. 2023, which agree with each other within 6 minutes (ExoFOP: 45 minutes)."),
 dict(pl='TOI-674 b', wasPer='Murgas et al. 2021', wasT0='Murgas et al. 2021',
      now='Kokori et al. 2023', t0=2458862.847755, t0Err=0.000088, per=1.9771642, perErr=0.00000051,
      why="The archive's Murgas et al. 2021 ephemeris is about 45 minutes early in late 2026 compared with Kokori et al. 2023 and ExoFOP, which agree with each other within 2 minutes."),
 dict(pl='TOI-1670 c', wasPer='Tran et al. 2022', wasT0='Tran et al. 2022',
      now='Lubin et al. 2023', t0=2459402.88333, t0Err=0.00024, per=40.750145, perErr=0.000025,
      why="The archive's Tran et al. 2022 ephemeris is about 34 minutes early in late 2026 compared with Lubin et al. 2023 and ExoFOP, which agree with each other within 2 minutes."),
]

# Targets whose planets get no transit predictions at all (a fixed period cannot predict them).
REMOVE = [
 dict(target='TOI-216 c', pls=['TOI-216.01', 'TOI-216.02'], refs=['Dawson et al. 2021', 'Kipping et al. 2019', 'Kokori et al. 2023'],
      why="TOI-216 b and c are in orbital resonance and their transit times vary strongly. The archive's default (Dawson et al. 2021) gives a period and T0 with no uncertainty, and the published fixed-period ephemerides (Kipping et al. 2019, Kokori et al. 2023, ExoFOP) predict late-2026 transits up to days apart. Use a transit-timing model from the literature instead."),
 dict(target='TOI-1338 A b', pls=['TOI-1338 b'], refs=['Kostov et al. 2020', 'Standing et al. 2023'],
      why="TOI-1338 b orbits a pair of stars (circumbinary), so its transit times shift by days from one transit to the next. A fixed period and T0 cannot predict them."),
]

eph = json.load(open('ephemeris_archive.json', encoding='utf8'))
changes = []
for o in REPLACE:
    hit = [e for v in eph.values() for e in v if e['pl'] == o['pl']]
    assert len(hit) == 1, f"{o['pl']}: expected 1 archive entry, found {len(hit)}"
    e = hit[0]
    was = dict(per=e['per'], perErr=e['perErr'], t0=e['t0'], t0Err=e['t0Err'], perRef=ref(o['wasPer']), t0Ref=ref(o['wasT0']))
    e.update(per=o['per'], perErr=o['perErr'], t0=o['t0'], t0Err=o['t0Err'], ref=o['now'], corrected=True)
    if 'spreadMin' in o: e['spreadMin'] = o['spreadMin']
    changes.append(dict(pl=o['pl'], action='replaced', was=was,
                        now=dict(per=o['per'], perErr=o['perErr'], t0=o['t0'], t0Err=o['t0Err'], ref=ref(o['now'])), why=o['why']))
for o in REMOVE:
    eph[o['target']] = []  # empty list = known transiting planet, but no predictions (page links to the reason)
    changes.append(dict(pl=' and '.join(o['pls']), target=o['target'], action='removed', refs=[ref(r) for r in o['refs']], why=o['why']))

json.dump(eph, open('public/ephemeris.json', 'w'), separators=(',', ':'))
json.dump(dict(changes=changes), open('public/ephemeris_changes.json', 'w', encoding='utf8'), indent=1, ensure_ascii=False)
print(f"{len(REPLACE)} replaced, {len(REMOVE)} removed")
