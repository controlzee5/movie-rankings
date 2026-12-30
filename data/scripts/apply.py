# Apply answers saved by the page (data/answers/*.json), then refresh data/pending.json.
# Writes report.md (for a GitHub issue) when you have list edits to make. Run from data/scripts.
import json, os, glob, sys, subprocess, datetime, csv
sys.path.insert(0, '.')
from load import D, ratings
import placelib, pending

def top250():
    return [(r['Name'], r['Year']) for r in csv.DictReader(open(D + 'top-250.csv', encoding='utf-8-sig'))]

def edits(old, new):
    # fewest edits: removes, adds, and moves for films outside the longest run kept in order
    lab = lambda x: f'{x[0]} ({x[1]})'
    out = [f'REMOVE {lab(x)}' for x in old if x not in new]
    common_old = [x for x in old if x in new]; common_new = [x for x in new if x in old]
    pos = {x: i for i, x in enumerate(common_old)}
    seq = [pos[x] for x in common_new]
    import bisect
    tails, idx, prev = [], [], [-1] * len(seq)
    for i, v in enumerate(seq):
        j = bisect.bisect_left([seq[t] for t in tails], v)
        if j > 0: prev[i] = tails[j - 1]
        if j == len(tails): tails.append(i)
        else: tails[j] = i
    keep = set(); i = tails[-1] if tails else -1
    while i >= 0: keep.add(common_new[i]); i = prev[i]
    for n, x in enumerate(new, 1):
        if x not in old: out.append(f'ADD {lab(x)} at #{n}')
        elif x not in keep: out.append(f'MOVE {lab(x)} to #{n}')
    return out

before = top250()
P = json.load(open(D + 'pending.json')) if os.path.exists(D + 'pending.json') else {'tasks': []}
tasks = {t['id']: t for t in P['tasks']}
QF = D + 'queue.json'; queue = json.load(open(QF)) if os.path.exists(QF) else []
msgs, report = [], []
for f in sorted(glob.glob(D + 'answers/*.json')):
    a = json.load(open(f)); os.remove(f)
    if a.get('type') == 'skip-add':
        IG = D + 'list-ignore.json'; ig = set(json.load(open(IG))) if os.path.exists(IG) else set()
        ig.add(a['id']); json.dump(sorted(ig), open(IG, 'w'), indent=1)
        SG = D + 'list-suggestions.json'; sg = json.load(open(SG)) if os.path.exists(SG) else {}
        x = sg.pop(a['id'], None); json.dump(sg, open(SG, 'w'), indent=1, ensure_ascii=False)
        if x: msgs.append(f"OK, {x['name']} won't be suggested for {x['list']}.")
        continue
    t = tasks.get(a.get('task_id'))
    if not t: msgs.append('An old answer was skipped because the question had already changed.'); continue
    if a['type'] == 'which':
        movers = [m for m in a.get('movers', []) if m in ratings]
        queue += [dict(uri=m, list=t['list']) for m in movers if m not in {q['uri'] for q in queue}]
        msgs.append(f"{t['list']}: noted that " + ', '.join(ratings[m]['name'] for m in movers) + ' moved.')
    elif a['type'] == 'place':
        k = t['film']['uri']; v = ratings[k]
        i = int(a['index'])   # how many window films beat it
        prev = t['candidates'][i - 1] if i > 0 else t['after']
        pos = placelib.place(k, v['name'], v['year'], v['r'], prev and prev['uri'])
        queue = [q for q in queue if q['uri'] != k]
        above = prev and prev['name']
        msgs.append(f"{v['name']} ({v['year']}) placed at #{pos}" + (f', below {above}.' if above else '.'))
        if t.get('rerate'):
            out = subprocess.run([sys.executable, 'relist.py', v['name'], v['year']], capture_output=True, text=True).stdout.strip()
            if out != 'all lists still consistent':
                AF = D + 'awaiting.json'; aw = set(json.load(open(AF))) if os.path.exists(AF) else set()
                aw.add(k); json.dump(sorted(aw), open(AF, 'w'))
                msgs.append(f"List edits for {v['name']}: " + out.replace('\n', '; ')); report.append(f"### {v['name']}: list edits\n```\n{out}\n```")
json.dump(queue, open(QF, 'w'), indent=1)

after = top250()
if after != before:
    ed = edits(before, after)
    msgs.append("Edit your Letterboxd list 'Chris's Top 250': " + '; '.join(ed))
    report.append("### Edits for your Letterboxd list 'Chris's Top 250'\n```\n" + '\n'.join(ed) + "\n```")

tasks, notes = pending.build()
notes = list(dict.fromkeys(notes))
now = datetime.datetime.now(datetime.UTC).isoformat(timespec='seconds').replace('+00:00', 'Z')
old = P.get('messages', [])
old += [dict(at=now, text=m) for m in msgs + notes]
sug = json.load(open(D + 'list-suggestions.json')) if os.path.exists(D + 'list-suggestions.json') else {}
json.dump(dict(at=now, tasks=tasks, messages=old[-30:], adds=[dict(id=k, **v) for k, v in sug.items()]), open(D + 'pending.json', 'w'), ensure_ascii=False, indent=1)
open('report.md', 'w').write(('# Changes to make\n\n' + '\n\n'.join(report) + '\n') if report else '')
print('\n'.join(msgs + notes) or 'nothing to apply'); print(f'{len(tasks)} question(s) waiting')
