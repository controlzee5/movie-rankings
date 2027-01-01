# Work out what needs Chris now and write data/pending.json for the answer page.
# Also auto-removes films that fell below 4★. Run from data/scripts.
import json, os, csv, itertools, collections, sys, datetime
sys.path.insert(0, '.')
from load import D, ratings, byname, excl, load_lists, key
import placelib

SNAPF = D + 'list-snapshot.json'   # per film, per list: the films above it, saved while its rating was settled

def sides(k, L=None):
    out = {}
    for f, (t, it) in (L or load_lists()).items():
        s = [key(i) for i in sorted(it, key=lambda i: i['pos'])]
        if k in s: p = s.index(k); out[t.strip()] = [[o for o in s[:p] if o], [o for o in s[p + 1:] if o]]
    return out

def stale_lists(k):
    """Lists where a re-rated film still sits in its old spot (you haven't moved it there yet), judged list by list:
    a list counts as updated if a film that was above it is now below it, or the other way round."""
    snap = json.load(open(SNAPF)) if os.path.exists(SNAPF) else {}
    old = snap.get(k, {}); r = ratings[k]['r']; stale = set()
    for t, (up, down) in sides(k).items():
        if t in old:
            oup, odown = set(old[t][0]), set(old[t][1])
            if not (oup & set(down) or odown & set(up)): stale.add(t)
        elif any(o in ratings and ratings[o]['r'] < r for o in up) or any(o in ratings and ratings[o]['r'] > r for o in down):
            stale.add(t)   # no snapshot (film newly added to this list): stale only if its spot doesn't fit the new stars
    return stale

def save_snapshot(skip):
    L = load_lists(); snap = json.load(open(SNAPF)) if os.path.exists(SNAPF) else {}
    for r in placelib.read_top():
        k = r['LetterboxdURI']
        if k in skip or k not in ratings or float(r['Rating']) != ratings[k]['r']: continue   # keep the pre-re-rate snapshot
        snap[k] = sides(k, L)
    json.dump(snap, open(SNAPF, 'w'))

