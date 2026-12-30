# Film facts from Letterboxd (director, collection/franchise, studio), cached in data/film-meta.json.
# python3 meta.py --lists   : learn slugs for every film on the ranked lists and fetch their facts (slow, one-time)
import sys, os, re, json, time, glob, html, subprocess
sys.path.insert(0, '.')
from load import D
MF, SF = D + 'film-meta.json', D + 'slugs.json'
meta = json.load(open(MF)) if os.path.exists(MF) else {}
slugs = json.load(open(SF)) if os.path.exists(SF) else {}

def get(url):
    r = subprocess.run(['curl', '-sSf', '--max-time', '40', url], capture_output=True)
    return r.stdout.decode('utf-8', 'replace') if r.returncode == 0 else None

def slug_of(uri):
    m = re.search(r'/film/([^/]+)/', uri)
    return m.group(1) if m else slugs.get(uri)

def facts(slug):
    if slug in meta: return meta[slug]
    s = get(f'https://letterboxd.com/film/{slug}/'); time.sleep(1)
    if not s: return None
    f = dict(d=sorted(set(re.findall(r'/director/([a-z0-9-]+)/', s))), c=sorted(set(re.findall(r'/films/in/([a-z0-9-]+)/', s))),
             s=sorted(set(re.findall(r'/studio/([a-z0-9-]+)/', s))))
    meta[slug] = f
    return f

def save():
    json.dump(meta, open(MF, 'w'), indent=0, sort_keys=True); json.dump(slugs, open(SF, 'w'), indent=0, sort_keys=True)

def learn_list_slugs(listslug):
    p = 1
    while True:
        s = get(f'https://letterboxd.com/control_zee/list/{listslug}/' + (f'page/{p}/' if p > 1 else '')); time.sleep(1.5)
        if not s: return
        for m in re.finditer(r'data-item-slug="([^"]+)".*?&quot;lid&quot;:&quot;(\w+)&quot;', s):
            slugs['https://boxd.it/' + m.group(2)] = m.group(1)
        if f'/list/{listslug}/page/{p+1}/' not in s: return
        p += 1

if __name__ == '__main__' and '--lists' in sys.argv:
    files = sorted(glob.glob(D + 'lists/*.csv'))
    for f in files:
        learn_list_slugs(os.path.basename(f)[:-4]); print('slugs', os.path.basename(f), len(slugs), flush=True)
    save()
    import csv, io
    want = set()
    for f in files:
        rows = list(csv.reader(io.StringIO(open(f, encoding='utf-8-sig').read())))
        i = [k for k, r in enumerate(rows) if r[:2] == ['Position', 'Name']][0]
        for r in rows[i + 1:]:
            if len(r) > 3 and r[0]:
                s = slug_of(r[3])
                if s: want.add(s)
    todo = [s for s in sorted(want) if s not in meta]
    print(len(want), 'films,', len(todo), 'to fetch', flush=True)
    for n, s in enumerate(todo, 1):
        facts(s)
        if n % 50 == 0: save(); print(n, flush=True)
    save(); print('done', len(meta))
