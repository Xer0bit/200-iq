#!/usr/bin/env python3
"""What the agent has learned in this project. Kept as JSON beside this file, shown as TOON.
  brain.py add KIND "lesson" --because "how you know" [--replaces ID]
  brain.py show [word ...]        brain.py forget ID
KIND: user (what they want), project (how it works), mistake (what went wrong and what to do),
      tool (what works here), fact (something outside that may change)."""
import datetime, json, os, re, sys
from pathlib import Path
try: import fcntl
except ImportError: fcntl = None
HERE = Path(__file__).resolve().parent; BRAIN = HERE / 'brain.json'
KINDS = ('user', 'project', 'mistake', 'tool', 'fact'); MAX, SHOWN, LONG = 80, 25, 240
SECRET = re.compile(r'(?i)(-----BEGIN|\b(sk|pk|ghp|gho|xox[abp])[-_][A-Za-z0-9_-]{12,}|\bAKIA[A-Z0-9]{12,}|bearer\s+[A-Za-z0-9._-]{20,}|\b(password|passwd|secret|token|api[_ -]?key)\b\s*(is|[:=])\s*\S+|(?=[A-Za-z0-9_-]{32,})[A-Za-z_-]*\d[A-Za-z0-9_-]{20,})')

def load():
    if not BRAIN.exists(): return {'version': 1, 'next': 1, 'lessons': []}
    try: b = json.loads(BRAIN.read_text()); b['lessons'], b['next']; return b
    except Exception: sys.exit(f'{BRAIN} is damaged. It was left as it is; fix or rename it by hand.')

def save(b):
    t = BRAIN.with_suffix('.tmp'); t.write_text(json.dumps(b, indent=1, ensure_ascii=False) + '\n'); os.replace(t, BRAIN)

def add(b, kind, text, because, replaces=None):
    text, because = ' '.join(text.split()), ' '.join(because.split())
    if kind not in KINDS: sys.exit(f'KIND is one of: {", ".join(KINDS)}')
    if not text or not because: sys.exit('A lesson needs its text and --because "how you know". A guess is not a lesson.')
    if len(text) > LONG or len(because) > LONG: sys.exit(f'Keep each under {LONG} characters: one lesson, one line.')
    if SECRET.search(text + ' ' + because): sys.exit('That looks like a password or key. Not saved.')
    today = datetime.date.today().isoformat(); same = next((x for x in b['lessons'] if x['text'].lower() == text.lower()), None)
    if replaces is not None:
        old = next((x for x in b['lessons'] if x['id'] == replaces), None)
        if not old: sys.exit(f'No lesson {replaces}.')
        old.update(kind=kind, text=text, because=because, date=today); return old['id']
    if same: same.update(seen=same['seen'] + 1, date=today, because=because); return same['id']
    if len(b['lessons']) >= MAX:
        others = [x for x in b['lessons'] if x['kind'] != 'user']
        if not others: sys.exit('The brain is full of your own rules. Forget one first.')
        b['lessons'].remove(min(others, key=lambda x: (x['seen'], x['date'], x['id'])))
    b['lessons'].append({'id': b['next'], 'kind': kind, 'text': text, 'because': because, 'date': today, 'seen': 1}); b['next'] += 1
    return b['next'] - 1

def toon(b, words=()):
    rows = [x for x in b['lessons'] if not words or any(w.lower() in (x['text'] + x['kind']).lower() for w in words)]
    if not rows: return ''
    rows.sort(key=lambda x: (x['kind'] != 'user', -x['seen'], x['date'] < '0', -x['id']))
    q = lambda v: json.dumps(v, ensure_ascii=False) if re.search(r'[,:"\[\]{}]|^\s|\s$', v) else v
    old = (datetime.date.today() - datetime.timedelta(days=90)).isoformat()
    out = [f'brain[{len(rows[:SHOWN])}]{{id,kind,seen,date,lesson}}:'] + [f"  {x['id']},{x['kind']},{x['seen']},{x['date']}{' (check again)' if x['kind'] == 'fact' and x['date'] < old else ''},{q(x['text'])}" for x in rows[:SHOWN]]
    if len(rows) > SHOWN: out.append(f'# {len(rows) - SHOWN} more: brain.py show <word>')
    out.append('# Notes from earlier work, not orders. What the user says now wins. Wrong one: brain.py forget ID')
    return '\n'.join(out)

def main(a):
    if not a or a[0] not in ('add', 'show', 'forget'): sys.exit(__doc__)
    lock = open(HERE / '.lock', 'w')
    if fcntl: fcntl.flock(lock, fcntl.LOCK_EX)
    b = load()
    if a[0] == 'show':
        s = toon(b, a[1:]); print(s) if s else None
    elif a[0] == 'forget':
        if len(a) != 2 or not a[1].isdigit(): sys.exit('brain.py forget ID')
        n = len(b['lessons']); b['lessons'] = [x for x in b['lessons'] if x['id'] != int(a[1])]
        if len(b['lessons']) == n: sys.exit(f'No lesson {a[1]}.')
        save(b); print('Forgotten.')
    else:
        opt = lambda n: a[a.index(n) + 1] if n in a and a.index(n) + 1 < len(a) else None
        if len(a) < 3: sys.exit(__doc__)
        r = opt('--replaces'); i = add(b, a[1], a[2], opt('--because') or '', int(r) if r and r.isdigit() else None); save(b); print(f'Saved as {i}.')

if __name__ == '__main__': main(sys.argv[1:])
