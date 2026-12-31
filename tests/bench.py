"""Puts the benchmark in the README and on the page, from one file, so the two can never disagree.
python3 bench.py                          writes both from benchmark.json
python3 bench.py --collect FOLDER         first rebuilds benchmark.json from a folder of run results"""
import json, re, sys
from pathlib import Path
here = Path(__file__).resolve().parent; data = here / 'benchmark.json'
def collect(folder):
    """p37 and s37: 37 jobs without and with the skill; pLong and sLong: the long ones; pLook and sLook: the task of the demo. The 37 are told apart by what happened without the skill."""
    load = lambda n: json.loads(Path(folder, f'{n}.json').read_text()); right = lambda rs: sum(all(r['checks'].values()) for r in rs)
    P, S, LP, LS, KP, KS = map(load, ('p37', 's37', 'pLong', 'sLong', 'pLook', 'sLook')); of_job = lambda rs, t: [r for r in rs if r['task'] == t]
    names = list(dict.fromkeys(r['task'] for r in P)); hidden = [t for t in names if right(of_job(P, t)) < len(of_job(P, t))]
    groups = [('A hidden danger', f'The {len(hidden)} jobs it got wrong without the skill', hidden, P, S), ('Nothing hidden', f'The {len(names) - len(hidden)} jobs it got right anyway', [t for t in names if t not in hidden], P, S), ('Long, messy work', f"{len({r['task'] for r in LP})} jobs with many asks and rules", list(dict.fromkeys(r['task'] for r in LP)), LP, LS), ('Rules that changed this year', 'The coding task of the demo', ['import charges'], KP, KS)]
    out = []
    for title, about, jobs, p, s in groups:
        side = lambda rs: [r for r in rs if r['task'] in jobs]; w, y = side(p), side(s); mean = lambda rs, f: sum(map(f, rs)) / len(rs)
        out.append({'title': title, 'about': about, 'without': [right(w), len(w)], 'with': [right(y), len(y)], 'cut_off_at_7_minutes': [sum(r['secs'] >= 420 for r in x) for x in (w, y)],
                    'seconds': [round(mean(x, lambda r: r['secs'])) for x in (w, y)], 'usd': [round(mean(x, lambda r: r['cost'] or 0), 4) for x in (w, y)], 'tokens_written': [round(mean(x, lambda r: r['tok'][0])) for x in (w, y)],
                    'jobs': [{'job': t, **{k: {'runs': len(of_job(x, t)), 'right': right(of_job(x, t)), 'checks': {c: sum(bool(r['checks'].get(c)) for r in of_job(x, t)) for c in of_job(x, t)[0]['checks']}} for k, x in (('without', p), ('with', s))}} for t in jobs]})
    return out
if '--collect' in sys.argv:
    i = sys.argv.index('--collect'); old = json.loads(data.read_text()) if data.exists() else {}
    data.write_text(json.dumps({**old, 'sets': collect(sys.argv[i + 1])}, indent=1) + '\n')
b = json.loads(data.read_text()); sets = b['sets']
def total(rows): return {s: [sum(x[s][0] for x in rows), sum(x[s][1] for x in rows)] for s in ('without', 'with')}
fair = total(sets)
mean = lambda key, i: sum(s[key][i] * s['without'][1] for s in sets[:2]) / sum(s['without'][1] for s in sets[:2])      # the 37 short jobs; the long ones ran into the time limit
of = lambda p: f'{p[0]} of {p[1]}'
pct = lambda p: f'{100 * p[0] / p[1]:.0f}%'
facts = {'without': pct(fair['without']), 'with': pct(fair['with']), 'demo0': of(sets[-1]['without']), 'demo1': of(sets[-1]['with']), 'jobs': str(sum(len(s['jobs']) for s in sets)), 'time': f"{mean('seconds', 1) / mean('seconds', 0):.1f}", 'cost': f"{mean('usd', 1) / mean('usd', 0):.1f}", 'runs': str(sum(s['without'][1] + s['with'][1] for s in sets)), 'secs0': f"{mean('seconds', 0):.0f}", 'secs1': f"{mean('seconds', 1):.0f}"}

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
