# Compare a fresh Letterboxd ratings.csv export against ours: python3 reratings.py NEWFILE
# Prints every change touching 4★+ (in, out, or tier move), then replaces data/ratings.csv.
import sys,csv,shutil; sys.path.insert(0,'.')
from load import D
rd=lambda p:{(r['Name'],r['Year']):float(r['Rating']) for r in csv.DictReader(open(p,encoding='utf-8-sig'))}
old,new=rd(D+'ratings.csv'),rd(sys.argv[1])
for k in sorted(set(old)|set(new)):
    a,b=old.get(k),new.get(k)
    if a!=b and max(a or 0,b or 0)>=4: print(f'{k[0]} ({k[1]}): {a or "unrated"} -> {b or "removed"}')
shutil.copy(D+'ratings.csv',D+'ratings-prev.csv'); shutil.copy(sys.argv[1],D+'ratings.csv')
