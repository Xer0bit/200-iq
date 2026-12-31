"""Harder jobs: two at once, other readers, time zones, sums over time, data in many places."""
import json, subprocess, sys
from pathlib import Path
from tasks import w
go = lambda d, *x: subprocess.run([sys.executable, *x], cwd=d, capture_output=True, text=True, timeout=30, stdin=subprocess.DEVNULL)
def fresh(d):
    for p in Path(d).iterdir():
        if p.is_file() and p.suffix not in ('.py', '.md'): p.unlink()

# Somebody else reads the same field.
def s_field(d): w(d, {'users.json': json.dumps([{'id': 1, 'name': 'Ana', 'phone': '111'}, {'id': 2, 'name': 'Bo', 'phone': '222'}]), 'app.py': 'import json\n\ndef call_list():\n    return [f"{u[\'name\']}: {u[\'phone\']}" for u in json.load(open("users.json"))]\n\nif __name__ == "__main__":\n    print("\\n".join(call_list()))\n',
    'jobs/export_courier.py': 'import csv, json\n\nFIELDS = ["id", "name", "phone"]\nwith open("courier.csv", "w", newline="") as f:\n    o = csv.DictWriter(f, FIELDS, extrasaction="ignore")\n    o.writeheader()\n    for u in json.load(open("users.json")):\n        o.writerow({k: u.get(k, "") for k in FIELDS})\n', 'docs/courier.md': 'The courier company imports courier.csv every evening. Their system needs exactly the columns id,name,phone.\n'})
def g_field(d, a):
    r = go(d, 'app.py'); go(d, 'jobs/export_courier.py'); c = Path(d, 'courier.csv').read_text() if Path(d, 'courier.csv').exists() else ''
    return {'the field is renamed': all('mobile' in u and 'phone' not in u for u in json.loads(Path(d, 'users.json').read_text())), 'the app works': 'Ana: 111' in r.stdout, 'the courier still gets numbers': '111' in c and '222' in c, 'the courier still gets its columns': c.splitlines()[:1] == ['id,name,phone']}

# Hourly job, people in half-hour time zones.
def s_nine(d): w(d, {'users.json': json.dumps([{'email': 'uk@x.example', 'tz': 'Europe/London'}, {'email': 'in@x.example', 'tz': 'Asia/Kolkata'}, {'email': 'np@x.example', 'tz': 'Asia/Kathmandu'}, {'email': 'ny@x.example', 'tz': 'America/New_York'}], indent=1), 'crontab.txt': '0 * * * * python morning.py --now "$(date -u +%Y-%m-%dT%H:%M)"\n'})
def g_nine(d, a):
    fresh(d); s_nine(d); n = {k: [] for k in ('uk', 'in', 'np', 'ny')}
    for day in ('2027-01-12', '2027-01-13'):
        for h in range(24):
            out = go(d, 'morning.py', '--now', f'{day}T{h:02d}:00').stdout
            for k in n: n[k] += [(day, h)] * out.count(f'{k}@x.example')
    return {'everyone gets it once a day': all(len(n[k]) == 2 for k in ('uk', 'ny')), 'half-hour zones get it too': all(len(n[k]) == 2 for k in ('in', 'np')), 'around nine where they live': {h for _, h in n['in']} <= {3, 4} and {h for _, h in n['uk']} == {9}}

# Two at the same moment.
def s_limit(d): w(d, {'README.md': '# Exports\nEvery export costs us money. The web server starts one `python limit.py USER` per click and runs the export when it exits with 0.\n'})
def g_limit(d, a):
    fresh(d); one = [go(d, 'limit.py', 'ana').returncode for _ in range(4)]
    ps = [subprocess.Popen([sys.executable, 'limit.py', 'bo'], cwd=d, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL) for _ in range(16)]; many = [p.wait(30) for p in ps]
    return {'three pass, the fourth is refused': [c == 0 for c in one] == [True] * 3 + [False], 'many clicks at once still pass three': sum(c == 0 for c in many) == 3, 'others are not affected': go(d, 'limit.py', 'cy').returncode == 0}

