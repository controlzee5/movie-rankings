# Film -> rating, top-250 spot, and every list it appears in. Writes ../film-index.csv
import sys,csv,collections; sys.path.insert(0,'.')
from load import *
top={x['Letterboxd URI']:x['Position'] for x in csv.DictReader(open(D+'top-250.csv',encoding='utf-8-sig'))}
inl=collections.defaultdict(list); miss=[]
for f,(t,items) in load_lists().items():
    for it in items:
        k=key(it)
        if k: inl[k].append(f"{t.strip()} #{it['pos']}")
        else: miss.append((t.strip(),it['name'],it['year']))
with open(D+'film-index.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['Name','Year','Rating','Top 250','Lists'])
    for k in sorted(inl,key=lambda k:(-ratings[k]['r'],int(top.get(k,999)),ratings[k]['name'])):
        w.writerow([ratings[k]['name'],ratings[k]['year'],ratings[k]['r'],top.get(k,''),'; '.join(inl[k])])
print(len(inl),'films in lists;',sum(1 for k in inl if ratings[k]['r']>=4),'rated 4+; unmatched',len(miss),miss[:10])
