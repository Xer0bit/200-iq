#!/usr/bin/env python3
"""What this setup needs from the user, asked once.
  needs.py                    what to ask them now; prints nothing when every answer is known
  needs.py yes|no NAME ...    keeps their answer (NAME: jev, or a tool named in the question)
  needs.py key                the user types their Jev key here, hidden; an agent cannot do it for them
  needs.py key --from-env     moves the key that is already in TYPESAFE_API_KEY into the config
  needs.py key --remove       takes the key out of the config
  needs.py again              forgets the answers, so they are asked again
Answers and key are kept in ~/.config/200-iq/config.json for every project; an answer given in a project wins there.
It installs nothing, sends nothing, and never prints a key."""
import json, os, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import config, tools
CHOICES = HERE / 'choices.json'
KEY = config.KEY
JEV = ('a second opinion (Jev, by TypeSafe) before anything is deleted, sent, published or paid. '
       'It sends the planned action and their request to api.typesafe.ai, and needs their own key (https://docs.typesafe.ai)')
GET_KEY = (f'Jev is wanted, but there is no key, so it is not working yet. Tell the user: get a key at https://docs.typesafe.ai, then run this in their own terminal '
           f'and paste it there (it stays hidden): `python3 "{HERE / "needs.py"}" key`. Never ask for the key in the chat.')
USE = ('Jev is on. Before an action that might delete, send, publish or pay: `python3 .200iq/judge.py "what you will do" --request "what they asked"`. '
       'ASK means ask first. It is a second opinion: GO never replaces their approval rules.')

def choices(path=None):
    try: d = json.loads((path or CHOICES).read_text())
    except Exception: d = {}
    return {**config.answers(), **(d if isinstance(d, dict) else {})}

def names(): return ['jev', *(t[0] for t in tools.TOOLS)]

def choose(answer, which, path=None):
    unknown = [n for n in which if n not in names()]
    if answer not in ('yes', 'no') or not which or unknown: sys.exit(f"needs.py yes|no NAME ... NAME is one of: {', '.join(names())}")
    path = path or CHOICES; new = {n: answer for n in which}; d = {**choices(path), **new}
    t = path.with_suffix('.tmp'); t.write_text(json.dumps(d, indent=1) + '\n'); os.replace(t, path)
    config.save(answers={**config.answers(), **new})

def open_questions(path=None):
    """(name, what it is for, how to get it) for all that is missing and not answered yet."""
    d = choices(path)
    out = [] if 'jev' in d else [('jev', JEV, 'their own key' + (' (already set)' if config.key() else ''))]
    return out + [(n, what, how) for n, what, ok, how in tools.TOOLS if not ok and n not in d]

def message(path=None, env=os.environ):
    out, ask = [], open_questions(path)
    if ask:
        out = ['200 IQ setup is not finished. In your next reply, ask the user these in one short list, each with yes or no, and go on with their work meanwhile:']
        out += [f'- {n}: {what}. Needs: {how}' for n, what, how in ask]
        out.append('Recommend only what their work needs. Keep each answer: `python3 .200iq/needs.py yes|no NAME ...`. Install a tool only after a yes, never with sudo. Do not choose for them.')
    wanted = [(n, how) for n, _, ok, how in tools.TOOLS if not ok and choices(path).get(n) == 'yes']
    if wanted: out.append('They said yes to these, and they are still missing. Install them now: ' + '; '.join(f'{n}: {how}' for n, how in wanted))
    if choices(path).get('jev') == 'yes': out.append(USE if config.key(env) else GET_KEY)
    return '\n'.join(out)

def set_key(a):
    if a == ['--remove']: config.save(typesafe_api_key=None); print('The key is out of the config.'); return
    if a == ['--from-env']: k = os.environ.get(KEY, '')
    elif a: sys.exit('needs.py key [--from-env | --remove]')
    elif not sys.stdin.isatty(): sys.exit('Only the user can type the key, in their own terminal.')
    else:
        import getpass; k = getpass.getpass('Paste your TypeSafe key (it stays hidden): ')
    k = k.strip()
    if not k or len(k) < 12 or any(c.isspace() or c in '=\'"' for c in k): sys.exit('That is not a key. Nothing was saved.')
    config.save(typesafe_api_key=k); print(f'Key saved in {config.where()}. Only you can read that file.')

def main(a):
    if not a: m = message(); print(m) if m else None
    elif a == ['again']: CHOICES.unlink(missing_ok=True); config.save(answers=None); print(message())
    elif a[0] == 'key': set_key(a[1:])
    else: choose(a[0], a[1:]); print('Saved.'); m = message(); print(m) if m else None

if __name__ == '__main__': main(sys.argv[1:])
