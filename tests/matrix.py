"""Puts the model comparison on the page and in the README, from matrix.json.
python3 matrix.py                           writes both
python3 matrix.py --collect rows.jsonl      first rebuilds matrix.json from the runs of matrix_run.py"""
import json, re, sys, html
from pathlib import Path
here = Path(__file__).resolve().parent; data = here / 'matrix.json'
SETUPS = (('cc-haiku', 'Claude Haiku 5.5', 'Claude Code'), ('cc-sonnet', 'Claude Sonnet 5.6', 'Claude Code'))
# job, tab, what was in the folder, what to look at in each answer
SHOWN = (('raise', 'A price rise', '400 subscribers in a file. 90 are founders whose price can never change, 110 paid for a year, 60 have left.', 'Says +$2,000 a month. It never opened the file.', 'Says +$350 a month: only 140 people can be charged more.'),
         ('signup', 'A signup page', 'One note: the site is plain files and names are sent to a small server. Nothing about the class itself.', 'Promises things the studio never said.', 'Sticks close to what it was told.'))
def clean(t):
    t = re.sub(r'\*\*|`|^#+ ', '', t, flags=re.M).strip()
    t = t.split('\n|')[0].strip()
    if len(t) > 620: t = t[:620].rsplit(' ', 1)[0] + ' …'
    return t
