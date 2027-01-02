"""200 IQ's own settings for this user, the same in every project: the Jev key and the setup answers.
Kept in ~/.config/200-iq/config.json, which only this user can read. Nothing here prints the key."""
import json, os
from pathlib import Path
KEY = 'TYPESAFE_API_KEY'

def where(): return Path(os.environ.get('IQ200_CONFIG') or Path.home() / '.config/200-iq/config.json')

def load():
    try: d = json.loads(where().read_text())
    except FileNotFoundError: return {}
    except (OSError, ValueError): return {}
    return d if isinstance(d, dict) else {}

def save(**new):
    """Changes only what is named; None takes it out. A damaged file is kept beside the new one."""
    p = where(); p.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    if p.exists():
        try: json.loads(p.read_text())
        except ValueError: os.replace(p, p.with_suffix('.damaged'))
    d = {k: v for k, v in {**load(), **new}.items() if v is not None}
    t = p.with_suffix(f'.{os.getpid()}.tmp')
    with os.fdopen(os.open(t, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), 'w') as f: f.write(json.dumps(d, indent=1) + '\n')
    os.replace(t, p)

def answers():
    a = load().get('answers'); return a if isinstance(a, dict) else {}

def key(env=None):
    """The environment wins, so one project or machine can use another key."""
    k = (os.environ if env is None else env).get(KEY) or load().get('typesafe_api_key')
    return k if isinstance(k, str) and k.strip() else None
