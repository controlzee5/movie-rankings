# Compare Chris's live Letterboxd lists with data/lists copies. --apply rewrites local copies to match.
import functools,builtins; print=functools.partial(builtins.print,flush=True)
import sys,re,csv,io,glob,os,html,time,subprocess; sys.path.insert(0,'.')
from load import D
def fetch(slug):
    names=[]; p=1
    while True:
        u=f'https://letterboxd.com/control_zee/list/{slug}/'+(f'page/{p}/' if p>1 else '')
        r=subprocess.run(['curl','-sSf','--max-time','40',u],capture_output=True)
        if r.returncode: return names if p>1 else None, p>1
        s=r.stdout.decode(); got=[]
        a=s.find('<li class="posteritem'); body=s[a:s.find('</ul>',a)] if a>=0 else ''
        for li in body.split('<li class="posteritem')[1:]:
            m=re.search(r'data-item-name="(.*?) \((\d{4})\)".*?&quot;lid&quot;:&quot;(\w+)&quot;',li)
            if m: got.append((html.unescape(m.group(1)),m.group(2),'https://boxd.it/'+m.group(3)))
        if not got: return (names, True) if p>1 else (None, False)   # blocked/empty page: never treat as a real empty list
        names+=got; time.sleep(2)
        if f'/list/{slug}/page/{p+1}/' not in s: return names, False
        p+=1
only=[a for a in sys.argv[1:] if not a.startswith('--')]
for f in sorted(glob.glob(D+'lists/*.csv')):
    slug=os.path.basename(f)[:-4]
    if only and slug not in only: continue
    rows=list(csv.reader(io.StringIO(open(f,encoding='utf-8-sig').read())))
    i=[k for k,r in enumerate(rows) if r[:2]==['Position','Name']][0]
    loc=[(r[1],r[2]) for r in rows[i+1:] if len(r)>3 and r[0]]
    live,partial=fetch(slug)
    if live is None: print(f'{slug}: could not load'); continue
    lv=[(a,b) for a,b,_ in live]
    if partial: print(f'{slug}: only first {len(lv)} of {len(loc)} loaded'); lv_cmp=loc[:len(lv)]
    else: lv_cmp=loc
    if lv==lv_cmp: continue
    print(f'{slug}: DIFFERS  live {len(lv)} vs local {len(loc)}')
    add=[x for x in lv if x not in loc]; rem=[x for x in lv_cmp if x not in lv]
    if add: print('   added:',add)
    if rem: print('   removed:',rem)
    moved=[(x,loc.index(x)+1,lv.index(x)+1) for x in lv if x in loc and loc.index(x)!=lv.index(x)]
    if moved and not add and not rem: print('   moved:',moved[:8])
    if '--apply' in sys.argv and not partial:
        out=io.StringIO(); csv.writer(out,lineterminator='\n').writerows(rows[:i+1]+[[n,a,b,u,''] for n,(a,b,u) in enumerate(live,1)])
        open(f,'w',encoding='utf-8').write(out.getvalue()); print('   applied')
