#!/usr/bin/env python3
"""Before a tool runs: is it safe for this computer, within budget, and was the looking-up done first?
Limits can be changed in .200iq/limits.json. On any problem here the tool is allowed."""
import json, re, shlex, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from proof import since
import gate

LIMITS = {'helpers': 3, 'web': 20, 'same_command': 3}
TMP = Path('/tmp').resolve()   # on a Mac /tmp is a link to /private/tmp
HEREDOC = re.compile(r"<<-?\s*(['\"]?)(\w+)\1[^\n]*\n.*?\n\2\b", re.S)
WRAPPERS = {'env', 'nohup', 'time', 'timeout', 'nice', 'command', 'xargs'}

def segments(command):
    """The commands a shell line would start. Heredoc bodies and quoted text are not commands."""
    command = HEREDOC.sub(lambda m: m.group(0).split('\n', 1)[0], command)
    try:
        lex = shlex.shlex(command.replace('\n', ' ; '), posix=True, punctuation_chars=';&|()'); lex.whitespace_split = True; words = list(lex)
    except ValueError: return []
    out, cur = [], []
    for w in words:
        if set(w) <= set(';&|()'):
            out.append((w, cur)); cur = []
        else: cur.append(w)
    out.append(('', cur))
    return [(sep, c) for sep, c in out if c]

def words_of(cmd):
    i = 0
    while i < len(cmd) and ('=' in cmd[i] and not cmd[i].startswith('-') or cmd[i] in WRAPPERS or (i and cmd[i - 1] == 'timeout')): i += 1
    return cmd[i:]

def outside(path, cwd):
    p = (cwd / Path(path).expanduser()).resolve()
    return not (p.is_relative_to(cwd) and p != cwd) and not (p.is_relative_to(TMP) and p != TMP)

def risk(command, cwd):
    """('deny' | 'ask', reason) or None."""
    prev, found = None, None
    for sep, raw in segments(command):
        c = words_of(raw)
        if not c: prev = None; continue
        name, args = Path(c[0]).name, c[1:]; flags = [a for a in args if a.startswith('-')]; rest = [a for a in args if not a.startswith('-')]
        if any('200-iq/config.json' in w for w in raw): return 'deny', 'That file holds the user\'s key. Use needs.py; it never shows the key.'
        if name in ('sudo', 'doas', 'su'): return 'deny', 'Nothing runs as administrator from here. Give the user the command to run themselves.'
        if '--break-system-packages' in args: return 'deny', 'Do not change the system Python. Use pipx or a project .venv.'
        if prev and prev[0] == '|' and name in ('sh', 'bash', 'zsh') and prev[1] in ('curl', 'wget'): return 'deny', 'Do not run a script straight from the internet. Download it, read it, then ask.'
        if name == 'mkfs' or name.startswith('mkfs.') or (name == 'dd' and any(a.startswith('of=/dev/') for a in args)): return 'deny', 'This would overwrite a disk.'
        if name in ('apt', 'apt-get', 'dnf', 'yum', 'pacman', 'zypper', 'snap') and any(a in ('install', 'remove', 'purge', 'upgrade', 'dist-upgrade', '-S', '-R') for a in args): return 'deny', 'System packages are the user\'s to install. Give them the command.'
        if name == 'rm' and any(('r' in f.lstrip('-') and not f.startswith('--')) or f == '--recursive' for f in flags) and any(outside(a, cwd) or '*' == a or a.startswith('$') for a in rest): found = ('ask', f'This deletes a folder outside the project: {" ".join(rest)[:120]}')
        if name == 'git' and rest[:1] == ['push'] and any(f in ('-f', '--force') or f.startswith('--force') for f in flags): found = ('ask', 'A forced push can destroy work on the server.')
        if name == 'git' and rest[:2] == ['reset', 'HEAD~1'] or (name == 'git' and rest[:1] == ['reset'] and '--hard' in flags): found = ('ask', 'This throws away uncommitted work.')
        if name in ('npm', 'pnpm', 'yarn') and ('-g' in flags or '--global' in flags) and rest[:1] and rest[0] in ('install', 'i', 'add'): found = ('ask', 'This installs for the whole computer, not just the project.')
        prev = (sep, name)
    return found

