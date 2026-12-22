# Adds one Pandora schedule week (main-target visits only) to public/schedule.json.
# Input: the JSON written by read_schedule_chart.ps1 (schedule_labels/<chart>.json).
# A week with the same start/end dates (e.g. an older revision of the same chart) is replaced, and older visits that
# start inside this chart's span are dropped (newer chart wins). Add charts oldest first.
# Chart names are matched to page target names (case, spaces, '_' and '-' ignored; a trailing planet letter
# and a "(VSX name)" suffix are ignored). Unmatched main targets are reported and NOT added.
# Usage: python add_schedule_week.py schedule_labels/<chart>.json
import json, re, sys, os
from datetime import datetime, timezone

def key(s):
    s = re.sub(r'\(.*?\)', '', s).lower()
    s = re.sub(r'[^a-z0-9]', '', s)
    return re.sub(r'(?<=\d)[b-i]$', '', s)

src = json.load(open(sys.argv[1], encoding='utf-8-sig'))
targets = json.load(open('public/targets.json', encoding='utf-8'))
by_key = {}
for t in targets:
    by_key.setdefault(key(t['name']), []).append(t['name'])

path = 'public/schedule.json'
sched = json.load(open(path, encoding='utf-8')) if os.path.exists(path) else {'weeks': [], 'visits': []}
old = [w for w in sched['weeks'] if w['from'] == src['from'] and w['to'] == src['to']]
for w in old:
    print('replacing', w['chart'])
gone = {w['chart'] for w in old}
sched['weeks'] = [w for w in sched['weeks'] if w['chart'] not in gone]
sched['visits'] = [v for v in sched['visits'] if v['week'] not in gone]
# a newer chart wins where charts overlap: drop older visits that start inside this chart's span
over = [v for v in sched['visits'] if src['from'] <= v['start'] < src['to']]
for v in over:
    print('superseded by this chart:', v['target'], v['start'], '(from', v['week'] + ')')
sched['visits'] = [v for v in sched['visits'] if v not in over]

added, missing = 0, []
for r in src['rows']:
    if r['kind'] != 'main':
        continue
    if not r.get('start'):
        missing.append(r['chart'] + ' (no bar found)')
        continue
    m = by_key.get(key(r['chart']), [])
    if len(m) != 1:
        missing.append(r['chart'] + (' (ambiguous: %s)' % m if m else ' (not on the page)'))
        continue
    sched['visits'].append({'target': m[0], 'chart': r['chart'], 'visit': r['visit'], 'start': r['start'], 'end': r['end'],
                            'continues': bool(r.get('toChartEnd')), 'week': src['chart']})
    added += 1

sched['weeks'].append({'chart': src['chart'], 'revision': src['revision'], 'from': src['from'], 'to': src['to'],
                       'minutesPerPixel': src['minutesPerPixel']})
sched['weeks'].sort(key=lambda w: w['from'])
sched['visits'].sort(key=lambda v: v['start'])
sched['updated'] = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
json.dump(sched, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(f"{added} main visits added from {src['chart']}; {len(sched['visits'])} visits in {len(sched['weeks'])} week(s) total")
for x in missing:
    print('  NOT ADDED:', x)
