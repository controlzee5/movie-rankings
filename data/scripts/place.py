# Where must a film go in top-580.csv? Usage: python3 place.py "Name" Year [rating] [--rerate]
# --rerate: a rewatch re-rate, so the film's own (stale) list spots don't count
# Constraints: star tier is absolute; within a tier, list order (all pairs, transitive
# through any same-tier film) plus the current top-250 order.
import sys,csv,itertools,collections; sys.path.insert(0,'.')
from load import *
rerate='--rerate' in sys.argv; sys.argv=[a for a in sys.argv if a!='--rerate']
name,year=sys.argv[1],sys.argv[2]
k=byname.get((name,year)) or sys.exit(f'{name} ({year}) not in ratings.csv')
r=float(sys.argv[3]) if len(sys.argv)>3 else ratings[k]['r']
ratings[k]['r']=r
top=[x['LetterboxdURI'] for x in csv.DictReader(open(D+'top-580.csv',encoding='utf-8-sig'))]  # full ranked 4★+ order
top=[x for x in top if x!=k]
def lbl(x): return f"{ratings[x]['name']} ({ratings[x]['year']})"
G=collections.defaultdict(set); src=collections.defaultdict(list)
for f,(t,items) in load_lists().items():
    s=[key(i) for i in sorted(items,key=lambda i:i['pos']) if key(i) and not (rerate and key(i)==k)]
    for a,b in itertools.combinations(s,2):
        if ratings[a]['r']==ratings[b]['r']:
            G[a].add(b); src[(a,b)].append(t.strip())
tier=[x for x in top if ratings[x]['r']==r]
for a,b in zip(tier,tier[1:]): G[a].add(b)
def reach(start,g):
    seen=set(); st=[start]
    while st:
        for y in g[st.pop()]:
            if y not in seen: seen.add(y); st.append(y)
    return seen
R=collections.defaultdict(set)
for a,bs in list(G.items()):
    for b in bs: R[b].add(a)
below,above=reach(k,G),reach(k,R)
if below&above: print('CONFLICT: lists put it both above and below', sorted(lbl(x) for x in below&above)[:10])
idx={x:i for i,x in enumerate(top)}
hi=max([idx[x] for x in above if x in idx]+[i for i,x in enumerate(top) if ratings[x]['r']>r]+[-1])
lo=min([idx[x] for x in below if x in idx]+[i for i,x in enumerate(top) if ratings[x]['r']<r]+[len(top)])
print(f'{lbl(k)} {r}★: slot between #{hi+1} and #{lo+1} of the {len(top)} others')
print('direct list edges:',{lbl(b):src[(k,b)] for b in G[k] if (k,b) in src} ,'| above it:',{lbl(a):src[(a,k)] for a in R[k] if (a,k) in src})
for i in range(max(hi,0),min(lo+1,len(top))): print(f'  #{i+1} {lbl(top[i])} {ratings[top[i]]["r"]}')
