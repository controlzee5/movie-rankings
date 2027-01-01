# Daily check: runs every step, writes report.md, prints NOTIFY=1 when something needs Chris.
# Run from data/scripts:  python3 daily.py
import subprocess, sys, re, os
def run(*a, timeout=900):
    try:
        r = subprocess.run([sys.executable, *a], capture_output=True, text=True, timeout=timeout)
        return (r.stdout + r.stderr).strip()
    except subprocess.TimeoutExpired:
        return f'{a[0]}: timed out'
sections = []; notify = False
def add(title, body, flag, info=False):
    global notify
    notify |= flag
    if flag or info: sections.append(f'## {title}\n\n```\n{body}\n```')

ll = run('lists_live.py', '--apply')
bad = [l for l in ll.splitlines() if 'could not load' in l or 'only first' in l]
changed = [l for l in ll.splitlines() if 'DIFFERS' in l or l.strip().startswith(('added:', 'removed:', 'moved:'))]
if len(bad) > 5:
    add('Letterboxd blocked the list check', f'{len(bad)} of 65 lists could not load. Nothing was applied for them.\n' + '\n'.join(bad[:10]), True)
elif bad:
    add('Some lists could not load', '\n'.join(bad), True)
if changed:
    add('List edits pulled from Letterboxd (for info)', '\n'.join(changed), False, info=True)

# Raw contradiction output goes to a log for Claude, not into the issue: the page turns it into questions.
cl = run('check_lists.py'); oc = run('order_check.py')
open(os.path.join('..', 'check-log.txt'), 'w').write(cl + '\n\n' + oc + '\n')
clash = 'all lists consistent' not in cl or 'top-580 matches all lists' not in oc
tl = run('top250_live.py')
if 'LIVE TOP 250 MATCHES' not in tl:
    add("Chris's Top 250 on Letterboxd", tl.replace('LIVE DIFFERS: ', ''), True)
di = run('diary.py')
if 'nothing new' not in di:
    add('New diary entries', di, False, info=True)
    for m in re.finditer(r'^TOP 250: (.+?) \((\d{4})\) (?:new|[\d.]+ -> )([\d.]+)★', di, re.M):
        name, year, rt = m.groups()
        if float(rt) >= 4:
            args = ['place.py', name, year, rt] + ([] if ' new' in m.group(0) else ['--rerate'])
            out = run(*args).splitlines()
            add(f'Where {name} ({year}) can go', '\n'.join(out[:3] + [l for l in out if l.startswith('  #')][:40]), False, info=True)

lc = run('listcheck.py')
if 'no lists to add films to' not in lc:
    add('Lists to add films to', lc + '\n\nThey are also on https://controlzee5.github.io/movie-rankings/ (tap Skip there if a film should not go on a list).', True)
pe = run('pending.py')
n = int(re.search(r'(\d+) question', pe).group(1)) if re.search(r'(\d+) question', pe) else 0
if n: add('Questions for you', f'Some of your lists disagree with each other or with your ranking. {n} question(s) will sort it out: https://controlzee5.github.io/movie-rankings/ . You get one short list of edits when you finish.' if clash else f'{n} question(s) waiting. Answer them at https://controlzee5.github.io/movie-rankings/', True)
elif clash:
    import json
    aw = json.load(open('../awaiting.json')) if os.path.exists('../awaiting.json') else []
    if aw: add('Waiting on list edits', 'Some lists still have edits you were already given (see the list-edits issue). Nothing new to answer.', False, info=True)
    else: add('Lists disagree', 'Some lists disagree, but there is nothing to answer yet. Claude will look at it.', True)
other = [l for l in pe.splitlines() if 'question(s) waiting' not in l]
other = [l for l in other if 'A list needs fixing first' not in l]
if other: add('Automatic changes', '\n'.join(other), any('Something kept repeating' in l for l in other), info=True)
report = '# Daily movie check\n\n' + ('\n\n'.join(sections) if sections else 'All clean.')
if len(report) > 60000: report = report[:60000] + '\n```\n\n(cut short: too long for an issue)'
open('report.md', 'w').write(report + '\n')
print(report)
print('NOTIFY=1' if notify else 'NOTIFY=0')
gh = os.environ.get('GITHUB_OUTPUT')
if gh: open(gh, 'a').write(f'notify={int(notify)}\n')
