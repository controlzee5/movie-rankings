# Flag same-star pairs where a ranked list now disagrees with top-580.csv (Chris reordered a list).
# Usage: python3 order_check.py   -> prints each film a list moved, or "top-580 matches all lists"
import sys,csv,itertools,collections; sys.path.insert(0,'.')
from load import *
rank={x['LetterboxdURI']:i for i,x in enumerate(csv.DictReader(open(D+'top-580.csv',encoding='utf-8-sig')))}
bad=collections.defaultdict(list)
for f,(t,it) in load_lists().items():
    s=[key(i) for i in sorted(it,key=lambda i:i['pos']) if key(i)]
    for a,b in itertools.combinations(s,2):
        if ratings[a]['r']==ratings[b]['r'] and a in rank and b in rank and rank[a]>rank[b]:
            bad[(t.strip(),b)].append(a)
lbl=lambda x:f"{ratings[x]['name']} ({ratings[x]['year']}) #{rank[x]+1}"
for (t,b),aa in sorted(bad.items()): print(f"ORDER: {t} has {', '.join(lbl(a) for a in aa)} above {lbl(b)}, but top-580 has it below")
if not bad: print('top-580 matches all lists')
