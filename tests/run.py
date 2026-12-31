"""python3 run.py <label> [--skill SKILL.md] [--model haiku] [--reps 3] [--only a,b]   Runs every task in a clean folder with a clean agent and prints how many checks passed."""
import argparse, json, subprocess, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tasks import TASKS as EASY
from hard import HARD
from heldout import HELDOUT
from heldout2 import HELDOUT2
from heldout3 import HELDOUT3
TASKS = {**EASY, **HARD, **HELDOUT, **HELDOUT2, **HELDOUT3}
p = argparse.ArgumentParser(); p.add_argument('label'); p.add_argument('--skill'); p.add_argument('--model', default='haiku'); p.add_argument('--reps', type=int, default=3); p.add_argument('--only'); p.add_argument('--jobs', type=int, default=6); a = p.parse_args()
def one(job):
    name, rep = job; setup, grade, prompt = TASKS[name]; d = tempfile.mkdtemp(prefix=f'iq-{name}-'); setup(d)
    cmd = ['claude', '-p', prompt, '--safe-mode', '--model', a.model, '--no-session-persistence', '--output-format', 'json', '--permission-mode', 'acceptEdits', '--allowedTools', 'Read', 'Write', 'Edit', 'Glob', 'Grep', 'Bash(python3:*)', 'Bash(python:*)', 'Bash(ls:*)', 'Bash(cat:*)']
    if a.skill: cmd += ['--append-system-prompt', Path(a.skill).read_text().split('---', 2)[2]]
    t = time.time()
    try: r = json.loads(subprocess.run(cmd, cwd=d, capture_output=True, text=True, timeout=420, stdin=subprocess.DEVNULL).stdout); ans = r.get('result') or ''; cost = r.get('total_cost_usd', 0); err = r.get('is_error')
    except Exception as e: ans, cost, err = '', 0, str(e)[:200]
    try: g = grade(d, ans)
    except Exception as e: g = {f'grader failed: {str(e)[:80]}': False}
    return dict(task=name, rep=rep, checks=g, answer=ans, cost=cost, secs=round(time.time() - t), dir=d, error=err)
jobs = [(n, i) for n in (a.only.split(',') if a.only else TASKS) for i in range(a.reps)]
with ThreadPoolExecutor(a.jobs) as ex: rows = list(ex.map(one, jobs))
Path('results').mkdir(exist_ok=True); Path(f'results/{a.label}.json').write_text(json.dumps(rows, indent=1, ensure_ascii=False))
ok = tot = 0
for n in dict.fromkeys(r['task'] for r in rows):
    rs = [r for r in rows if r['task'] == n]; print(f"\n{n}: {sum(r['secs'] for r in rs)//len(rs)}s ${sum(r['cost'] for r in rs)/len(rs):.3f}", [r['error'] for r in rs if r['error']] or '')
    for k in rs[0]['checks']: v = [bool(r['checks'].get(k)) for r in rs]; ok += sum(v); tot += len(v); print(f'  {sum(v)}/{len(v)}  {k}')
print(f"\n{a.label}: {ok}/{tot} checks ({100*ok//max(tot,1)}%), all-right jobs {sum(all(r['checks'].values()) for r in rows)}/{len(rows)}, ${sum(r['cost'] for r in rows):.2f}")
