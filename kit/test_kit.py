"""python3 test_kit.py: install twice, keep the user's own things, remove cleanly, and when the hook speaks."""
import json, subprocess, sys, tempfile
from pathlib import Path
import ready, proof
d = Path(tempfile.mkdtemp()); own_md = '# Mine\n\nUse tabs.\n'; own = {'permissions': {'allow': ['Read']}, 'hooks': {'Stop': [{'hooks': [{'type': 'command', 'command': 'echo mine'}]}]}}
(d / 'CLAUDE.md').write_text(own_md); (d / '.claude').mkdir(); (d / '.claude/settings.json').write_text(json.dumps(own))
ready.found = lambda: ['claude', 'opencode']
run = lambda *a: ready.main([str(d), *a])
run('--apply'); first = (d / 'CLAUDE.md').read_text(), (d / '.claude/settings.json').read_text(); run('--apply')
assert first == ((d / 'CLAUDE.md').read_text(), (d / '.claude/settings.json').read_text()), 'second run changed something'
assert 'Use tabs.' in first[0] and first[0].count('# 200 IQ') == 1 and 'echo mine' in first[1] and all(c.split('/')[-1] in first[1] for c in ready.HOOKS.values())
assert (d / 'AGENTS.md').exists() and (d / '.200iq/screens.md').exists() and all((d / '.200iq' / f).exists() for f in __import__('re').findall(r'\.200iq/(\w+\.md)', (d / 'CLAUDE.md').read_text()))
run('--remove')
assert (d / 'CLAUDE.md').read_text() == own_md and json.loads((d / '.claude/settings.json').read_text()) == own
assert not (d / 'AGENTS.md').exists() and not (d / '.200iq').exists()
(d / 'CLAUDE.md').write_text('x\n<!-- 200-iq:start -->\ny\n')
try: run('--apply'); raise AssertionError('broken block accepted')
except SystemExit: pass
use = lambda n, **a: json.dumps({'message': {'content': [{'type': 'tool_use', 'name': n, 'input': a}]}})
v = lambda *l, **e: proof.verdict(e, '\n'.join(l))
assert v(use('Write', file_path='a.py'))
assert not v(use('Write', file_path='a.py'), use('Bash', command='python3 a.py'))
assert v(use('Bash', command='ls'), use('Edit', file_path='a.py')), 'a run before the change does not count'
assert v(use('Write', file_path='a.html'), use('Bash', command='ls'))
shot = use('Bash', command='chrome --screenshot=s.png a.html')
assert 'yourself' in v(use('Write', file_path='a.html'), shot), 'its own opinion is not a review'
assert not v(use('Write', file_path='a.html'), shot, use('Agent', prompt='judge mine.png against ref.png'))
assert v(use('Agent', prompt='judge mine.png'), use('Edit', file_path='a.html'), shot), 'a review before the change does not count'
assert not v(use('Write', file_path='notes.md')) and not v(use('Read', file_path='a.py'))
assert not v(use('Write', file_path='a.py'), stop_hook_active=True)
assert not v('not json', '{"message": "text"}')
said = lambda t, **k: json.dumps({'type': 'user', 'message': {'content': t}, **k})
result = json.dumps({'type': 'user', 'message': {'content': [{'type': 'tool_result', 'content': 'ok'}]}})
assert not v(said('fix it'), use('Write', file_path='a.py'), said('and what is X?')), 'an older request must not be judged again'
assert v(said('fix it'), use('Write', file_path='a.py'), result), 'a tool result is not the person speaking'
assert v(said('fix it'), use('Write', file_path='a.py'), said('hook feedback', isMeta=True)), 'a hook message is not the person speaking'
# the brain: learn, repeat, replace, refuse, keep on remove
import shutil
box = Path(tempfile.mkdtemp()); shutil.copy('brain.py', box / 'brain.py')
br = lambda *a: subprocess.run([sys.executable, str(box / 'brain.py'), *a], capture_output=True, text=True)
assert br('show').stdout == ''
assert br('add', 'user', 'Answer short, no tables', '--because', 'they said so').returncode == 0
br('add', 'user', 'answer SHORT, no tables', '--because', 'again')
data = lambda: json.loads((box / 'brain.json').read_text())['lessons']
assert len(data()) == 1 and data()[0]['seen'] == 2
for bad in (('add', 'fact', 'x', '--because', ''), ('add', 'nope', 'x', '--because', 'y'), ('add', 'fact', 'the password is hunter2', '--because', 'y'), ('add', 'tool', 'key ghp_abcdefghijklmnop1234', '--because', 'y'), ('forget', '99'), ('add', 'fact', 'z' * 300, '--because', 'y')):
    assert br(*bad).returncode != 0, bad
