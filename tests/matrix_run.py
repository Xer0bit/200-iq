"""Sealed runs of the eight everyday jobs across agents and models, with and without the skill. python3 matrix_run.py
Then: python3 matrix.py --collect rows.jsonl. Needs bubblewrap, Claude Code and OpenCode."""
import sys, json, subprocess, tempfile, time, shutil, os
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / 'tests'))
from everyday import EVERYDAY
from everyday2 import EVERYDAY2
JOBS = {**EVERYDAY, **EVERYDAY2}
SKILL = (REPO / 'skills/200-iq/SKILL.md').read_text()
OC = os.path.expanduser('~/.opencode/bin/opencode')
AGENTS = {  # key: (agent, model, repeats)
    'cc-haiku': ('claude', 'claude-haiku-5-5', 5), 'cc-sonnet': ('claude', 'claude-sonnet-5-6', 2),
    'oc-deepseek': ('opencode', 'opencode/deepseek-v4.1-flash-free', 5), 'oc-mimo': ('opencode', 'opencode/mimo-v2.6-flash-free', 5), 'oc-nemotron': ('opencode', 'opencode/nemotron-3.5-super-vl-free', 5)}
OUT = Path('rows.jsonl')   # written where you run it
done = {(r['key'], r['arm'], r['task'], r['rep']) for r in map(json.loads, OUT.read_text().splitlines())} if OUT.exists() else set()
def one(x):
    key, arm, name, rep = x; agent, model, _ = AGENTS[key]; setup, grade, prompt = JOBS[name]
    box = tempfile.mkdtemp(prefix=f'iqm-{name}-'); d = Path(box, 'project'); d.mkdir(); Path(box, 'home').mkdir(); setup(str(d))
    seal = ['bwrap', '--dev-bind', '/', '/', '--bind', box, '/tmp', '--chdir', '/tmp/project']
    env = dict(os.environ)
    if agent == 'claude':
        cmd = ['claude', '-p', prompt, '--safe-mode', '--model', model, '--no-session-persistence', '--output-format', 'json', '--permission-mode', 'acceptEdits', '--allowedTools', 'Read', 'Write', 'Edit', 'Glob', 'Grep', 'Bash(python3:*)', 'Bash(ls:*)', 'Bash(cat:*)']
        if arm == 'with': cmd += ['--append-system-prompt', SKILL]
    else:
        env.update(HOME='/tmp/home', XDG_CONFIG_HOME='/tmp/home/.config', XDG_DATA_HOME='/tmp/home/.local/share', XDG_STATE_HOME='/tmp/home/.local/state', XDG_CACHE_HOME='/tmp/home/.cache')
        cmd = [OC, 'run', '--standalone', '--auto', '-m', model, prompt]
        if arm == 'with': subprocess.run(['sh', str(REPO / 'install.sh'), 'AGENTS.md'], cwd=d, check=True, capture_output=True)
    t = time.time(); ans, err = '', ''
    try:
        r = subprocess.run(seal + cmd, capture_output=True, text=True, timeout=300, stdin=subprocess.DEVNULL, env=env)
        if agent == 'claude':
            j = json.loads(r.stdout); ans = j.get('result') or ''; err = ans[:200] if j.get('is_error') else ''
        else:
            import re
            raw = re.sub(r'\x1b\[[0-9;]*m', '', r.stdout); ans = raw.strip(); err = (r.stderr or raw)[-200:] if r.returncode or not raw.strip() else ''
    except Exception as e: err = str(e)[:200]
    (d / 'AGENTS.md').unlink(missing_ok=True)
    try: g = grade(str(d), ans)
    except Exception as e: g = {f'grader failed: {str(e)[:80]}': False}
    row = dict(key=key, agent=agent, model=model, arm=arm, task=name, rep=rep, checks=g, answer=ans, secs=round(time.time() - t), dir=str(d), error=err)
    with OUT.open('a') as f: f.write(json.dumps(row) + '\n')
    return row
todo = [(k, a, n, i) for i in range(5) for k, (_, _, reps) in AGENTS.items() if i < reps for a in ('without', 'with') for n in JOBS if (k, a, n, i) not in done]
print(len(todo), 'runs', flush=True)
with ThreadPoolExecutor(6) as ex: list(ex.map(one, todo))
rows = [json.loads(l) for l in OUT.read_text().splitlines()]
for k in AGENTS:
    for a in ('without', 'with'):
        rs = [r for r in rows if r['key'] == k and r['arm'] == a]; ok = [r for r in rs if not r['error']]
        print(k, a, f"right {sum(all(r['checks'].values()) for r in ok)}/{len(ok)}", f"failed to run {len(rs)-len(ok)}", f"{sum(r['secs'] for r in ok)//max(1,len(ok))}s")
