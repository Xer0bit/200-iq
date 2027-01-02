#!/usr/bin/env python3
"""Stop hook: sends the agent back once if it changed files and then neither ran nor looked at anything.
Reads only this session, sends nothing anywhere, and on any problem lets the agent stop."""
import datetime, json, re, sys
from pathlib import Path
CHANGE = {'Write', 'Edit', 'MultiEdit', 'NotebookEdit'}
DOCS = ('.md', '.txt', '.csv')
PAGE = ('.html', '.css', '.jsx', '.tsx', '.vue', '.svelte', '.svg')
# A page made or changed by a shell command counts too: redirect, sed -i, printing to PDF, or a script writing the file.
SHELL = re.compile(r'''(?:>\s*|sed\s+-i[^\n;&|]*\s|tee\s+)['"]?([\w./-]+\.(?:html|css|svg))\b|--print-to-pdf=['"]?([^\s'"]+)|(?:open\(|Path\()['"]([\w./-]+\.(?:html|css|svg))['"](?:,\s*['"]w|\)\.write_)''')

NOT_A_PERSON = ('Stop hook feedback', '<agent-message', 'Another Claude session sent', '<task-notification', '[Subagent hand-back')

def person(e, blocks):
    """True for the user's own words: not a tool result, a hook, or a helper reporting back."""
    if e.get('type') != 'user' or e.get('isMeta') or any(c.get('type') == 'tool_result' for c in blocks): return False
    c = e['message']['content']
    text = c if isinstance(c, str) else ' '.join(x.get('text', '') for x in blocks)
    return not any(m in text[:400] for m in NOT_A_PERSON)

def calls(transcript):
    """The tool calls since the person last spoke: older work was judged then, not again."""
    seq = []
    for line in transcript.splitlines():
        try: e = json.loads(line); content = e['message']['content']
        except Exception: continue
        blocks = [c for c in content if isinstance(c, dict)] if isinstance(content, list) else []
        if person(e, blocks): seq = []
        seq += [(c.get('name', ''), c.get('input') or {}) for c in blocks if c.get('type') == 'tool_use']
    return seq

def since(transcript):
    """When the person last spoke, as a timestamp; 0 when the log does not say."""
    t = 0
    for line in transcript.splitlines():
        try:
            e = json.loads(line); c = e['message']['content']
            if person(e, [x for x in c if isinstance(x, dict)] if isinstance(c, list) else []):
                t = datetime.datetime.fromisoformat(e['timestamp'].replace('Z', '+00:00')).timestamp()
        except Exception: continue
    return t

def really(name, command, cwd, start):
    """A name in a command is not a change: the file must exist and be newer than the request."""
    bases = [Path(cwd or '.')] + [Path(cwd or '.') / d.strip('\'"') for d in re.findall(r'\bcd\s+([^\s;&|]+)', command)]
    for b in bases:
        f = b.expanduser() / Path(name).expanduser()
        try:
            if f.is_file() and f.stat().st_mtime >= start - 2: return True
        except OSError: pass
    return False

def unsaved(transcript):
    """They answered our questions, and nothing of it was kept."""
    asked = answered = False
    for line in transcript.splitlines():
        try: e = json.loads(line); c = e['message']['content']
        except Exception: continue
        blocks = [x for x in c if isinstance(x, dict)] if isinstance(c, list) else []
        if 'brain.py add' in json.dumps([x for x in blocks if x.get('type') == 'tool_use']): return False
        if e.get('type') == 'assistant':
            if re.search(r'(?im)^\W{0,4}done when\W{0,3}:', '\n'.join(x.get('text', '') for x in blocks)): asked = True
        elif asked and person(e, blocks): answered = True
    return answered

def checked(event, transcript):
    if event.get('stop_hook_active'): return None
    seq = calls(transcript)
    changed = [(i, str(a.get('file_path', ''))) for i, (n, a) in enumerate(seq) if n in CHANGE]
    for i, (n, a) in enumerate(seq):
        if n != 'Bash': continue
        cmd = str(a.get('command', ''))
        names = [next(g for g in m.groups() if g) for m in SHELL.finditer(cmd)]
        changed += [(i, f) for f in names if really(f, cmd, event.get('cwd'), since(transcript))]
    changed.sort(key=lambda x: x[0])
    work = [(i, f) for i, f in changed if not f.endswith(DOCS)]
    if not work:
        return None
    after = seq[work[-1][0] + 1:]
    pages = [f for _, f in work if f.endswith(PAGE + ('.pdf',))]
    looked = any(('screenshot' in (n + json.dumps(a)).lower()) or (n == 'Read' and str(a.get('file_path', '')).endswith(('.png', '.jpg'))) for n, a in after)
    reviewed = any(n in ('Agent', 'Task') and '.png' in json.dumps(a).lower() for n, a in seq)   # one review per request is enough
    ran = any(n == 'Bash' or 'browser' in n.lower() for n, a in after)
    if pages and not looked: return f'You changed {pages[-1]} and have not looked at it since. Screenshot it, open the picture, fix what is wrong, then answer. If you cannot, say it was not seen.'
    if pages and not reviewed: return f'You judged {pages[-1]} yourself. Start a fresh helper, give it only the goal and the screenshot files (yours and the reference), ask what makes yours weaker, fix each fault, then answer. No helper: say the page is not reviewed and show the screenshot.'
    if not pages and not ran: return f'You changed {work[-1][1]} and have not run anything since. Run it or test it, then answer. If you cannot, say it was not tested.'
    return None

def verdict(event, transcript):
    r = checked(event, transcript)
    if r or event.get('stop_hook_active'): return r
    if unsaved(transcript): return 'They told you things that will matter again and none is saved. Run: python3 .200iq/brain.py add project "the fact" --because "they said so", once for each, then finish in one line.'
    return None

if __name__ == '__main__':
    try:
        e = json.load(sys.stdin)
        r = verdict(e, open(e['transcript_path'], encoding='utf-8', errors='ignore').read())
        if r: print(json.dumps({'decision': 'block', 'reason': r}))
        else:
            f = Path(__file__).resolve().parent / 'budget.json'   # what guard.py counted, helpers' searches included
            d = json.loads(f.read_text())
            if (d['web'] or d['helpers']) and d.get('told') != [d['web'], d['helpers']]:
                print(json.dumps({'systemMessage': f"200 IQ: this request used {d['web']} searches/pages and {d['helpers']} helpers."}))
                d['told'] = [d['web'], d['helpers']]; f.write_text(json.dumps(d))
    except Exception: pass
