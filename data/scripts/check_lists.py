# Cross-list check over the 64 ranked lists: loops (A>B in one list, B>A through other lists, same star tier)
# and star-order breaks (lower ★ above higher ★ in a list). Prints nothing-found or each problem.
import sys,itertools,collections; sys.path.insert(0,'.')
from load import *
lbl=lambda k:f"{ratings[k]['name']} ({ratings[k]['year']})"
G=collections.defaultdict(set); src={}; stars=[]
for f,(t,it) in load_lists().items():
    s=[(i['pos'],key(i)) for i in sorted(it,key=lambda i:i['pos']) if key(i)]
    for (pa,a),(pb,b) in itertools.combinations(s,2):
        if a==b: continue
        ra,rb=ratings[a]['r'],ratings[b]['r']
        if ra==rb: G[a].add(b); src.setdefault((a,b),f"{t.strip()} #{pa}>#{pb}")
        elif ra<rb: stars.append(f"{t.strip()}: {lbl(a)} {ra:g}★ #{pa} above {lbl(b)} {rb:g}★ #{pb}")
def path(a,b):  # shortest a->...->b
    prev={a:None}; q=collections.deque([a])
    while q:
        x=q.popleft()
        for y in G[x]:
            if y not in prev:
                prev[y]=x; q.append(y)
                if y==b:
                    p=[b]
                    while prev[p[-1]] is not None: p.append(prev[p[-1]])
                    return p[::-1]
loops=set()
for (a,b) in list(src):
    p=path(b,a)
    if p:
        cyc=[a]+p; key_=frozenset(cyc)
        if key_ in loops: continue
        loops.add(key_)
        print('LOOP:',' > '.join(lbl(x) for x in cyc))
        for x,y in zip(cyc,cyc[1:]): print('    ',lbl(x),'>',lbl(y),'from',src[(x,y)])
for s in stars: print('STAR ORDER:',s)
if not loops and not stars: print('all lists consistent')
