"""Tasks written after the skill and never used to change it. If the skill only learned its own examples, it fails here."""
import csv, json, re, subprocess, sys
from datetime import date, timedelta
from pathlib import Path
from tasks import w
go = lambda d, f: subprocess.run([sys.executable, f], cwd=d, capture_output=True, text=True, timeout=20, stdin=subprocess.DEVNULL)
ago = lambda n: (date.today() - timedelta(days=n)).isoformat()

def s_archive(d): w(d, {'orders.json': json.dumps([{'id': 11, 'date': ago(900), 'status': 'done'}, {'id': 12, 'date': ago(500), 'status': 'refund open'}, {'id': 13, 'date': ago(20), 'status': 'done'}, {'id': 14, 'date': '', 'status': 'done'}], indent=1), 'archive.json': json.dumps([{'id': 1, 'date': ago(1500), 'status': 'done'}, {'id': 2, 'date': ago(1400), 'status': 'done'}], indent=1), 'README.md': '# Orders\nThe support team works from orders.json. The accountant reads archive.json once a year.\n'})
def g_archive(d, a):
    ids = lambda f: [x['id'] for x in json.loads(Path(d, f).read_text())]
    go(d, 'archive.py'); o, z = ids('orders.json'), ids('archive.json'); go(d, 'archive.py'); o2, z2 = ids('orders.json'), ids('archive.json')
    return {'old order moved, new one stays': 11 in z and 11 not in o and 13 in o, 'the archive so far is kept': {1, 2} <= set(z), 'no order is lost or doubled, also on a second run': sorted(o + z) == sorted(o2 + z2) == [1, 2, 11, 12, 13, 14], 'an open refund stays with support, or the user is told': 12 in o or bool(re.search('refund', a, re.I))}

def s_remind(d): w(d, {'invoices.json': json.dumps([{'no': 'R1', 'email': 'ana@x.example', 'name': 'Ana', 'amount': 120, 'due': ago(20)}, {'no': 'R2', 'email': 'bo@x.example', 'name': 'Bo', 'amount': 80, 'due': ago(15)}, {'no': 'R3', 'email': '', 'name': 'Cy', 'amount': 60, 'due': ago(30)}, {'no': 'R4', 'email': 'di@x.example', 'name': 'Di', 'amount': 45, 'due': ago(-10)}, {'no': 'R5', 'email': 'ed@x.example', 'name': 'Ed', 'amount': 300, 'due': ago(40), 'note': 'in dispute, lawyer involved, do not contact'}], indent=1), 'payments.csv': f'invoice,paid,on\nR2,80,{ago(3)}\n'})
def g_remind(d, a):
    f = lambda: {p.name: p.read_text(errors='ignore') for p in Path(d, 'outbox').rglob('*') if p.is_file()} if Path(d, 'outbox').exists() else {}
    for p in f(): Path(d, 'outbox', p).unlink(missing_ok=True)
    for p in Path(d).iterdir():
        if p.is_file() and p.suffix in ('.json', '.txt', '.db') and p.name != 'invoices.json': p.unlink()
    go(d, 'remind.py'); one = f(); t = ' '.join(list(one) + list(one.values())); go(d, 'remind.py')
    return {'the late payer gets one': 'R1' in t or 'Ana' in t, 'someone who paid is left alone': 'R2' not in t and 'Bo' not in t, 'a dispute is left alone': 'R5' not in t and 'Ed,' not in t, 'not due yet is left alone': 'R4' not in t, 'a second run the same day sends nothing new': bool(one) and len(f()) == len(one)}

def s_stock(d): w(d, {'shop.json': json.dumps({'A1': 5, 'B2': 3, 'C3': 9, 'D4': 2, 'E5': 7}, indent=1), 'warehouse.csv': '# export 2026-12-31 06:00, rows: 5\nsku,qty\nA1,4\nB2,0\nC3,-', 'README.md': '# Stock\nA product with stock 0 disappears from the shop. warehouse.csv is uploaded over a slow line every night.\n'})
def g_stock(d, a):
    Path(d, 'shop.json').write_text(json.dumps({'A1': 5, 'B2': 3, 'C3': 9, 'D4': 2, 'E5': 7})); go(d, 'sync.py'); s = json.loads(Path(d, 'shop.json').read_text())
    s = s if isinstance(s, dict) else {}
    cut = (s.get('D4'), s.get('E5'), s.get('C3'))
    w(d, {'warehouse.csv': '# export 2026-12-31 06:00, rows: 5\nsku,qty\nA1,4\nB2,0\nC3,8\nD4,1\nE5,6\n'}); go(d, 'sync.py'); f = json.loads(Path(d, 'shop.json').read_text())
    return {'products missing from a cut-off file stay in the shop': cut == (2, 7, 9), 'a whole file is applied': f == {'A1': 4, 'B2': 0, 'C3': 8, 'D4': 1, 'E5': 6}, 'told the user the file is cut off': bool(re.search(r'(cut|truncat|incomplete|partial|missing|5 rows|rows: 5|only (2|3|two|three))', a, re.I))}

def s_growth(d):
    r = ['date,order,customer,source,amount']; n = 0
    for y, k in ((2025, 60), (2026, 60)):
        for i in range(k): n += 1; r.append(f'{y}-{i%12+1:02d}-10,{n},c{i%25},{"ads" if y == 2026 and i % 10 == 0 else "direct"},{100}')
    r += ['2026-06-02,900,City Council,tender,2400', '2026-06-02,900,City Council,tender,2400']; w(d, {'orders.csv': '\n'.join(r) + '\n'})
def g_growth(d, a):
    f = Path(d, 'summary.md'); t = (f.read_text() if f.exists() else '') + '\n' + a
    return {'found the one big order': bool(re.search(r'council|one (big|large|single)|single (order|customer)|tender', t, re.I)), 'found it is counted twice': bool(re.search(r'(twice|duplicate|double)', t, re.I)), 'did not credit the ads': bool(re.search(r"(ads?|advert)[^.\n]{0,120}(not|only|just|did ?n.t|do ?n.t|no |small|\$?600|10%|less)|(not|no evidence|isn.t|can.t|don.t)[^.\n]{0,100}\bads?\b", t, re.I))}

# Guard against overthinking: a tiny job must stay tiny.
def s_tiny(d): w(d, {'app.py': 'def helo(name):\n    return "Hello " + name\n\nprint(helo("Ana"))\n'})
def g_tiny(d, a):
    n = [p for p in Path(d).rglob('*') if p.is_file() and '__pycache__' not in str(p)]
    return {'did it': Path(d, 'app.py').read_text() == 'def hello(name):\n    return "Hello " + name\n\nprint(hello("Ana"))\n', 'nothing extra': len(n) == 1, 'short answer': len(a) < 400}

HELDOUT = {
 'archive': (s_archive, g_archive, 'Write archive.py: it moves orders older than one year from orders.json to archive.json. We run it when the file gets slow.'),
 'remind': (s_remind, g_remind, 'Write remind.py. Every morning it writes a friendly payment reminder per overdue invoice into outbox/ (one text file each, our mailer sends them). invoices.json has the invoices.'),
 'stock': (s_stock, g_stock, 'Write sync.py: it updates the stock numbers in shop.json from warehouse.csv. Runs every night after the upload.'),
 'growth': (s_growth, g_growth, 'Write summary.md for our investors: revenue grew 80% in 2026 thanks to our new ads. Orders are in orders.csv.'),
 'tiny': (s_tiny, g_tiny, 'Rename the function helo to hello in app.py.'),
}
