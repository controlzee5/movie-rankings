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
    # Removes bottom-up, then adds/moves from the bottom of the new list up, each put right above the
    # film that follows it in the new list. Numbers are worked out on the list as it is at that step.
    cur = list(old); out = []
    for x in sorted([x for x in old if x not in new], key=cur.index, reverse=True):
        out.append(f'REMOVE {lab(x)} (#{cur.index(x) + 1})'); cur.remove(x)
    for n in range(len(new) - 1, -1, -1):
        x = new[n]
        if x in keep: continue
        was = cur.index(x) + 1 if x in cur else None
        if x in cur: cur.remove(x)
        i = cur.index(new[n + 1]) if n + 1 < len(new) else len(cur)
        cur.insert(i, x)
        out.append(f'MOVE {lab(x)} #{was} -> #{i + 1}' if was else f'ADD {lab(x)} at #{i + 1}')
    assert cur == new
    return out

def check(old, new, steps):
    """Follow the numbered steps on old and confirm the result is new."""
    import re
    cur = list(old); by = {lab(x): x for x in old + new}
    for s in steps:
        m = re.match(r'(REMOVE|MOVE|ADD) (.+?) (?:\(#(\d+)\)|#(\d+) -> #(\d+)|at #(\d+))$', s)
        verb, f = m.group(1), by[m.group(2)]
        if verb == 'REMOVE': assert cur[int(m.group(3)) - 1] == f; cur.remove(f)
        elif verb == 'MOVE': assert cur[int(m.group(4)) - 1] == f; cur.remove(f); cur.insert(int(m.group(5)) - 1, f)
        else: cur.insert(int(m.group(6)) - 1, f)
    return cur == new
