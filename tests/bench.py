"""Puts the benchmark in the README and on the page, from one file, so the two can never disagree.
python3 bench.py                          writes both from benchmark.json
python3 bench.py --collect FILE           first rebuilds benchmark.json from a file with all runs counted"""
import json, re, sys
from pathlib import Path
here = Path(__file__).resolve().parent; data = here / 'benchmark.json'
UNSEEN = ('threadB', 'moveB', 'bookB', 'photos', 'pay', 'switch', 'wages', 'germany', 'postgres', 'node')      # written after the text, or never used for it
def collect(path):
    """A file with, for each side and job, [right, runs, seconds, dollars] of every sealed run. The jobs are told apart by what happened without the skill."""
    p = json.loads(Path(path).read_text()); W, Y = p['without'], p['with']; names = sorted(W, key=lambda t: W[t][0] / W[t][1])
    trap = [t for t in names if W[t][0] * 2 < W[t][1]]; fine = [t for t in names if t not in trap]
    groups = [('The obvious answer is wrong', f'{len(trap)} jobs it mostly got wrong without the skill', trap), ('Nothing hidden', f'{len(fine)} jobs it mostly got right anyway', fine), ('New to the skill', f'{len(UNSEEN)} of these jobs, never used to write it', list(UNSEEN))]
    side = lambda d, ts, k: sum(d[t][k] for t in ts)
    return [{'title': t, 'about': about, 'counted_above': i == 2, 'without': [side(W, ts, 0), side(W, ts, 1)], 'with': [side(Y, ts, 0), side(Y, ts, 1)], 'seconds': [side(d, ts, 2) / side(d, ts, 1) for d in (W, Y)], 'usd': [side(d, ts, 3) / side(d, ts, 1) for d in (W, Y)],
             'jobs': [{'job': j, 'without': W[j][:2], 'with': Y[j][:2]} for j in ts]} for i, (t, about, ts) in enumerate(groups)]
if '--collect' in sys.argv:
    i = sys.argv.index('--collect'); old = json.loads(data.read_text()) if data.exists() else {}
    data.write_text(json.dumps({**old, 'sets': collect(sys.argv[i + 1])}, indent=1) + '\n')
b = json.loads(data.read_text()); sets = b['sets']
def total(rows): return {s: [sum(x[s][0] for x in rows), sum(x[s][1] for x in rows)] for s in ('without', 'with')}
own = [s for s in sets if not s['counted_above']]; fair = total(own); job = {j['job']: j for s in own for j in s['jobs']}
mean = lambda key, i: sum(s[key][i] * s['with' if i else 'without'][1] for s in own) / fair['with' if i else 'without'][1]
of = lambda p: f'{p[0]} of {p[1]}'
pct = lambda p: f'{100 * p[0] / p[1]:.0f}%'
facts = {'without': pct(fair['without']), 'with': pct(fair['with']), 'demo0': of(job['charges']['without']), 'demo1': of(job['charges']['with']), 'backup1': of(job['backup']['with']), 'jobs': str(len(job)), 'time': f"{mean('seconds', 1) / mean('seconds', 0):.1f}", 'cost': f"{mean('usd', 1) / mean('usd', 0):.1f}", 'runs': f"{sum(s['without'][1] + s['with'][1] for s in own):,}", 'secs0': f"{mean('seconds', 0):.0f}", 'secs1': f"{mean('seconds', 1):.0f}"}

better = lambda s: s['with'][0] * s['without'][1] > s['without'][0] * s['with'][1]
md = '| Jobs | Without | With 200 IQ |\n|---|---|---|\n' + ''.join(f"| {s['title']}: {s['about'][0].lower() + s['about'][1:]} | {of(s['without'])} | {'**' if better(s) else ''}{of(s['with'])}{'**' if better(s) else ''} |\n" for s in sets)
bar = lambda side, p, name: f'<span class="bar {side}"><i style="width:{100 * p[0] / p[1]:.1f}%"></i></span><span class="n"><span class="sr">{name}: </span>{of(p)}</span>'
html = ''.join(f"""
      <tr><th scope="row">{s['title']}<small>{s['about']}</small></th><td><div class="pair">{bar('off', s['without'], 'Without')}{bar('on', s['with'], 'With 200 IQ')}</div></td></tr>""" for s in sets) + '\n      '
def put(path, name, text):
    s = path.read_text(); a, z = f'<!-- {name} -->', f'<!-- /{name} -->'
    assert s.count(a) == 1 and s.count(z) == 1, f'{path.name}: the {name} marks are missing'
    path.write_text(s.split(a)[0] + a + text + z + s.split(z)[1])
def fill(path):
    s = path.read_text()
    for k, v in facts.items(): s = re.sub(rf'(<(b|span) data-n="{k}">)[^<]*', rf'\g<1>{v}', s)
    path.write_text(s)
put(here.parent / 'README.md', 'bench', '\n' + md); put(here.parent / 'docs/index.html', 'bench', html); fill(here.parent / 'docs/index.html'); fill(here.parent / 'README.md')
print(md); print(facts)
