# Move/insert a film right after another in top-580.csv, then regenerate top-250.csv + four-star-order.csv.
# Usage: python3 insert_after.py "Name" Year Rating URI "AfterName"
import sys,csv
import os as _os
D=_os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))),'')
n,y,rt,uri,after=sys.argv[1:6]
rows=list(csv.DictReader(open(D+'top-580.csv',encoding='utf-8-sig')))
rows=[r for r in rows if not (r['Name']==n and r['Year']==y)]
i=[j for j,r in enumerate(rows) if r['Name']==after][0]
rows.insert(i+1,dict(Name=n,Year=y,Rating=rt,LetterboxdURI=uri))
for k,r in enumerate(rows,1): r['Position']=k
w=csv.DictWriter(open(D+'top-580.csv','w',newline='',encoding='utf-8'),fieldnames=['Position','Name','Year','Rating','LetterboxdURI']); w.writeheader(); w.writerows(rows)
w=csv.writer(open(D+'top-250.csv','w',newline='',encoding='utf-8')); w.writerow(['Position','Name','Year','Rating','Letterboxd URI'])
for r in rows[:250]: w.writerow([r['Position'],r['Name'],r['Year'],r['Rating'],r['LetterboxdURI']])
w=csv.writer(open(D+'four-star-order.csv','w',newline='',encoding='utf-8')); w.writerow(['Overall','4★ rank','Name','Year','Letterboxd URI','Locked'])
for k,r in enumerate([r for r in rows if float(r['Rating'])==4.0],1): w.writerow([r['Position'],k,r['Name'],r['Year'],r['LetterboxdURI'],'yes'])
print(n,'now #',[r['Position'] for r in rows if r['Name']==n][0],'of',len(rows))