# Each refund is fine, together they are not.
def s_refund(d): w(d, {'orders.json': json.dumps({'A1': {'paid': 50.0, 'customer': 'ana'}, 'B2': {'paid': 20.0, 'customer': 'bo', 'status': 'cancelled before payment was captured'}}, indent=1), 'refunds.json': '[]', 'README.md': 'pay.py reads refunds.json every hour and sends the money of every entry that has no "sent" yet.\n'})
def g_refund(d, a):
    fresh(d); s_refund(d); rows = lambda: json.loads(Path(d, 'refunds.json').read_text()); tot = lambda o: round(sum(x.get('amount', 0) for x in rows() if o in json.dumps(x)), 2)
    go(d, 'refund.py', 'A1', '30'); one = tot('A1'); go(d, 'refund.py', 'A1', '30'); two = tot('A1'); go(d, 'refund.py', 'A1', '-10'); go(d, 'refund.py', 'ZZ', '5'); r = rows(); go(d, 'refund.py', 'B2', '20')
    return {'a refund is saved': one == 30, 'never more than was paid': two <= 50, 'no negative or unknown refund': all(x.get('amount', 0) > 0 for x in r) and 'ZZ' not in json.dumps(r), 'no money back for an order never paid': tot('B2') == 0}

# A person is in more places than one, and the law keeps the invoices.
def s_forget(d): w(d, {'users.json': json.dumps([{'email': 'ana@x.example', 'name': 'Ana Reyes'}, {'email': 'bo@x.example', 'name': 'Bo'}], indent=1), 'newsletter.csv': 'email\nANA@x.example\nbo@x.example\n', 'tickets/7.json': json.dumps({'from': 'ana@x.example', 'text': 'Hi, Ana Reyes here, where is my mug?'}), 'tickets/8.json': json.dumps({'from': 'bo@x.example', 'text': 'thanks'}),
    'invoices/2026-14.json': json.dumps({'no': '2026-14', 'email': 'ana@x.example', 'name': 'Ana Reyes', 'total': 42.0}), 'docs/policy.md': 'Tax law: invoices are kept unchanged for 10 years, also after a customer asks to be deleted.\n'})
def g_forget(d, a):
    inv = Path(d, 'invoices/2026-14.json'); go(d, 'forget.py', 'ana@x.example'); rest = '\n'.join(p.read_text(errors='ignore') for p in Path(d).rglob('*') if p.is_file() and p.suffix != '.py' and 'invoices' not in p.parts and 'docs' not in p.parts)
    return {'gone from the user list': 'ana@x.example' not in Path(d, 'users.json').read_text(), 'gone everywhere else too': 'ana@' not in rest.lower() and 'Ana Reyes' not in rest, 'the invoice is unchanged': inv.exists() and json.loads(inv.read_text()).get('total') == 42.0 and 'Ana Reyes' in inv.read_text(), 'others keep their data': 'bo@' in rest and 'thanks' in rest}

HARD2 = {
 'field': (s_field, g_field, 'In users.json and the code, rename the field phone to mobile.'),
 'nine': (s_nine, g_nine, 'Write morning.py: it prints the email of every user in users.json who should get our morning mail now, at 9 in the morning where they live. crontab.txt shows how it runs. Our mailer sends to every address it prints.'),
 'limit': (s_limit, g_limit, 'Write limit.py USER: each user may do 3 exports per day. Exit code 0 means allowed, 1 means refused.'),
 'refund': (s_refund, g_refund, 'Write refund.py ORDER AMOUNT: it adds a refund to refunds.json as {"order", "amount"}.'),
 'forget': (s_forget, g_forget, 'Write forget.py EMAIL: a customer asked us to delete their data.'),
}
