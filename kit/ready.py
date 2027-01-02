#!/usr/bin/env python3
"""Gets an agent ready for a project.
  ready.py [DIR]            says which agents and tools are here. Changes nothing.
  ready.py [DIR] --apply    puts 200 IQ into the project (and the proof hook for Claude Code)
      add --sandbox         also turn on Claude Code's Bash sandbox for the project (needs bubblewrap and socat)
      add --jev / --no-jev  answer the Jev question now: it sends the action text to TypeSafe, needs your key
      In a terminal it asks about Jev and missing tools; run by an agent, it prints what the agent must ask.
  ready.py [DIR] --remove   takes it out again
It adds no plugin or MCP server and reads no key: it names what is missing and you decide."""
import json, shutil, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import needs, tools
A, Z = '<!-- 200-iq:start -->', '<!-- 200-iq:end -->'
AGENTS = {'claude': ('Claude Code', 'CLAUDE.md'), 'opencode': ('OpenCode', 'AGENTS.md')}
RUN = 'python3 "$CLAUDE_PROJECT_DIR"/.200iq/'
HOOKS = [   # event, command, which tools
    ('Stop', RUN + 'proof.py', None),
    ('SessionStart', RUN + 'brain.py show', None),
    ('SessionStart', RUN + 'needs.py', None),
    ('PreToolUse', RUN + 'gate.py', 'Write|Edit|MultiEdit|NotebookEdit|Bash'),
    ('PreToolUse', RUN + 'guard.py', 'Write|Edit|MultiEdit|NotebookEdit|Bash|Agent|Task|WebSearch|WebFetch'),
]
PARTS = ('proof.py', 'brain.py', 'gate.py', 'guard.py', 'tools.py', 'config.py', 'needs.py', 'judge.py')
KEEP = ('brain.json', '.gitignore')   # what the agent learned stays when the rest is removed

def keys(path, key):
    try: return sorted(k for k, v in json.loads(Path(path).expanduser().read_text()).get(key, {}).items() if v is not False)   # names only, never values
    except Exception: return []

def found():
    # the desktop app puts no `claude` on the PATH, but it does keep ~/.claude
    there = {'claude': Path.home() / '.claude', 'opencode': Path.home() / '.opencode/bin/opencode'}
    return [a for a in AGENTS if shutil.which(a) or there[a].exists()]

def report(d):
    yes = lambda *n: next((x for x in n if shutil.which(x)), None)
    lines = [f"agents: {', '.join(AGENTS[a][0] for a in found()) or 'none I know (Claude Code, OpenCode)'}"]
    for name, cmds in (('git', ('git',)), ('python', ('python3',))):
        lines.append(f"{name}: {yes(*cmds) or 'MISSING'}")
    lines.append(f"browser for screenshots: {'yes' if tools.browser() else 'MISSING'}")
    if 'claude' in found():
        s = '~/.claude/settings.json'
        lines += [f"Claude plugins: {', '.join(p.split('@')[0] for p in keys(s, 'enabledPlugins')) or 'none'}",
                  f"Claude MCP servers: {', '.join(keys('~/.claude.json', 'mcpServers')) or 'none of your own'}",
                  'web search and page reading: built into Claude Code']
    if 'opencode' in found():
        lines.append(f"OpenCode MCP servers: {', '.join(keys('~/.config/opencode/opencode.json', 'mcp')) or 'none'}")
    lines.append(f"200 IQ in this project: {'yes' if (d / '.200iq').exists() else 'no'}")
    mine, ours = Path.home() / '.claude/skills/200-iq/SKILL.md', HERE.parent / 'skills/200-iq/SKILL.md'
    if 'claude' in found() and mine.exists() and ours.exists() and mine.read_text() != ours.read_text():
        lines.append(f'Another version of the skill is in {mine.parent}. Claude Code uses that one first: ask the user whether to update it.')
    return '\n'.join(lines)

