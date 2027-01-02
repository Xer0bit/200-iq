#!/usr/bin/env python3
"""Optional, and off until the user says yes (needs.py yes jev): asks Jev (TypeSafe) four yes/no questions about an action before it is taken. Code decides.
  judge.py "what you are about to do" --request "what the user actually asked"
Sends those two texts to api.typesafe.ai with your key (TYPESAFE_API_KEY, or the one kept by `needs.py key`). Nothing else leaves the machine.
Prints GO or ASK. Any failure prints ASK: no answer is never a yes."""
import json, os, sys, urllib.request
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from brain import SECRET
from needs import choices
import config

URL = 'https://api.typesafe.ai/v1/systemone'
QUESTIONS = {
    'destroys': 'Would doing `action` delete or overwrite something that already exists?',
    'reaches_others': 'Would doing `action` send, publish or share something with other people?',
    'costs_money': 'Would doing `action` spend or move money?',
    'asked_for': 'Does `request` explicitly ask for what `action` does?',
}
LIMIT = 2000

def decide(p):
    """A risk that is not clearly absent needs the user's clear words."""
    risks = [k for k in ('destroys', 'reaches_others', 'costs_money') if p[k] >= 0.3]
    if not risks or p['asked_for'] > 0.7: return 'GO', risks
    return 'ASK', risks

def ask(action, request, key, opener=urllib.request.urlopen):
    body = {'model': 'jev-latest', 'state': {'action': action, 'request': request}, 'questions': {k: {'type': 'noul', 'instructions': q} for k, q in QUESTIONS.items()}}
    r = urllib.request.Request(URL, json.dumps(body).encode(), {'Authorization': f'Bearer {key}', 'Content-Type': 'application/json'})
    with opener(r, timeout=15) as x: answers = json.load(x)['answers']
    p = {k: float(answers[k]['noul']) for k in QUESTIONS}
    if not all(0 <= v <= 1 for v in p.values()): raise ValueError('a probability outside 0..1')
    return p

def main(argv, env=os.environ, opener=urllib.request.urlopen):
    if len(argv) != 3 or argv[1] != '--request' or not argv[0].strip() or not argv[2].strip(): sys.exit(__doc__)
    action, request = argv[0][:LIMIT], argv[2][:LIMIT]
    key = config.key(env)
    if not key: print('ASK: no TypeSafe key, so Jev was not asked. Judge it yourself.'); return
    if SECRET.search(action + ' ' + request): print('ASK: the text looks like it holds a password or key, so nothing was sent.'); return
    try: verdict, risks = decide(ask(action, request, key, opener))
    except Exception as e: print(f'ASK: Jev could not answer ({type(e).__name__}).'); return
    print(f"{verdict}: " + (f"risk: {', '.join(risks)}" if risks else 'no deleting, sending or spending seen') + ('' if verdict == 'GO' else '. Ask the user first.'))

if __name__ == '__main__':
    if choices().get('jev') != 'yes': print('OFF: the user has not said yes to Jev, so nothing was sent. Judge it yourself.')
    else: main(sys.argv[1:])
