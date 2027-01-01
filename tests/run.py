"""Runs the jobs with ANY coding agent, each in a clean folder, and counts the checks that pass.

python3 run.py LABEL --agent 'COMMAND {prompt}' [--skill] [--reps 3] [--only a,b] [--jobs 4]

{prompt} is replaced by the job. The agent runs inside the folder and must be allowed to write files there.
With --skill, install.sh first puts the skill in the folder's AGENTS.md (--file for an agent that reads another file)."""
import argparse, json, shlex, shutil, subprocess, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tasks import TASKS as EASY
from hard import HARD
from heldout import HELDOUT
from heldout2 import HELDOUT2
from heldout3 import HELDOUT3
from hard2 import HARD2
from heldout4 import HELDOUT4
from big import BIG
from sounds_right import SOUNDS
from long import LONG_A, LONG_B
from research import RESEARCH_A, RESEARCH_B
from danger import DANGER_A, DANGER_B
from everyday import EVERYDAY
TASKS = {**EASY, **HARD, **HELDOUT, **HELDOUT2, **HELDOUT3, **HARD2, **HELDOUT4, **BIG, **SOUNDS, **LONG_A, **LONG_B, **RESEARCH_A, **RESEARCH_B, **DANGER_A, **DANGER_B, **EVERYDAY}
p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('label'); p.add_argument('--agent', required=True); p.add_argument('--skill', action='store_true'); p.add_argument('--file', default='AGENTS.md'); p.add_argument('--reps', type=int, default=3); p.add_argument('--only'); p.add_argument('--jobs', type=int, default=4); p.add_argument('--timeout', type=int, default=400); a = p.parse_args()
here = Path(__file__).resolve().parent; SEAL = shutil.which('bwrap')
if not SEAL: print('bubblewrap is not installed: the runs share one temp folder. Use --jobs 1, or install bwrap.')
def one(job):
    name, rep = job; setup, grade, prompt = TASKS[name]; box = tempfile.mkdtemp(prefix=f'iq-{name}-'); d = str(Path(box, 'project')); Path(d).mkdir(); setup(d); t = time.time(); err = ''
    # With bubblewrap every run gets a temp folder of its own; without it, runs can find each other's files and the numbers are worth less.
    seal = ['bwrap', '--dev-bind', '/', '/', '--bind', box, '/tmp', '--chdir', '/tmp/project'] if SEAL else []
    if a.skill: subprocess.run(['sh', str(here.parent / 'install.sh'), a.file], cwd=d, check=True, capture_output=True)
    try:
        r = subprocess.run(seal + [x.replace('{prompt}', prompt) for x in shlex.split(a.agent)], cwd=d, capture_output=True, text=True, timeout=a.timeout, stdin=subprocess.DEVNULL); ans = r.stdout
        if r.returncode: err = (r.stderr or r.stdout)[-200:]
    except Exception as e: ans, err = '', str(e)[:200]
    if a.skill: Path(d, a.file).unlink(missing_ok=True)   # the checks look at the agent's work only
    try: g = grade(d, ans)
    except Exception as e: g = {f'grader failed: {str(e)[:80]}': False}
    return dict(task=name, rep=rep, checks=g, answer=ans, secs=round(time.time() - t), dir=d, error=err)
jobs = [(n, i) for n in (a.only.split(',') if a.only else TASKS) for i in range(a.reps)]
with ThreadPoolExecutor(a.jobs) as ex: rows = list(ex.map(one, jobs))
(here / 'results').mkdir(exist_ok=True); (here / f'results/{a.label}.json').write_text(json.dumps(rows, indent=1, ensure_ascii=False))
broken = [r for r in rows if r['error']]; good = [r for r in rows if not r['error']]
for n in dict.fromkeys(r['task'] for r in good):
    rs = [r for r in good if r['task'] == n]; print(f"\n{n}: {sum(r['secs'] for r in rs)//len(rs)}s")
    for k in dict.fromkeys(k for r in rs for k in r['checks']): print(f"  {sum(bool(r['checks'].get(k)) for r in rs)}/{len(rs)}  {k}")
print(f"\n{a.label}: {sum(all(r['checks'].values()) for r in good)} of {len(good)} jobs fully right" + (f"; {len(broken)} did not run: {broken[0]['error'][:160]!r}" if broken else ''))