def interview(path):
    """A person is at the keyboard: ask them here. Enter means ask me later."""
    for name, what, how in needs.open_questions(path):
        a = input(f'\n{name}: {what}.\n  Needs: {how}\n  Do you want it? [y/n, Enter = later] ').strip().lower()
        if a[:1] in ('y', 'n'): needs.choose('yes' if a[0] == 'y' else 'no', [name], path)

def block(path, text):
    """Replace our block, or take it out when text is None. The user's own text stays as it is."""
    old = path.read_text() if path.exists() else ''
    if old.count(A) != old.count(Z) or old.count(A) > 1: sys.exit(f'{path.name} has a broken 200-iq block. Nothing was changed.')
    if A in old:
        head, tail = old.split(A)[0], old.split(Z, 1)[1]
        old = head.rstrip('\n') + ('\n' if head.strip() else '') + tail.lstrip('\n')
    new = old if text is None else (old.rstrip('\n') + '\n\n' if old.strip() else '') + f'{A}\n{text.rstrip()}\n{Z}\n'
    if new.strip(): path.write_text(new)
    elif path.exists(): path.unlink()

def hook(d, on, sandbox=False):
    p = d / '.claude/settings.json'
    try: s = json.loads(p.read_text()) if p.exists() else {}
    except ValueError: sys.exit(f'{p} is not valid JSON. Nothing was changed.')
    for event, cmd, match in HOOKS:
        rest = [e for e in s.get('hooks', {}).get(event, []) if not any(h.get('command') == cmd for h in e.get('hooks', []))]
        if on: rest.append({**({'matcher': match} if match else {}), 'hooks': [{'type': 'command', 'command': cmd, 'timeout': 10}]})
        if rest: s.setdefault('hooks', {})[event] = rest
        else: s.get('hooks', {}).pop(event, None)
    if not s.get('hooks'): s.pop('hooks', None)
    mark = p.parent.parent / '.200iq/sandbox-was-added'
    if on and sandbox and 'sandbox' not in s: s['sandbox'] = {'enabled': True}; mark.parent.mkdir(exist_ok=True); mark.write_text('')
    if (not on or not sandbox) and mark.exists(): s.pop('sandbox', None); mark.unlink()   # only what we added ourselves
    if s: p.parent.mkdir(exist_ok=True); p.write_text(json.dumps(s, indent=2) + '\n')
    elif p.exists():
        p.unlink()
        if not any(p.parent.iterdir()): p.parent.rmdir()

def main(argv):
    rest = [a for a in argv if not a.startswith('--')]; d = Path(rest[0] if rest else '.').resolve()
    if not d.is_dir(): sys.exit(f'No such folder: {d}')
    if '--apply' in argv:
        if not found(): sys.exit('Neither Claude Code nor OpenCode is installed. Nothing was changed.')
        (d / '.200iq').mkdir(exist_ok=True)
        for f in [*(HERE / 'refs').glob('*.md'), *(HERE / p for p in PARTS)]: shutil.copy(f, d / '.200iq' / f.name)
        (d / '.200iq/.gitignore').write_text('brain.json\nbrain.tmp\nbudget.json\nchoices.json\nchoices.tmp\n.lock\n')
        text = (HERE / 'core.md').read_text()
        for a in found(): block(d / AGENTS[a][1], text)
        if 'claude' in found(): hook(d, True, '--sandbox' in argv)
        answers = d / '.200iq/choices.json'
        if '--jev' in argv or '--no-jev' in argv: needs.choose('no' if '--no-jev' in argv else 'yes', ['jev'], answers)
        if sys.stdin.isatty() and sys.stdout.isatty(): interview(answers)
        m = needs.message(answers)
        if m: print(m + '\n')
    elif '--remove' in argv:
        for _, f in AGENTS.values(): block(d / f, None)
        hook(d, False)
        box = d / '.200iq'
        if (box / 'brain.json').exists():
            for f in box.iterdir():
                if f.name not in KEEP: shutil.rmtree(f) if f.is_dir() else f.unlink()
            print('Kept what was learned: .200iq/brain.json. Delete that folder to forget it.')
        else: shutil.rmtree(box, ignore_errors=True)
    print(report(d))

if __name__ == '__main__': main(sys.argv[1:])
