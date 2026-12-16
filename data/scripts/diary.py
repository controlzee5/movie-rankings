# Pull Chris's Letterboxd diary RSS and report entries not seen on an earlier run (first run = baseline):
#  - TOP 250: new or re-rated film at 4★+, or a re-rate that drops a film below 4★
#  - LIST ORDER: a re-rate that breaks star order (higher ★ above lower ★) in a ranked list it's on
# Updates ratings.csv with new films and re-rates.
import sys,os,csv,json,subprocess,xml.etree.ElementTree as E; sys.path.insert(0,'.')
from load import D,load_lists,key,ratings
ns={'l':'https://letterboxd.com'}
x=subprocess.run(['curl','-sSf','https://letterboxd.com/control_zee/rss/'],capture_output=True,check=True).stdout
rows=list(csv.DictReader(open(D+'ratings.csv',encoding='utf-8-sig')))
by={(r['Name'],r['Year']):r for r in rows}
SF=D+'diary-seen.json'; seen=set(json.load(open(SF))) if os.path.exists(SF) else None
L=load_lists(); out=[]; ids=[]
def order_breaks(k,rt):
    br=[]
    for f,(t,items) in L.items():
        s=[key(i) for i in sorted(items,key=lambda i:i['pos'])]
        if k not in s: continue
        p=s.index(k)
        hi=[ratings[o]['name'] for o in s[p+1:] if o and ratings[o]['r']>rt]
        lo=[ratings[o]['name'] for o in s[:p] if o and ratings[o]['r']<rt]
        if hi or lo: br.append(f"{t.strip()} #{p+1}"+(f" (now below higher-rated {', '.join(hi[:3])})" if hi else '')+(f" (now above lower-rated {', '.join(lo[:3])})" if lo else ''))
    return br
for i in reversed(list(E.fromstring(x).iter('item'))):
    g=lambda t:(i.find(t,ns).text if i.find(t,ns) is not None else '')
    n,y,rt,d=g('l:filmTitle'),g('l:filmYear'),g('l:memberRating'),g('l:watchedDate')
    gid=i.findtext('guid'); ids.append(gid)
    if seen is None or gid in seen or not n or not rt: continue
    rt=float(rt); old=by.get((n,y))
    if old and float(old['Rating'])==rt: continue
    was=float(old['Rating']) if old else None
    if old: old['Rating']=f'{rt:g}'
    else:
        r={'Date':d,'Name':n,'Year':y,'Letterboxd URI':i.findtext('link'),'Rating':f'{rt:g}'}; rows.append(r); by[(n,y)]=r
    tag=f"{n} ({y}) {'new' if was is None else f'{was:g} -> '}{rt:g}★, watched {d}"
    if rt>=4 or (was or 0)>=4: out.append(f"TOP 250: {tag}"+(' (drops out of 4★+)' if rt<4 else ''))
    k=old and old['Letterboxd URI']
    if k in ratings:
        for b in order_breaks(k,rt): out.append(f"LIST ORDER: {tag}: {b}")
        ratings[k]['r']=rt
with open(D+'ratings.csv','w',newline='',encoding='utf-8') as f:
    w=csv.DictWriter(f,fieldnames=['Date','Name','Year','Letterboxd URI','Rating']); w.writeheader(); w.writerows(rows)
json.dump(sorted((seen or set())|set(ids)),open(SF,'w'))
print('\n'.join(out) or 'nothing new')
