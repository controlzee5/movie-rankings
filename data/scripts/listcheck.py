# Which of Chris's lists should a newly logged (or re-rated) film join, and at what spot?
#  - year lists ("2025 Ranked"): every film of that year (Oscar year may be the next list)
#  - decade Best-ofs: every 4.5★+ film of that era
#  - director / franchise / studio lists: learned from the films already on each list (Letterboxd facts)
# Keeps open suggestions in data/list-suggestions.json until the film shows up on the list or is skipped.
import sys, os, re, json, csv, collections
sys.path.insert(0, '.')
from load import D, ratings, excl, load_lists, key
import meta as M

DECADES = {'Best of the 2000s': (2000, 2009), 'Best of the 2010s': (2010, 2019), 'Best of the 90s': (1990, 1999),
           'Best of the 80s': (1980, 1989), 'Best of the 70s': (1970, 1979), 'Best Pre 1970': (0, 1969)}
SKIP = re.compile(r"^(Top 10|My Top 25|25 for|Best Picture)")
L = {t.strip(): items for f, (t, items) in load_lists().items()}
rank = {r['LetterboxdURI']: i for i, r in enumerate(csv.DictReader(open(D + 'top-580.csv', encoding='utf-8-sig')))}
members = {t: {key(i) for i in it if key(i)} for t, it in L.items()}

ALL = collections.Counter()   # how many known films carry each fact, to tell specific facts (Pixar) from generic ones (Columbia)
for f in M.meta.values():
    for k in 'dcs':
        for x in f[k]: ALL[(k, x)] += 1

def signature(t):
    sl = [M.slug_of(i['url']) for i in L[t]]
    fs = [M.meta[s] for s in sl if s in M.meta]
    if len(fs) < 3: return None
    n = len(fs); cnt = lambda k: collections.Counter(x for f in fs for x in f[k])
    cc = cnt('c')
    if cc and cc.most_common(1)[0][1] / n >= 0.6:          # one franchise collection covers most of it
        return ('mix', {('c', x) for x, c in cc.items() if c >= 2 and c / ALL[('c', x)] >= 0.6})
    d = {x for x, c in cnt('d').items() if c / n >= 0.5}
    if d: return ('d', d)
    sig = {('c', x) for x, c in cc.items() if c >= 2 and c / ALL[('c', x)] >= 0.6}
    sig |= {('s', x) for x, c in cnt('s').items() if c / n >= 0.3 and c / ALL[('s', x)] >= 0.6}
    return ('mix', sig) if sig else None

def matches(sig, f):
    if sig[0] == 'd': return bool(set(f['d']) & sig[1])
    return any(x in f[k] for k, x in sig[1])

def spot(t, k):
    """Where k belongs in list t: '#n (below A, above B)' or a range when star ties have no fixed order."""
    s = [(key(i), i['name']) for i in sorted(L[t], key=lambda i: i['pos']) if key(i) != k]
    r = ratings[k]['r']
    def above(o):
        if o not in ratings: return None
        ro = ratings[o]['r']
        if ro != r: return ro > r
        if o in rank and k in rank: return rank[o] < rank[k]
        return None
    lo = max([n + 1 for n, (o, _) in enumerate(s) if above(o) is True] + [0])
    hi = min([n for n, (o, _) in enumerate(s) if above(o) is False] + [len(s)])
    if lo > hi: return 'spot unclear (list out of order)'
    a = s[lo - 1][1] if lo > 0 else None; b = s[hi][1] if hi < len(s) else None
    where = ', '.join(([f'below {a}'] if a else []) + ([f'above {b}'] if b else []))
    return (f'#{lo + 1}' if lo == hi else f'#{lo + 1}–{hi + 1}') + (f' ({where})' if where else '')

def wanted(k, sigs):
    v = ratings[k]; y = int(v['year'] or 0); out = []
    if (v['name'], v['year']) in excl: return out
    yl = f'{y} Ranked'
    if yl in L and k not in members[yl] and k not in members.get(f'{y + 1} Ranked', set()): out.append(yl)
    for t, (a, b) in DECADES.items():
        if t in L and a <= y <= b and v['r'] >= 4.5 and k not in members[t]: out.append(t)
    sl = M.slug_of(k); f = M.facts(sl) if sl else None
    if f:
        for t, sig in sigs.items():
            if sig and k not in members[t] and matches(sig, f): out.append(t)
    return out

if __name__ == '__main__':
    SNAP, SUG, IGN = D + 'list-check-ratings.json', D + 'list-suggestions.json', D + 'list-ignore.json'
    snap = json.load(open(SNAP)) if os.path.exists(SNAP) else None
    sug = json.load(open(SUG)) if os.path.exists(SUG) else {}
    ign = set(json.load(open(IGN))) if os.path.exists(IGN) else set()
    if snap is None:   # first run: only films logged since the GitHub check started count as new
        rows = list(csv.DictReader(open(D + 'ratings.csv', encoding='utf-8-sig')))
        snap = {r['Letterboxd URI']: float(r['Rating']) for r in rows if r['Date'] < '2026-12-17'}
    sigs = {t: signature(t) for t in L if t not in DECADES and not re.match(r'^\d{4} Ranked$', t) and not SKIP.match(t)}
    if '--sigs' in sys.argv:
        for t, s in sigs.items(): print(t, '->', s)
    cand = [k for k, v in ratings.items() if snap.get(k) != v['r']]
    for k in cand:
        for t in wanted(k, sigs):
            sid = f'{k}|{t}'
            if sid not in ign: sug[sid] = dict(uri=k, list=t, name=ratings[k]['name'], year=ratings[k]['year'])
        snap[k] = ratings[k]['r']
    for sid in list(sug):   # drop the ones you've done (film now on the list) or skipped; refresh spots
        s = sug[sid]
        if sid in ign or s['list'] not in L or s['uri'] in members[s['list']] or s['uri'] not in ratings: del sug[sid]; continue
        s['spot'] = spot(s['list'], s['uri'])
    json.dump(snap, open(SNAP, 'w')); json.dump(sug, open(SUG, 'w'), indent=1, ensure_ascii=False)
    M.save()
    for s in sug.values(): print(f"ADD {s['name']} ({s['year']}) to {s['list']}: {s['spot']}")
    if not sug: print('no lists to add films to')
