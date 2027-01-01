# Shared logic: the window where a film can go in top-580.csv (same rules as place.py), plus writing top-580.
import csv, itertools, collections, sys
sys.path.insert(0, '.')
from load import D, ratings, byname, excl, load_lists, key

def read_top():
    return list(csv.DictReader(open(D+'top-580.csv', encoding='utf-8-sig')))

def write_top(rows):
    for k, r in enumerate(rows, 1): r['Position'] = k
    w = csv.DictWriter(open(D+'top-580.csv', 'w', newline='', encoding='utf-8'), fieldnames=['Position','Name','Year','Rating','LetterboxdURI'])
    w.writeheader(); w.writerows(rows)
    w = csv.writer(open(D+'top-250.csv', 'w', newline='', encoding='utf-8')); w.writerow(['Position','Name','Year','Rating','Letterboxd URI'])
    for r in rows[:250]: w.writerow([r['Position'], r['Name'], r['Year'], r['Rating'], r['LetterboxdURI']])
    w = csv.writer(open(D+'four-star-order.csv', 'w', newline='', encoding='utf-8')); w.writerow(['Overall','4★ rank','Name','Year','Letterboxd URI','Locked'])
    for k, r in enumerate([r for r in rows if float(r['Rating']) == 4.0], 1): w.writerow([r['Position'], k, r['Name'], r['Year'], r['LetterboxdURI'], 'yes'])

def window(k, r, rerate=False, ignore=(), stale_lists=None):
    """Films (in order) the film k (rated r) must be compared against, and the film just above that window."""
    ratings[k]['r'] = r
    top = [x['LetterboxdURI'] for x in read_top()]
    top = [x for x in top if x != k]
    G = collections.defaultdict(set)
    for f, (t, items) in load_lists().items():
        drop_k = rerate if stale_lists is None else t.strip() in stale_lists   # this list still has k's old spot
        s = [key(i) for i in sorted(items, key=lambda i: i['pos']) if key(i) and not (drop_k and key(i) == k) and (key(i) == k or key(i) not in ignore)]
        for a, b in itertools.combinations(s, 2):
            if a in ratings and b in ratings and ratings[a]['r'] == ratings[b]['r']: G[a].add(b)
    tier = [x for x in top if ratings.get(x, {}).get('r') == r]
    for a, b in zip(tier, tier[1:]): G[a].add(b)
    R = collections.defaultdict(set)
    for a, bs in list(G.items()):
        for b in bs: R[b].add(a)
    def reach(s, g):
        seen = set(); st = [s]
        while st:
            for y in g[st.pop()]:
                if y not in seen: seen.add(y); st.append(y)
        return seen
    below, above = reach(k, G), reach(k, R)
    idx = {x: i for i, x in enumerate(top)}
    rr = lambda x: ratings.get(x, {}).get('r', 0)
    hi = max([idx[x] for x in above if x in idx] + [i for i, x in enumerate(top) if rr(x) > r] + [-1])
    lo = min([idx[x] for x in below if x in idx] + [i for i, x in enumerate(top) if rr(x) < r] + [len(top)])
    lbl = lambda x: dict(name=ratings[x]['name'], year=ratings[x]['year'], uri=x, rating=ratings[x]['r'])
    return dict(conflict=sorted(f"{ratings[x]['name']} ({ratings[x]['year']})" for x in below & above)[:10],
                after=lbl(top[hi]) if hi >= 0 else None, hi=hi + 1,
                candidates=[lbl(x) | {'pos': i + 1} for i, x in enumerate(top) if hi < i < lo])

def place(uri, name, year, rating, after_uri):
    """Insert/move the film right after after_uri (None = very top)."""
    rows = [r for r in read_top() if r['LetterboxdURI'] != uri]
    i = next(j for j, r in enumerate(rows) if r['LetterboxdURI'] == after_uri) + 1 if after_uri else 0
    rows.insert(i, dict(Name=name, Year=year, Rating=f'{float(rating):g}' if float(rating) % 1 else f'{float(rating):.1f}', LetterboxdURI=uri))
    write_top(rows)
    return i + 1