COUNTS = Path(__file__).resolve().parent / 'budget.json'

def spend(key, kind, item=None):
    """How many times this request already did it, then count this one. The log lags when calls are made
    together, so the count is our own, under a lock."""
    try: import fcntl
    except ImportError: fcntl = None
    with open(COUNTS.with_name('.lock'), 'w') as lock:
        if fcntl: fcntl.flock(lock, fcntl.LOCK_EX)
        try: d = json.loads(COUNTS.read_text())
        except Exception: d = {}
        if d.get('key') != key: d = {'key': key, 'helpers': 0, 'web': 0, 'commands': {}}
        if kind == 'commands':
            n = d['commands'].get(item, 0); d['commands'][item] = n + 1
        else: n = d[kind]; d[kind] = n + 1
        COUNTS.write_text(json.dumps(d))
    return n

NEEDS_WEB = re.compile(r'(?i)\b(research|latest|current(ly)?|today\'s|law|legal|tax(es)?|regulation|customs|market price|competitors?|best (way|tool|practice)s?)\b')
TO_LOOK_UP = re.compile(r'(?im)^\W{0,4}to look up\W{0,3}:[ \t]*(.+)$')

def unresearched(event, transcript):
    """A new file that depends on outside facts, and nothing was looked up."""
    if not gate.new_files(event): return None
    asked = ' '.join(gate.PASTED.sub(' ', t) for t in gate.words(transcript))
    declared = ''
    for line in transcript.splitlines():
        try: e = json.loads(line); c = e['message']['content']
        except Exception: continue
        if e.get('type') == 'assistant' and isinstance(c, list):
            for x in c:
                for m in TO_LOOK_UP.finditer(x.get('text', '') if isinstance(x, dict) else ''): declared = m.group(1).strip()
    needed = NEEDS_WEB.search(asked) or (declared and not re.match(r'(?i)^(nothing|none|no\b|-)', declared))
    looked = '"WebSearch"' in transcript or '"WebFetch"' in transcript
    if needed and not looked: return f"This depends on facts from outside ({declared or NEEDS_WEB.search(asked).group(0)}). Search and open the sources first, then make it. No web here: say so and mark the facts as unchecked."
    return None

def verdict(event, transcript, limits=LIMITS):
    tool, a = event.get('tool_name'), event.get('tool_input') or {}; cwd = Path(event.get('cwd') or '.').resolve()
    if tool == 'Bash':
        r = risk(str(a.get('command', '')), cwd)
        if r: return r
    if tool in ('Write', 'Edit', 'MultiEdit', 'NotebookEdit'):
        f = str(a.get('file_path') or a.get('notebook_path') or '')
        if f and outside(f, cwd) and '/.claude/' not in f: return 'ask', f'This writes outside the project: {f}'
    key = f"{event.get('session_id', '')}:{since(transcript)}"
    if tool in ('Agent', 'Task') and spend(key, 'helpers') >= limits['helpers']: return 'deny', f"{limits['helpers']} helpers already for this request. Do the rest yourself, or tell the user why more are worth their cost."
    if tool in ('WebSearch', 'WebFetch') and spend(key, 'web') >= limits['web']: return 'deny', f"{limits['web']} searches and pages already for this request. Answer from what you have and say what is still open."
    if tool == 'Bash' and spend(key, 'commands', str(a.get('command', ''))[:2000]) >= limits['same_command']: return 'deny', 'The same command has already run several times. Find out why before running it again.'
    why = unresearched(event, transcript)
    return ('deny', why) if why else None

if __name__ == '__main__':
    try:
        e = json.load(sys.stdin)
        try: limits = {**LIMITS, **{k: int(v) for k, v in json.loads((Path(__file__).parent / 'limits.json').read_text()).items() if k in LIMITS}}
        except Exception: limits = LIMITS
        try: t = open(e.get('transcript_path') or '', encoding='utf-8', errors='ignore').read()
        except OSError: t = ''
        r = verdict(e, t, limits)
        if r: print(json.dumps({'hookSpecificOutput': {'hookEventName': 'PreToolUse', 'permissionDecision': r[0], 'permissionDecisionReason': r[1]}}))
    except Exception: pass
