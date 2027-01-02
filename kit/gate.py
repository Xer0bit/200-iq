#!/usr/bin/env python3
"""Before the agent creates a new file: has the user seen what "good" means and answered?
Allowed once the agent has written a "Done when:" block and the user replied, or the user said to just do it.
Changing existing files is free. On any problem it allows: a broken check must not stop real work."""
import json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from proof import SHELL, person

CRITERIA = re.compile(r'(?im)^\W{0,4}done when\W{0,3}:')
GO = re.compile(r'(?i)\b(just (do|build|make|write) (it|this)|go ahead|don.?t ask|without asking|no questions)\b')
SAVE = re.compile(r'''\.save\(\s*['"]([\w./-]+\.(?:png|jpe?g|pdf))['"]''')
DRAW = re.compile(r'<(?:path|polygon|polyline|ellipse|circle|rect)\b|ImageDraw\.|clip-path\s*:')
DRAWING_WANTED = re.compile(r'(?i)\b(draw|drawing|sketch|illustrat\w+|cartoon|diagram|chart|graph|icon)s?\b')
PASTED = re.compile(r'(?s)<pasted_content.*?</pasted_content[^>]*>')   # pasted text is material, not their request
PICTURE = ('.html', '.svg', '.py', '.css', '.jsx', '.tsx', '.vue', '.svelte')
REAL = ('This draws things with shapes. A real thing is shown with a real picture: use their photo; else find a free-to-use one (say its page and licence, ask before downloading); '
        'cut it out with rembg or ImageMagick if needed (python3 .200iq/tools.py shows what is here; ask which to install). No picture possible: say so and leave the space out. Never a drawn stand-in.')

def drawn(event, transcript):
    a = event.get('tool_input') or {}
    if event.get('tool_name') == 'Bash':
        text = str(a.get('command', '')); target = text
        writes = bool(SHELL.search(text) or SAVE.search(text))
    else:
        text = str(a.get('content') or a.get('new_string') or ''); target = str(a.get('file_path', ''))
        writes = target.endswith(PICTURE)
    if not writes or len(DRAW.findall(text)) < 4: return False
    return not any(DRAWING_WANTED.search(PASTED.sub(' ', said)) for said in words(transcript))

def words(transcript):
    for line in transcript.splitlines():
        try: e = json.loads(line); c = e['message']['content']
        except Exception: continue
        blocks = [x for x in c if isinstance(x, dict)] if isinstance(c, list) else []
        if person(e, blocks): yield c if isinstance(c, str) else ' '.join(x.get('text', '') for x in blocks)

ASK = ('Nothing new gets made yet. First send the user, as your whole reply, and stop:\n'
       'Done when: <2 to 4 things they can check, including what makes this worth making at all>\n'
       'I know: <facts from their files and words, with their units>\n'
       'I need: <only what they alone know or must choose, each with your recommendation>\n'
       'To look up: <outside facts this depends on, or nothing>\n'
       'If the idea loses money or does not work as asked, say that first. Create the file after they answer.')

def agreed(transcript):
    shown = False
    for line in transcript.splitlines():
        try: e = json.loads(line); c = e['message']['content']
        except Exception: continue
        blocks = [x for x in c if isinstance(x, dict)] if isinstance(c, list) else []
        text = c if isinstance(c, str) else '\n'.join(x.get('text', '') for x in blocks if x.get('type') == 'text')
        if e.get('type') == 'assistant' and CRITERIA.search(text): shown = True
        elif person(e, blocks):
            if shown or GO.search(text): return True
    return False

def new_files(event):
    a = event.get('tool_input') or {}; cwd = Path(event.get('cwd') or '.').resolve()
    if event.get('tool_name') == 'Bash':
        cmd = str(a.get('command', ''))
        names = [next(g for g in m.groups() if g) for m in SHELL.finditer(cmd)] + SAVE.findall(cmd)
    else: names = [a.get('file_path') or a.get('notebook_path') or '']
    out = []
    for n in filter(None, names):
        f = (cwd / Path(n).expanduser()).resolve()
        # only new work inside the project: scratch files, notes the setup keeps and edits are free
        if f.is_relative_to(cwd) and not f.exists() and '.200iq' not in f.parts: out.append(f)
    return out

def verdict(event, transcript):
    if new_files(event) and not agreed(transcript): return ASK
    return REAL if drawn(event, transcript) else None

if __name__ == '__main__':
    try:
        e = json.load(sys.stdin)
        r = verdict(e, open(e['transcript_path'], encoding='utf-8', errors='ignore').read())
        if r: print(json.dumps({'hookSpecificOutput': {'hookEventName': 'PreToolUse', 'permissionDecision': 'deny', 'permissionDecisionReason': r}}))
    except Exception: pass
