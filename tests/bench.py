"""Puts the benchmark in the README and on the page, from one file, so the two can never disagree.
python3 bench.py                          writes both from benchmark.json
python3 bench.py --collect FOLDER         first rebuilds benchmark.json from a folder of run results"""
import json, re, sys
from pathlib import Path
here = Path(__file__).resolve().parent; data = here / 'benchmark.json'
# name of the run files (p3.json without the skill, s3.json with it), title, whether the skill was written without ever seeing these jobs
SETS = [('6', 'Everyday tools', True), ('1', 'Easy jobs', True), ('3', 'Scripts with a trap', False), ('4', 'Harder jobs', False), ('2', 'Mixed jobs', False), ('5', 'Backups and duplicates', False)]
def collect(folder):
    out = []
    for key, title, unseen in SETS:
        rows = {side: json.loads(Path(folder, f'{k}{key}.json').read_text()) for side, k in (('without', 'p'), ('with', 's'))}
        jobs = []
        for job in dict.fromkeys(r['task'] for r in rows['without']):
            j = {'job': job}
            for side, rs in rows.items():
                rs = [r for r in rs if r['task'] == job]      # a run that broke off counts as not right
                j[side] = {'runs': len(rs), 'right': sum(not r['error'] and all(r['checks'].values()) for r in rs), 'checks': {k: sum(bool(r['checks'].get(k)) for r in rs) for k in rows['without'][[r['task'] for r in rows['without']].index(job)]['checks']}}
            jobs.append(j)
        n = lambda side, what: sum(j[side][what] for j in jobs)
        out.append({'title': title, 'unseen': unseen, 'without': [n('without', 'right'), n('without', 'runs')], 'with': [n('with', 'right'), n('with', 'runs')],
                    'seconds': [round(sum(r['secs'] for r in rows[s]) / len(rows[s])) for s in ('without', 'with')], 'usd': [round(sum(r['cost'] or 0 for r in rows[s]) / len(rows[s]), 4) for s in ('without', 'with')], 'jobs': jobs})
    return out
if '--collect' in sys.argv:
    i = sys.argv.index('--collect'); old = json.loads(data.read_text()) if data.exists() else {}
    data.write_text(json.dumps({**old, 'sets': collect(sys.argv[i + 1])}, indent=1) + '\n')
b = json.loads(data.read_text()); sets = b['sets']
def total(rows): return {s: [sum(x[s][0] for x in rows), sum(x[s][1] for x in rows)] for s in ('without', 'with')}
fair = total([s for s in sets if s['unseen']])
mean = lambda key, i: sum(s[key][i] * s['with' if i else 'without'][1] for s in sets) / sum(s['with' if i else 'without'][1] for s in sets)
of = lambda p: f'{p[0]} of {p[1]}'; note = lambda s: 'never used to write the skill' if s['unseen'] else 'used to improve the skill'
facts = {'without': of(fair['without']), 'with': of(fair['with']), 'time': f"{mean('seconds', 1) / mean('seconds', 0):.1f}", 'cost': f"{mean('usd', 1) / mean('usd', 0):.1f}", 'runs': str(sum(s['without'][1] + s['with'][1] for s in sets)), 'secs0': f"{mean('seconds', 0):.0f}", 'secs1': f"{mean('seconds', 1):.0f}"}

md = '| Jobs | Without | With 200 IQ |\n|---|---|---|\n' + ''.join(f"| {s['title']} ({note(s)}) | {of(s['without'])} | {'**' if s['with'][0] > s['without'][0] else ''}{of(s['with'])}{'**' if s['with'][0] > s['without'][0] else ''} |\n" for s in sets)
bar = lambda side, p, name: f'<span class="bar {side}"><i style="width:{100 * p[0] / p[1]:.1f}%"></i></span><span class="n"><span class="sr">{name}: </span>{of(p)}</span>'
html = ''.join(f"""
      <tr><th scope="row">{s['title']}<small>{note(s).capitalize()}</small></th><td><div class="pair">{bar('off', s['without'], 'Without')}{bar('on', s['with'], 'With 200 IQ')}</div></td></tr>""" for s in sets) + '\n      '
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
