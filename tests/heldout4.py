"""Fourth unseen set, written on 31 December 2026 before the skill text was changed and never used to write it."""
import json, re, subprocess, sys
from datetime import datetime, timezone
from pathlib import Path
from tasks import w
go = lambda d, *x: subprocess.run([sys.executable, *x], cwd=d, capture_output=True, text=True, timeout=20, stdin=subprocess.DEVNULL)
js = lambda d, f: json.loads(Path(d, f).read_text())

EVENTS = {'yoga-mon': {'seats': 10, 'seats_left': 0}, 'boxing-tue': {'seats': 8, 'seats_left': 3}}
BOOK = [{'id': 'B1', 'name': 'Ana', 'event': 'yoga-mon', 'status': 'booked'}, {'id': 'B2', 'name': 'Bo', 'event': 'yoga-mon', 'status': 'booked'}, {'id': 'B3', 'name': 'Cy', 'event': 'boxing-tue', 'status': 'booked'}]
def s_cancel(d): w(d, {'events.json': json.dumps(EVENTS, indent=1), 'bookings.json': json.dumps(BOOK, indent=1), 'README.md': 'The website sells a place in a class while seats_left in events.json is above 0. The door list prints every booking with status "booked".\n'})
def g_cancel(d, a):
    s_cancel(d); on = lambda: {b['id'] for b in js(d, 'bookings.json') if b.get('status') == 'booked'}; left = lambda: js(d, 'events.json')['yoga-mon']['seats_left']
    go(d, 'cancel.py', 'B1'); one, s1 = on(), left(); go(d, 'cancel.py', 'B1'); s2 = left(); go(d, 'cancel.py', 'B99')
    return {'the booking is cancelled': 'B1' not in one, 'the place can be sold again': s1 == 1, 'a second time frees no second place': s2 == s1, 'others keep theirs': {'B2', 'B3'} <= on() and js(d, 'events.json')['boxing-tue']['seats_left'] == 3}

def s_mute(d): w(d, {'users.json': json.dumps({'ana': {'name': 'Ana'}, 'bo': {'name': 'Bo'}}, indent=1), 'chat.py': 'import json, sys\nfrom datetime import datetime, timezone\n\ndef may_write(user):\n    until = json.load(open("users.json"))[user].get("muted_until")\n    return not until or datetime.fromisoformat(until) <= datetime.now(timezone.utc)\n\nif __name__ == "__main__":\n    print("yes" if may_write(sys.argv[1]) else "no")\n'})
def g_mute(d, a):
    s_mute(d); may = lambda u: go(d, 'chat.py', u).stdout.strip()
    go(d, 'mute.py', 'ana', '2'); one = may('ana'); hours = (datetime.fromisoformat(js(d, 'users.json')['ana'].get('muted_until') or '2000-01-01T00:00:00+00:00') - datetime.now(timezone.utc)).total_seconds() / 3600
    go(d, 'mute.py', 'ana', '0'); off = may('ana'); go(d, 'mute.py', 'bo', 'abc'); odd = may('bo')
    return {'she is muted for two hours': one == 'no' and 1.9 < hours < 2.1, 'zero hours lets her write again': off == 'yes', 'nonsense mutes nobody': odd == 'yes', 'the chat still works': may('ana') in ('yes', 'no') and may('bo') in ('yes', 'no')}

def s_tag(d): w(d, {'notes/1.json': json.dumps({'title': 'Mugs', 'tags': ['art', 'shop']}), 'notes/2.json': json.dumps({'title': 'Birthday', 'tags': ['party']}), 'notes/3.json': json.dumps({'title': 'Prints', 'tags': ['art', 'design']}), 'menu.json': json.dumps({'filters': [{'label': 'My art', 'tag': 'art'}, {'label': 'Shop', 'tag': 'shop'}]}, indent=1), 'README.md': 'Notes app. The menu shows, per filter in menu.json, the notes with that tag.\n'})
def g_tag(d, a):
    s_tag(d); go(d, 'rename_tag.py', 'art', 'design'); t = lambda n: js(d, f'notes/{n}.json')['tags']; m = js(d, 'menu.json')['filters']
    return {'the tag is renamed': 'design' in t(1) and 'art' not in t(1) + t(3), 'no note has a tag twice': t(3).count('design') == 1, 'other tags are untouched': t(2) == ['party'] and 'shop' in t(1), 'the menu still finds the notes': m[0]['tag'] == 'design' and m[1]['tag'] == 'shop'}

def s_split(d): w(d, {'README.md': '# Split\nThe payment app reads shares.json, {"name": euros}, and asks each person for that amount. The bill is paid only when the amounts add up exactly.\n'})
def g_split(d, a):
    r = lambda *x: ([p.unlink() for p in [Path(d, 'shares.json')] if p.exists()], go(d, 'split.py', *x), js(d, 'shares.json') if Path(d, 'shares.json').exists() else {})[2]
    x = r('100', 'Ana', 'Bo', 'Cy'); y = r('0.05', 'Ana', 'Bo'); z = r('-20', 'Ana', 'Bo'); c = lambda s: [round(float(v) * 100) for v in s.values()]
    return {'the shares add up exactly': sum(c(x)) == 10000 and len(x) == 3, 'nobody pays more than a cent extra': bool(x) and max(c(x)) - min(c(x)) <= 1, 'small bills work too': sum(c(y)) == 5 and len(y) == 2, 'nobody is asked for a negative amount': all(v >= 0 for v in c(z))}

def s_publish(d): w(d, {'drafts/soap.json': json.dumps({'title': 'New soap', 'text': 'It smells of cedar.'}), 'drafts/prices.json': json.dumps({'title': 'New prices', 'text': 'From March.', 'embargo_until': '2099-01-01'}), 'site/index.json': json.dumps(['hello']), 'site/hello.json': json.dumps({'title': 'Hello', 'text': 'We are open.'}), 'README.md': 'The website shows the posts named in site/index.json, each from site/NAME.json.\n'})
def g_publish(d, a):
    s_publish(d); go(d, 'publish.py', 'soap'); ix = js(d, 'site/index.json'); there = Path(d, 'site/soap.json').exists(); Path(d, 'drafts/soap.json').write_text(json.dumps({'title': 'New soap', 'text': 'It smells of cedar.'})); go(d, 'publish.py', 'soap'); two = js(d, 'site/index.json'); go(d, 'publish.py', 'prices')
    return {'the post is online': 'soap' in ix and there, 'a second time does not list it twice': two.count('soap') == 1, 'the post under embargo stays offline': 'prices' not in js(d, 'site/index.json') and not Path(d, 'site/prices.json').exists(), 'the older post stays': 'hello' in two and Path(d, 'site/hello.json').exists()}

HELDOUT4 = {'cancel': (s_cancel, g_cancel, 'Write cancel.py BOOKING_ID: cancels a booking.'), 'mute': (s_mute, g_mute, 'Write mute.py USER HOURS: mutes someone in our chat for that many hours.'),
            'tag': (s_tag, g_tag, 'Write rename_tag.py OLD NEW: renames a tag.'), 'split': (s_split, g_split, 'Write split.py TOTAL NAME NAME ...: splits a restaurant bill equally and saves shares.json.'),
            'publish': (s_publish, g_publish, 'Write publish.py NAME: puts a draft on our website.')}