br('add', 'mistake', 'Run tests from kit/, not the root', '--because', 'import failed', '--replaces', '1'); assert data()[0]['kind'] == 'mistake' and len(data()) == 1
assert br('show').stdout.startswith('brain[1]{id,kind,seen,date,lesson}:') and '"Run tests from kit/, not the root"' in br('show').stdout
ps = [subprocess.Popen([sys.executable, str(box / 'brain.py'), 'add', 'project', f'fact number {i}', '--because', 't'], stdout=subprocess.DEVNULL) for i in range(12)]
assert [p.wait() for p in ps] == [0] * 12 and len(data()) == 13, 'two writing at once lost a lesson'
for i in range(90): br('add', 'fact', f'item {i}', '--because', 't')
assert len(data()) == 80
(box / 'brain.json').write_text('{broken'); assert br('add', 'user', 'a', '--because', 'b').returncode != 0 and (box / 'brain.json').read_text() == '{broken'
k = Path(tempfile.mkdtemp()); ready.main([str(k), '--apply']); (k / '.200iq/brain.json').write_text('{"version":1,"next":1,"lessons":[]}')
ready.main([str(k), '--apply']); assert (k / '.200iq/brain.json').exists(); ready.main([str(k), '--remove'])
assert (k / '.200iq/brain.json').exists() and not (k / '.200iq/screens.md').exists() and not (k / 'CLAUDE.md').exists()
# the optional judge: off unless asked for, never sends without a key or with a secret, failure is never a yes
import io, contextlib, judge
k = Path(tempfile.mkdtemp()); ready.main([str(k), '--apply']); assert not (k / '.200iq/judge.py').exists() and 'judge.py' not in (k / 'CLAUDE.md').read_text()
ready.main([str(k), '--apply', '--jev']); assert (k / '.200iq/judge.py').exists() and 'judge.py' in (k / 'CLAUDE.md').read_text()
ready.main([str(k), '--apply']); assert not (k / '.200iq/judge.py').exists() and 'judge.py' not in (k / 'CLAUDE.md').read_text()
sent = []
def fake(p):
    def open_(r, timeout): sent.append(json.loads(r.data)); return contextlib.closing(io.BytesIO(json.dumps({'answers': {n: {'type': 'noul', 'noul': v} for n, v in p.items()}}).encode()))
    return open_
def said(action, env, opener):
    o = io.StringIO()
    with contextlib.redirect_stdout(o): judge.main([action, '--request', 'clean up old users'], env, opener)
    return o.getvalue()
key = {'TYPESAFE_API_KEY': 'test'}; p = dict(destroys=.9, reaches_others=.02, costs_money=.01, asked_for=.2)
assert said('delete users.csv rows', {}, fake(p)).startswith('ASK') and not sent
assert said('export with password: hunter2', key, fake(p)).startswith('ASK') and not sent
assert said('delete users.csv rows', key, fake(p)).startswith('ASK: risk: destroys') and sent[-1]['state'] == {'action': 'delete users.csv rows', 'request': 'clean up old users'}
assert said('read a file', key, fake(dict(p, destroys=.05))).startswith('GO')
assert said('delete rows', key, fake(dict(p, asked_for=.95))).startswith('GO')
def down(r, timeout): raise OSError('offline')
assert said('x', key, down).startswith('ASK') and said('x', key, fake({'destroys': .1})).startswith('ASK') and said('x', key, fake(dict(p, destroys=7))).startswith('ASK')
print('ok')
