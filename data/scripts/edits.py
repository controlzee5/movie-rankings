# Edits to turn one ranked list (old) into another (new), as steps Chris can follow top to bottom.
# Each ADD/MOVE says "right below <film>", so the steps stay right while position numbers shift.
import bisect

def lab(x): return f'{x[0]} ({x[1]})'

def ordered_edits(old, new):
    out = [f'REMOVE {lab(x)}' for x in old if x not in new]
    common_old = [x for x in old if x in new]; common_new = [x for x in new if x in old]
    pos = {x: i for i, x in enumerate(common_old)}
    seq = [pos[x] for x in common_new]
    tails, prev = [], [-1] * len(seq)
    for i, v in enumerate(seq):   # longest run already in the right order stays put
        j = bisect.bisect_left([seq[t] for t in tails], v)
        if j > 0: prev[i] = tails[j - 1]
        if j == len(tails): tails.append(i)
        else: tails[j] = i
    keep = set(); i = tails[-1] if tails else -1
    while i >= 0: keep.add(common_new[i]); i = prev[i]
    for n, x in enumerate(new):
        if x in keep: continue
        verb = 'ADD' if x not in old else 'MOVE'
        out.append(f'{verb} {lab(x)} ' + (f'right below {lab(new[n-1])}' if n else 'to the very top'))
    return out

def check(old, new, steps):
    """Follow the steps on old and confirm the result is new."""
    cur = list(old); by = {lab(x): x for x in old + new}
    for s in steps:
        verb, rest = s.split(' ', 1)
        if verb == 'REMOVE': cur.remove(by[rest]); continue
        film, _, ref = rest.partition(' right below ')
        x = by[film.replace(' to the very top', '')]
        if x in cur: cur.remove(x)
        cur.insert(cur.index(by[ref]) + 1 if ref else 0, x)
    return cur == new