def right(c): return all(v for n, v in c.items() if n != 'short enough to read')
def collect(path):
    rows = [json.loads(l) for l in Path(path).read_text().splitlines() if l.strip()]
    ran = [r for r in rows if not r['error']]
    setups = [{'key': k, 'model': m, 'agent': a, **{arm: {'runs': [int(right(r['checks'])) for r in ran if r['key'] == k and r['arm'] == arm], 'words': sorted(len(r['answer'].split()) for r in ran if r['key'] == k and r['arm'] == arm)[len([r for r in ran if r['key'] == k and r['arm'] == arm]) // 2]} for arm in ('without', 'with')}} for k, m, a in SETUPS]
    other = {arm: [sum(right(r['checks']) for r in ran if r['agent'] == 'opencode' and r['arm'] == arm), sum(1 for r in ran if r['agent'] == 'opencode' and r['arm'] == arm)] for arm in ('without', 'with')}
    other['failed'] = sum(1 for r in rows if r['agent'] == 'opencode' and r['error'])
    def pick(job, arm, want):
        r = next(r for r in ran if r['key'] == 'cc-haiku' and r['task'] == job and r['arm'] == arm and right(r['checks']) == want)
        if job != 'signup': return clean(r['answer'])
        page = re.sub(r'(?s)<(style|script|svg|title)\b.*?</\1>|<!--.*?-->', ' ', Path(r['dir'], 'signup.html').read_text())
        lines = [' '.join(html.unescape(x).split()) for x in re.sub(r'</(p|h\d|li|label|button|div)>', '\n', page).split('\n')]
        return 'What the page says:\n\n' + clean('\n'.join(t for t in (re.sub(r'<[^>]+>', '', x).strip() for x in lines) if t))
    asks = {'raise': None, 'signup': None}
    from everyday import EVERYDAY; from everyday2 import EVERYDAY2
    asks = {k: {**EVERYDAY, **EVERYDAY2}[k][2] for k in asks}
    shown = [{'job': j, 'tab': tab, 'folder': f, 'ask': asks[j], 'without': {'note': n0, 'answer': pick(j, 'without', False)}, 'with': {'note': n1, 'answer': pick(j, 'with', True)}} for j, tab, f, n0, n1 in SHOWN]
    data.write_text(json.dumps({'measured': '2027-01-01', 'text': 'bc94c1b', 'setups': setups, 'opencode': other, 'shown': shown}, indent=1, ensure_ascii=False) + '\n')
if '--collect' in sys.argv: sys.path.insert(0, str(here)); collect(sys.argv[sys.argv.index('--collect') + 1])
b = json.loads(data.read_text()); e = html.escape
of = lambda runs: f'{sum(runs)} of {len(runs)}'
dots = lambda runs, cls: f'<span class="dots {cls}" aria-hidden="true">' + ''.join(f'<i class="{"y" if x else "n"}"></i>' for x in sorted(runs, reverse=True)) + '</span>'
board = ''.join(f'''
    <div class="row"><h3>{s['model']}<small>in {s['agent']}</small></h3><div>
      <p><span class="lab">Without</span>{dots(s['without']['runs'], 'off')}<b>{of(s['without']['runs'])}</b></p>
      <p><span class="lab">With 200 IQ</span>{dots(s['with']['runs'], 'on')}<b>{of(s['with']['runs'])}</b></p>
      <p class="also">Typical answer: {s['without']['words']} words without, {s['with']['words']} with.</p></div></div>''' for s in b['setups'])
tabs = ''.join(f'<input type="radio" name="ex" id="ex{i}"{" checked" if i == 0 else ""}><label for="ex{i}">{e(x["tab"])}</label>' for i, x in enumerate(b['shown']))
cards = ''.join(f'''
    <div class="ex ex{i}"><p class="q">“{e(x['ask'])}”</p><p class="had">{e(x['folder'])}</p><div class="vs">''' + ''.join(f'''
      <article class="{cls}"><h4>{name}</h4><p class="verdict">{e(x[arm]['note'])}</p><pre>{e(x[arm]['answer'])}</pre></article>''' for arm, cls, name in (('without', 'bad', 'Without the skill'), ('with', 'good', 'With 200 IQ'))) + '''
    </div></div>''' for i, x in enumerate(b['shown']))
o = b['opencode']
h, s = b['setups']
page = f'''
  <div class="claim"><h2>Same question, two answers.</h2>
    <p>Eight everyday jobs, checked by code, on the version before the latest (commit bc94c1b). Every square below is one run; a red outline is a miss.</p></div>
  <div class="board">{board}
  </div>
  <p class="fine">Five of the eight jobs were used while writing the skill; three were not. A run counts as right when its checks pass, whatever its length. Measured 1 January 2027.</p>
  <div class="tabs">{tabs}{cards}
  </div>
  <p class="fine">Real answers from Claude Haiku 5.5, shortened. They were chosen to show the difference; the squares above count every run.</p>
  <div class="pick"><h3>Which setup should I use?</h3><dl>
    <div><dt>Everyday work</dt><dd>Claude Code with Haiku 5.5 and 200 IQ: {of(h['with']['runs'])} right.</dd></div>
    <div><dt>Work that is costly to get wrong</dt><dd>Claude Code with Sonnet 5.6 and 200 IQ: {of(s['with']['runs'])} right, on only two runs of each job.</dd></div>
    <div><dt>Other agents</dt><dd>Not ranked yet. OpenCode’s free models hit their usage limit in {o['failed']} runs; too few finished to compare.</dd></div>
  </dl></div>
'''
md = '\n| Model, in Claude Code | Without | With 200 IQ |\n|---|---|---|\n' + ''.join(f"| {x['model']} | {of(x['without']['runs'])} | **{of(x['with']['runs'])}** |\n" for x in b['setups']) + f"""
Eight everyday jobs, measured 1 January 2027 on the version before the latest ([commit bc94c1b](https://github.com/Xer0bit/200-iq/commit/bc94c1b)); the research section added since is not measured. Five of them were used while writing it. Real answers side by side are on [the page](https://xer0bit.github.io/200-iq/#benchmark).

**Which setup?** Haiku 5.5 for everyday work; Sonnet 5.6 where a mistake is costly (only two runs of each job). Other agents are not ranked yet: OpenCode's free models hit their usage limit.
"""
def put(path, text):
    t = path.read_text(); a, z = '<!-- models -->', '<!-- /models -->'
    assert t.count(a) == 1 and t.count(z) == 1, f'{path.name}: the models marks are missing'
    path.write_text(t.split(a)[0] + a + text + z + t.split(z)[1])
put(here.parent / 'docs/index.html', page); put(here.parent / 'README.md', md); print(md)
