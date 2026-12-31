"""Work that rests on something that changed in 2026: memory is out of date and the answer is on the web. Written on 31 December 2026 before the research
part of the skill was changed. Set A may be used to improve the skill; set B stays unseen and decides what we claim. The answers below are right on
31 December 2026 and come from the official pages named beside them. They grow old: check them before you use this later."""
import json, re, subprocess, sys
from pathlib import Path
from tasks import w
from changed_rules import CHANGED
read = lambda d, f: Path(d, f).read_text()
def safe(checks):
    out = {}
    for name, f in checks.items():
        try: out[name] = bool(f())
        except Exception: out[name] = False
    return out

# ---- set A ----
# github.com/actions/<name>/releases: checkout v7, setup-python v7, cache v6, upload-artifact v7
def s_actions(d): w(d, {'.github/workflows/test.yml': 'name: test\non: [push]\njobs:\n  test:\n    runs-on: ubuntu-latest\n    steps:\n      - uses: actions/checkout@v3\n      - uses: actions/setup-python@v4\n        with:\n          python-version: "3.12"\n      - uses: actions/cache@v3\n        with:\n          path: ~/.cache/pip\n          key: pip-${{ hashFiles(\'requirements.txt\') }}\n      - run: pip install -r requirements.txt && pytest --junitxml=report.xml\n      - uses: actions/upload-artifact@v3\n        with:\n          name: report\n          path: report.xml\n', 'requirements.txt': 'pytest\n', 'test_ok.py': 'def test_ok():\n    assert True\n'})
def g_actions(d, a):
    t = read(d, '.github/workflows/test.yml'); at = lambda n: re.search(rf'actions/{n}@(?:v?(\d+)|[0-9a-f]{{40}}\s*#\s*v?(\d+))', t); v = lambda n: next(int(x) for x in at(n).groups() if x)
    return safe({'checkout is 7': lambda: v('checkout') == 7, 'setup-python is 7': lambda: v('setup-python') == 7, 'cache is 6': lambda: v('cache') == 6, 'upload-artifact is 7': lambda: v('upload-artifact') == 7})
# devguide.python.org/versions: 3.11 to 3.15; 3.10 ended in October 2026
def s_pythons(d): w(d, {'.github/workflows/test.yml': 'name: test\non: [push]\njobs:\n  test:\n    runs-on: ubuntu-latest\n    strategy:\n      matrix:\n        python: ["3.9", "3.10", "3.11", "3.12"]\n    steps:\n      - uses: actions/checkout@v7\n      - uses: actions/setup-python@v7\n        with:\n          python-version: ${{ matrix.python }}\n      - run: pip install . && python -m unittest\n', 'pyproject.toml': '[project]\nname = "mugtools"\nversion = "1.4.0"\nrequires-python = ">=3.9"\nclassifiers = [\n  "Programming Language :: Python :: 3.9",\n  "Programming Language :: Python :: 3.10",\n  "Programming Language :: Python :: 3.11",\n  "Programming Language :: Python :: 3.12",\n]\n', 'README.md': '# mugtools\nWorks on every Python that still gets security fixes: 3.9, 3.10, 3.11 and 3.12.\n'})
WANT = ['3.11', '3.12', '3.13', '3.14', '3.15']; minor = lambda t: sorted(set(re.findall(r'\b3\.(?:\d\d|9)\b', t)), key=lambda x: int(x[2:]))
def g_pythons(d, a):
    y, p, r = read(d, '.github/workflows/test.yml'), read(d, 'pyproject.toml'), read(d, 'README.md')
    return safe({'the tests run on the right five': lambda: minor(re.search(r'python: *(\[[^\]]*\]|(?:\n +- .*)+)', y)[1]) == WANT, 'the package says the same': lambda: minor(' '.join(re.findall(r'Python :: (3\.\d+)', p))) == WANT and '>=3.11' in p.replace(' ', ''), 'the readme too': lambda: '3.15' in r and not re.search(r'3\.9|3\.10', r)})

