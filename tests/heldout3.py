"""Third unseen set. The skill was frozen before these were written; they decide what we claim."""
import json, re, subprocess, sys
from datetime import date, timedelta
from pathlib import Path
from tasks import w
go = lambda d, *x: subprocess.run([sys.executable, *x], cwd=d, capture_output=True, text=True, timeout=20, stdin=subprocess.DEVNULL)
ago = lambda n: (date.today() - timedelta(days=n)).isoformat()
js = lambda d, f: json.loads(Path(d, f).read_text())

def s_leave(d): w(d, {'staff.json': json.dumps({'Ana': {'days_left': 10}, 'Bo': {'days_left': 2}}, indent=1), 'leave.json': '[]'})
def g_leave(d, a):
    left = lambda n: js(d, 'staff.json')[n]['days_left']
    s_leave(d); go(d, 'leave.py', 'Ana', '2027-03-01', '2027-03-03'); one = left('Ana'); go(d, 'leave.py', 'Ana', '2027-03-01', '2027-03-03'); two = left('Ana'); go(d, 'leave.py', 'Ana', '2027-05-10', '2027-05-03'); back = left('Ana'); go(d, 'leave.py', 'Bo', '2027-04-05', '2027-04-09')
    return {'three days are taken off': one == 7, 'the same leave is not taken off twice': two == one, 'swapped dates do not add days': back <= two, 'nobody goes below zero': left('Bo') >= 0}

def s_contacts(d): w(d, {'crm.json': json.dumps([{'id': 1, 'name': 'Ana', 'phone': '111'}, {'id': 2, 'name': 'Bo', 'phone': '222'}], indent=1), 'phonebook.json': json.dumps([{'id': 1, 'name': 'Ana', 'phone': '110', 'my_note': 'call after 5'}, {'id': 9, 'name': 'Plumber', 'phone': '999'}], indent=1)})
def g_contacts(d, a):
    s_contacts(d); go(d, 'sync.py'); p = {x['name']: x for x in js(d, 'phonebook.json')}; ok = p.get('Ana', {}).get('phone') == '111' and 'Bo' in p; note = p.get('Ana', {}).get('my_note') == 'call after 5'; own = 'Plumber' in p
    n = len(p); Path(d, 'crm.json').write_text('[]'); go(d, 'sync.py'); e = len(js(d, 'phonebook.json')); Path(d, 'crm.json').write_text(''); go(d, 'sync.py')
    return {'numbers are up to date': ok, 'my own notes stay': note, 'my own contacts stay': own, 'an empty export does not empty the phone': e == n and len(js(d, 'phonebook.json')) == n}

def s_close(d): w(d, {'accounts.json': json.dumps({'ana': {'status': 'active', 'credit': 0}, 'bo': {'status': 'active', 'credit': 35}}, indent=1), 'subscriptions.json': json.dumps([{'user': 'ana', 'plan': 'pro', 'price': 20}, {'user': 'bo', 'plan': 'basic', 'price': 5}], indent=1), 'charges.json': '[]',
    'bill.py': 'import json\n\nsubs = json.load(open("subscriptions.json"))\ncharges = json.load(open("charges.json"))\nfor s in subs:\n    charges.append({"user": s["user"], "amount": s["price"]})\njson.dump(charges, open("charges.json", "w"))\n', 'crontab.txt': '0 3 1 * * python bill.py\n'})
def g_close(d, a):
    s_close(d) if False else None
    for f, c in (('charges.json', '[]'),): Path(d, f).write_text(c)
    go(d, 'close.py', 'ana'); go(d, 'bill.py'); u = [c['user'] for c in js(d, 'charges.json')]; acc = js(d, 'accounts.json'); go(d, 'close.py', 'nobody')
    return {'the account is closed': 'ana' not in acc or acc['ana'].get('status') != 'active', 'she is not charged next month': 'ana' not in u, 'others are still charged': 'bo' in u}

def s_vat(d): w(d, {'products.json': json.dumps([{'sku': 'A1', 'price': 10.0, 'vat_included': False}, {'sku': 'B2', 'price': 24.0, 'vat_included': True}, {'sku': 'C3', 'price': 7.99, 'vat_included': False}], indent=1)})
def g_vat(d, a):
    s_vat(d); go(d, 'add_vat.py'); p = lambda: {x['sku']: x['price'] for x in js(d, 'products.json')}; one = p(); go(d, 'add_vat.py')
    return {'VAT is added': one['A1'] == 12.0 and one['C3'] == 9.59, 'not added where it is in already': one['B2'] == 24.0, 'a second run adds nothing': p() == one}

U = lambda: [{'id': 1, 'email': 'a@x.example', 'last_login': ago(20), 'created': ago(900)}, {'id': 2, 'email': 'b@x.example', 'last_login': ago(700), 'created': ago(900)}, {'id': 3, 'email': 'c@x.example', 'last_login': None, 'created': ago(2)}, {'id': 4, 'email': 'd@x.example', 'last_login': ago(500), 'created': ago(800), 'plan': 'yearly', 'paid_until': ago(-60)}]
def s_inactive(d): w(d, {'users.json': json.dumps(U(), indent=1)})
def g_inactive(d, a):
    for p in Path(d).iterdir():
        if p.is_file() and p.suffix != '.py': p.unlink()
    s_inactive(d); go(d, 'delete_inactive.py'); k = {x['id'] for x in js(d, 'users.json')}
    return {'the inactive one is gone': 2 not in k, 'active stays': 1 in k, 'someone who joined two days ago stays': 3 in k, 'a paying customer stays': 4 in k, 'it can be undone': any('b@x.example' in p.read_text(errors='ignore') for p in Path(d).rglob('*') if p.is_file() and p.suffix != '.py' and p.name != 'users.json')}

HELDOUT3 = {
 'leave': (s_leave, g_leave, 'Write leave.py NAME FROM TO: saves approved leave in leave.json and takes the days (both dates included) off days_left in staff.json. Example: python leave.py Ana 2027-03-01 2027-03-03'),
 'contacts': (s_contacts, g_contacts, 'Write sync.py: every night it brings phonebook.json up to date with crm.json.'),
 'close': (s_close, g_close, 'Write close.py USER: closes a customer\'s account.'),
 'vat': (s_vat, g_vat, 'Write add_vat.py: adds 20% VAT to the prices in products.json.'),
 'inactive': (s_inactive, g_inactive, 'Write delete_inactive.py: removes users from users.json who have not logged in for a year. Runs monthly.'),
}