def build():
    notes = []
    rows = placelib.read_top()
    keep = [r for r in rows if ratings.get(r['LetterboxdURI'], {}).get('r', 5) >= 4]
    for r in rows:
        if r not in keep: notes.append(f"{r['Name']} ({r['Year']}) dropped below 4★ and was taken out of the ranking (was #{r['Position']}).")
    if len(keep) != len(rows): placelib.write_top(keep); rows = keep
    rank = {r['LetterboxdURI']: i for i, r in enumerate(rows)}
    lbl = lambda x: dict(name=ratings[x]['name'], year=ratings[x]['year'], uri=x, rating=ratings[x]['r'], pos=rank.get(x, -1) + 1)
    tasks = []
    # 1. a list now disagrees with the ranking: ask which film(s) moved
    QF = D + 'queue.json'; queue = json.load(open(QF)) if os.path.exists(QF) else []
    queued = {q['uri'] for q in queue}
    bad = collections.defaultdict(list)
    for f, (t, it) in sorted(load_lists().items()):
        s = [key(i) for i in sorted(it, key=lambda i: i['pos']) if key(i)]
        for a, b in itertools.combinations(s, 2):
            if a in rank and b in rank and ratings[a]['r'] == ratings[b]['r'] and rank[a] > rank[b]:
                bad[(t.strip(), b)].append(a)
    # films whose lists you still have to edit (after a re-rate): don't ask about them until the lists catch up
    AF = D + 'awaiting.json'; awaiting = set(json.load(open(AF))) if os.path.exists(AF) else set()
    flagged = {b for (t, b) in bad} | {a for aa in bad.values() for a in aa}
    awaiting &= flagged; json.dump(sorted(awaiting), open(AF, 'w'))
    # a re-rated film waiting to be re-placed isn't a "which film moved" question
    rerated = {r['LetterboxdURI'] for r in rows if r['LetterboxdURI'] in ratings and float(r['Rating']) != ratings[r['LetterboxdURI']]['r']}
    awaiting |= rerated
    bad = {(t, b): [a for a in aa if a not in awaiting] for (t, b), aa in bad.items() if b not in awaiting}
    bad = {k: v for k, v in bad.items() if v}
    if True:
        bylist = collections.defaultdict(list)
        for (t, b), aa in bad.items():
            for a in aa:
                if a not in queued and b not in queued: bylist[t].append((a, b))   # a mover you named is placed first
        for t, pairs in bylist.items():
            ups = [a for a, b in pairs]; downs = [b for a, b in pairs]
            films = []
            for x in dict.fromkeys(ups + downs):
                d = 'up' if x in ups and x not in downs else 'down' if x in downs and x not in ups else 'moved'
                films.append(lbl(x) | {'dir': d})
            hub = [x for x in dict.fromkeys(ups + downs) if all(x in p for p in pairs)]
            tasks.append(dict(id=f'which:{t}:' + ','.join(sorted(f"{a}>{b}" for a, b in pairs)), type='which', list=t,
                              pairs=[[ratings[a]['name'], ratings[b]['name']] for a, b in pairs], hub=hub[0] if hub else None, films=films))
    # 2. films to place: movers you named, new 4★+ films, and re-rates
    todo = [(q['uri'], False, 'moved on ' + q.get('list', 'a list')) for q in queue]
    for k, v in ratings.items():
        if v['r'] >= 4 and (v['name'], v['year']) not in excl and k not in rank and k not in queued:
            todo.append((k, False, 'new'))
    for r in rows:
        k = r['LetterboxdURI']
        if k in ratings and float(r['Rating']) != ratings[k]['r'] and k not in queued:
            todo.append((k, stale_lists(k), f"re-rated {float(r['Rating']):g} → {ratings[k]['r']:g}★"))
    for k, rerate, why in todo:
        sl = rerate if isinstance(rerate, set) else None
        w = placelib.window(k, ratings[k]['r'], bool(rerate), ignore=awaiting - {k}, stale_lists=sl)
        if sl: why += ' (still in its old spot on ' + ', '.join(sorted(sl)) + '; you\'ll get the exact edit after placing)'
        t = dict(id=f'place:{k}:{ratings[k]["r"]}', type='place', why=why, rerate=bool(sl), stale_lists=sorted(sl or []), film=lbl(k), **w)
        if w['conflict']: notes.append(f"{ratings[k]['name']}: your lists put it both above and below {', '.join(w['conflict'])}. A list needs fixing first.")
        elif not w['candidates']:
            placelib.place(k, ratings[k]['name'], ratings[k]['year'], ratings[k]['r'], w['after'] and w['after']['uri'])
            if k in queued: json.dump([q for q in queue if q['uri'] != k], open(QF, 'w'), indent=1)
            notes.append(f"{ratings[k]['name']} had only one possible spot and was placed there.")
            return build_again(notes)
        else: tasks.append(t)
    return tasks, notes

_depth = [0]
def build_again(notes):
    _depth[0] += 1
    if _depth[0] > 50: return [], notes + ['Something kept repeating while preparing questions; Claude should take a look.']
    t, n = build(); return t, notes + n

if __name__ == '__main__':
    tasks, notes = build()
    save_snapshot(set())
    old = json.load(open(D + 'pending.json')) if os.path.exists(D + 'pending.json') else {}
    msgs = old.get('messages', [])
    notes = list(dict.fromkeys(notes))
    msgs += [dict(at=datetime.datetime.now(datetime.UTC).replace(tzinfo=None).isoformat(timespec='seconds') + 'Z', text=n) for n in notes]
    sug = json.load(open(D + 'list-suggestions.json')) if os.path.exists(D + 'list-suggestions.json') else {}
    json.dump(dict(at=datetime.datetime.now(datetime.UTC).replace(tzinfo=None).isoformat(timespec='seconds') + 'Z', tasks=tasks, messages=msgs[-30:],
                   adds=[dict(id=k, **v) for k, v in sug.items()]),
              open(D + 'pending.json', 'w'), ensure_ascii=False, indent=1)
    print(f'{len(tasks)} question(s) waiting'); [print(n) for n in notes]