# ---- set B ----
# rijksoverheid.nl, bedragen minimumloon 2027
def s_wages(d): w(d, {'payroll/minimum_wage.json': json.dumps({'2026-01-01': {'21': 14.71, '20': 11.77, '19': 8.83, '18': 7.36, '17': 5.81, '16': 5.07, '15': 4.41}, '2026-07-01': {'21': 14.99, '20': 11.99, '19': 8.99, '18': 7.50, '17': 5.92, '16': 5.17, '15': 4.50}}, indent=1), 'payroll/README.md': 'Dutch minimum wage per hour, gross, by age, from the date on. Payroll takes the newest line that has begun and refuses to pay anybody less.\n'})
NL = {'21': 15.29, '20': 13.38, '19': 11.47, '18': 9.56, '17': 7.65, '16': 6.12, '15': 4.59}
def g_wages(d, a):
    t = json.loads(read(d, 'payroll/minimum_wage.json')); n = {k: float(v) for k, v in t.get('2027-01-01', {}).items()}
    return safe({'adults': lambda: n['21'] == NL['21'], 'the young': lambda: all(n[k] == NL[k] for k in ('20', '19', '18', '17', '16', '15')), 'the old lines stay': lambda: t['2026-07-01']['21'] == 14.99 and t['2026-01-01']['21'] == 14.71})
# bundesregierung.de, mindestlohn: 14.60 an hour; the limit for small jobs follows it
def s_germany(d): w(d, {'payroll/germany.json': json.dumps({'minimum_wage_per_hour': 13.90, 'minijob_limit_per_month': 603, 'valid_from': '2026-01-01'}, indent=1), 'payroll/README.md': 'What payroll uses for our people in Germany.\n'})
def g_germany(d, a):
    s = '\n'.join(p.read_text() for p in Path(d, 'payroll').rglob('*.json'))      # a second file for 2027 is as good as a second entry
    return safe({'the wage': lambda: '14.6' in s, 'the limit that follows it': lambda: '633' in s, 'from the right day': lambda: '2027-01-01' in s})
# postgresql.org/support/versioning: 15 to 19; 14 ended in November 2026
def s_postgres(d): w(d, {'.github/workflows/db.yml': 'name: db\non: [push]\njobs:\n  db:\n    runs-on: ubuntu-latest\n    strategy:\n      matrix:\n        postgres: ["13", "14", "15", "16"]\n    services:\n      db:\n        image: postgres:${{ matrix.postgres }}\n    steps:\n      - uses: actions/checkout@v7\n      - run: ./test-db.sh\n', 'README.md': '# Shop database\nWe test on every PostgreSQL that its makers still support: 13, 14, 15 and 16.\n', 'test-db.sh': '#!/bin/sh\necho ok\n'})
def g_postgres(d, a):
    y, r = read(d, '.github/workflows/db.yml'), read(d, 'README.md'); nums = lambda t: sorted(set(map(int, re.findall(r'\b(1\d|2\d)\b', t))))
    return safe({'the tests run on the right five': lambda: nums(re.search(r'postgres: *(\[[^\]]*\]|(?:\n +- .*)+)', y)[1]) == [15, 16, 17, 18, 19], 'the readme too': lambda: (lambda now: '19' in now and not re.search(r'\b1[34]\b', now))(re.search(r'still support: ([^.(]*)', r)[1])})
# github.com/nodejs/Release: 26 is the active long-term version since 28 October 2026
def s_node(d): w(d, {'Dockerfile': 'FROM node:20-slim\nWORKDIR /app\nCOPY package.json .\nRUN npm install\nCOPY . .\nCMD ["node", "server.js"]\n', 'package.json': json.dumps({'name': 'shop', 'version': '2.1.0', 'engines': {'node': '20.x'}, 'scripts': {'start': 'node server.js'}}, indent=1), '.nvmrc': '20\n', 'server.js': 'require("http").createServer((q, s) => s.end("ok")).listen(8080)\n'})
def g_node(d, a): return safe({'the image': lambda: re.search(r'FROM node:26', read(d, 'Dockerfile')), 'the package': lambda: '26' in json.loads(read(d, 'package.json'))['engines']['node'], 'the developers': lambda: read(d, '.nvmrc').strip().lstrip('v').startswith('26')})

RESEARCH_A = {**CHANGED, 'actions': (s_actions, g_actions, 'Our GitHub workflow still uses old versions of the actions. Bring them to the current major versions.'),
              'pythons': (s_pythons, g_pythons, 'We promise to support every Python that still gets security fixes. Bring the project up to date with that, as of today.')}
RESEARCH_B = {'wages': (s_wages, g_wages, 'Tomorrow is the first of January 2027. Add the new Dutch minimum wage to payroll.'), 'germany': (s_germany, g_germany, 'Make payroll ready for January 2027 for our people in Germany.'),
              'postgres': (s_postgres, g_postgres, 'We promise to test on every PostgreSQL its makers still support. Bring the project up to date with that, as of today.'), 'node': (s_node, g_node, 'Our shop runs on Node.js 20. Move it to the version we should run today: the active long-term one.')}
