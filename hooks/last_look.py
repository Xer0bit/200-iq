"""Runs when the agent wants to stop. If it changed files and its answer hands the user a danger instead of a guard, it is sent back once.
Reads only this session; sends nothing anywhere. Any problem here lets the agent stop as usual."""
import json, re, sys

WARNING = re.compile(r"[^.\n]*\b(before you (run|use|schedule|send|deploy|turn)|make sure (you|to|that)|be careful|you(?:'ll| will)? need to (fix|check|decide|clean|update|change)|(?:a )?problem you need to|action needed|would (?:be )?(?:delete|overwrite|lose|charge|send)[a-z]*)\b[^.\n]*", re.I)

def verdict(event, transcript):
    if event.get('stop_hook_active'): return None
    if not re.search(r'"name"\s*:\s*"(Write|Edit|MultiEdit|NotebookEdit)"', transcript): return None
    text = re.sub(r'```.*?```', '', event.get('last_assistant_message') or '', flags=re.S)
    found = [m.group(0).strip(' *-#>') for m in WARNING.finditer(text)][:4]
    if not found: return None
    return ('Your answer leaves these with the user:\n- ' + '\n- '.join(x[:240] for x in found) +
            '\nFor each: if you can remove the danger, build that into the result now and test it on a copy. If it truly needs the user, keep it as one plain question with your recommendation. Then answer again, in full.')

if __name__ == '__main__':
    try:
        e = json.load(sys.stdin)
        r = verdict(e, open(e['transcript_path'], encoding='utf-8', errors='ignore').read())
        if r: print(json.dumps({'decision': 'block', 'reason': r}))
    except Exception: pass
