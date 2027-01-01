# After a re-rate is placed in top-580.csv: say where the film must now sit in every ranked list it's on.
# Usage: python3 relist.py "Name" Year [path/to/top-580.csv]
# Rules: higher ★ above lower ★; among 4★+ films, top-580 order decides. Below-4★ same-tier neighbours
# have no fixed order, so the answer can be a range.
import sys,csv; sys.path.insert(0,'.')
from load import *
name,year=sys.argv[1],sys.argv[2]; T=sys.argv[3] if len(sys.argv)>3 else D+'top-580.csv'
k=byname.get((name,year)) or sys.exit('not in ratings.csv')
rank={x['LetterboxdURI']:i for i,x in enumerate(csv.DictReader(open(T,encoding='utf-8-sig')))}
r=ratings[k]['r']
def above(o):  # must o be above k?
    ro=ratings[o]['r']
    if ro!=r: return ro>r
    if o in rank and k in rank: return rank[o]<rank[k]
    return None
CAPPED={'Best of the 2000s':4.5,'Best of the 2010s':4.5,'Best of the 90s':4.5,'Best of the 80s':4.5,'Best of the 70s':4.5,'Best Pre 1970':4.5,
        'Top 10 of the 2020s':5,'Top 10 Superhero Movies':4.5,'Top 10 Thrillers':4.5,'25 for ‘25':4.5}
out=[]
for f,(t,items) in sorted(load_lists().items()):
    s=[(i['pos'],key(i),i['name']) for i in sorted(items,key=lambda i:i['pos'])]
    if k not in [x[1] for x in s]: continue
    t=t.strip(); cur=[p for p,x,_ in s if x==k][0]
    rest=[(p,x,n) for p,x,n in s if x!=k]
    if t in CAPPED and r<CAPPED[t]:
        out.append(f"{t}: #{cur} → probably REMOVE (every film on it is {CAPPED[t]:g}★+, this is now {r:g}★)"); continue
    lo=max([i+1 for i,(p,x,n) in enumerate(rest) if x and above(x) is True]+[0])      # earliest new index
    hi=min([i for i,(p,x,n) in enumerate(rest) if x and above(x) is False]+[len(rest)]) # latest new index
    if lo>hi: out.append(f"{t}: #{cur} → no clean spot yet (this list's order disagrees with your ranking elsewhere; settle the open question for this list first)"); continue
    if lo<=cur-1<=hi: continue   # current spot still fine
    after=rest[lo-1][2] if lo>0 else None; before=rest[hi][2] if hi<len(rest) else None
    spot=f"#{lo+1}" if lo==hi else f"#{lo+1}–{hi+1}"
    out.append(f"{t}: #{cur} → {spot}"+" ("+", ".join(([f"below {after}"] if after else [])+([f"above {before}"] if before else []))+")")
print('\n'.join(out) or 'all lists still consistent')
