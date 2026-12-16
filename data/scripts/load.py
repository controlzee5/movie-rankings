import csv,glob,os,io
import os as _os
D=_os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))),'')
ratings={}
byname={}
for x in csv.DictReader(open(D+'ratings.csv',encoding='utf-8-sig')):
    ratings[x['Letterboxd URI']]=dict(name=x['Name'],year=x['Year'],r=float(x['Rating']))
    byname[(x['Name'],x['Year'])]=x['Letterboxd URI']
excl=set((x['Name'],x['Year']) for x in csv.DictReader(open(D+'excluded.csv')))
def load_lists():
    L={}
    for f in sorted(glob.glob(D+'lists/*.csv')):
        txt=open(f,encoding='utf-8-sig').read()
        rows=list(csv.reader(io.StringIO(txt)))
        title=rows[2][1]
        i=[k for k,r in enumerate(rows) if r[:2]==['Position','Name']][0]
        items=[]
        for r in rows[i+1:]:
            if len(r)<4 or not r[0]: continue
            items.append(dict(pos=int(r[0]),name=r[1],year=r[2],url=r[3]))
        L[os.path.basename(f)]=(title,items)
    return L
def key(it):
    if it['url'] in ratings: return it['url']
    return byname.get((it['name'],it['year']))
