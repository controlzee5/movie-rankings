# Compare Chris's public Letterboxd list "Chris's Top 250" (chriss-top-250) with data/top-250.csv.
# Usage: python3 top250_live.py   -> "LIVE TOP 250 MATCHES" or the exact edits Chris needs to make.
import sys,csv,re; sys.path.insert(0,'.')
from load import D
import importlib.util
spec=importlib.util.spec_from_file_location('ll','lists_live.py')
src=open('lists_live.py').read(); src=src[:src.index('only=[a for a')]
ns={}; exec(src,ns); fetch=ns['fetch']
want=[(r['Name'],r['Year']) for r in csv.DictReader(open(D+'top-250.csv',encoding='utf-8-sig'))]
live,partial=fetch('chriss-top-250')
if live is None or partial: print('COULD NOT LOAD the full live list (blocked or partial); try again later'); sys.exit(2)
lv=[(a,b) for a,b,_ in live]
norm=lambda x:(re.sub(r'\W','',x[0].lower()),x[1])
W=[norm(x) for x in want]; L=[norm(x) for x in lv]
if W==L: print(f'LIVE TOP 250 MATCHES ({len(L)} films)'); sys.exit(0)
print(f'LIVE DIFFERS: live {len(L)} films vs top-250.csv {len(W)}')
for i,x in enumerate(want):
    if norm(x) not in L: print(f'  ADD {x[0]} ({x[1]}) at #{i+1}')
for i,x in enumerate(lv):
    if norm(x) not in W: print(f'  REMOVE {x[0]} ({x[1]}) (now #{i+1})')
for i,x in enumerate(want):
    if norm(x) in L and L.index(norm(x))!=i: print(f'  MOVE {x[0]} ({x[1]}): live #{L.index(norm(x))+1} -> #{i+1}')
