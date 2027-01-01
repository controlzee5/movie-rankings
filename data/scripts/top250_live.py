# Compare Chris's public Letterboxd list "Chris's Top 250" (chriss-top-250) with data/top-250.csv.
# Usage: python3 top250_live.py   -> "LIVE TOP 250 MATCHES" or the edits to make, in order, top to bottom.
import sys,csv,re; sys.path.insert(0,'.')
from load import D
from edits import ordered_edits

norm=lambda x:(re.sub(r'\W','',x[0].lower()),x[1])
def want(): return [(r['Name'],r['Year']) for r in csv.DictReader(open(D+'top-250.csv',encoding='utf-8-sig'))]

def live_list():
    """The live list as (name, year) with names matched to ours, or None if it could not load."""
    src=open('lists_live.py').read(); src=src[:src.index('only=[a for a')]
    ns={}; exec(src,ns)
    live,partial=ns['fetch']('chriss-top-250')
    if live is None or partial: return None
    names={norm(x):x for x in want()}
    return [names.get(norm((a,b)),(a,b)) for a,b,_ in live]

if __name__=='__main__':
    lv=live_list()
    if lv is None: print('COULD NOT LOAD the full live list (blocked or partial); try again later'); sys.exit(2)
    w=want()
    if lv==w: print(f'LIVE TOP 250 MATCHES ({len(lv)} films)'); sys.exit(0)
    print(f'LIVE DIFFERS: do these on your Letterboxd list, in this order (numbers are right at each step):')
    for e in ordered_edits(lv,w): print('  '+e)
