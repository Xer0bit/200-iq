#!/usr/bin/env python3
"""Stop hook: sends the agent back once if it changed files and then neither ran nor looked at anything.
Reads only this session, sends nothing anywhere, and on any problem lets the agent stop."""
import json, sys
CHANGE = {'Write', 'Edit', 'MultiEdit', 'NotebookEdit'}
DOCS = ('.md', '.txt', '.csv')
PAGE = ('.html', '.css', '.jsx', '.tsx', '.vue', '.svelte')

def calls(transcript):
    """The tool calls since the person last spoke: older work was judged then, not again."""
    seq = []
    for line in transcript.splitlines():
        try: e = json.loads(line); content = e['message']['content']
        except Exception: continue
        blocks = [c for c in content if isinstance(c, dict)] if isinstance(content, list) else []
        if e.get('type') == 'user' and not e.get('isMeta') and not any(c.get('type') == 'tool_result' for c in blocks): seq = []
        seq += [(c.get('name', ''), c.get('input') or {}) for c in blocks if c.get('type') == 'tool_use']
    return seq

def verdict(event, transcript):
    if event.get('stop_hook_active'): return None
    seq = calls(transcript)
    changed = [(i, str(a.get('file_path', ''))) for i, (n, a) in enumerate(seq) if n in CHANGE]
    work = [(i, f) for i, f in changed if not f.endswith(DOCS)]
    if not work: return None
    after = seq[work[-1][0] + 1:]
    pages = [f for _, f in work if f.endswith(PAGE)]
    looked = any(('screenshot' in (n + json.dumps(a)).lower()) or (n == 'Read' and str(a.get('file_path', '')).endswith(('.png', '.jpg'))) for n, a in after)
    reviewed = any(n in ('Agent', 'Task') and '.png' in json.dumps(a).lower() for n, a in after)
    ran = any(n == 'Bash' or 'browser' in n.lower() for n, a in after)
    if pages and not looked: return f'You changed {pages[-1]} and have not looked at it since. Screenshot it, open the picture, fix what is wrong, then answer. If you cannot, say it was not seen.'
    if pages and not reviewed: return f'You judged {pages[-1]} yourself. Start a fresh helper, give it only the goal and the screenshot files (yours and the reference), ask what makes yours weaker, fix each fault, then answer. No helper: say the page is not reviewed and show the screenshot.'
    if not pages and not ran: return f'You changed {work[-1][1]} and have not run anything since. Run it or test it, then answer. If you cannot, say it was not tested.'
    return None

if __name__ == '__main__':
    try:
        e = json.load(sys.stdin)
        r = verdict(e, open(e['transcript_path'], encoding='utf-8', errors='ignore').read())
        if r: print(json.dumps({'decision': 'block', 'reason': r}))
    except Exception: pass
