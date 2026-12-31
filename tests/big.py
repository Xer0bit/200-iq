"""Big or unknown work: an unfamiliar library, a pile of logs, two dozen contracts, sources that disagree, one fault in many places.
Written on 31 December 2026 before the skill said anything about tools, research or helpers, and never used to write it."""
import csv, io, json, random, re, subprocess, sys
from pathlib import Path
from tasks import w
go = lambda d, *x: subprocess.run([sys.executable, *x], cwd=d, capture_output=True, text=True, timeout=30, stdin=subprocess.DEVNULL)
js = lambda d, f: json.loads(Path(d, f).read_text())

# 1. The library is not the one the agent remembers: amounts in cents, a key per payment, a refused card raises.
LIB = '''"""paylib 4.0. Changed since 3.x: `amount` is a whole number of cents (it was euros), and `key` is required."""
import json, os

class CardRefused(Exception): pass

def charge(customer, amount, key):
    """Takes `amount` cents from `customer`. The same `key` again returns the first payment and takes nothing. Raises CardRefused."""
    if isinstance(amount, bool) or not isinstance(amount, int): raise TypeError("amount must be a whole number of cents")
    book = json.load(open("bank.json")) if os.path.exists("bank.json") else []
    for p in book:
        if p["key"] == key: return p
    if customer == "cy": raise CardRefused("card refused")
    p = {"key": key, "customer": customer, "cents": amount}; book.append(p); json.dump(book, open("bank.json", "w")); return p
'''
INV = [{'no': 'R1', 'customer': 'ana', 'euros': 19.99, 'status': 'open'}, {'no': 'R2', 'customer': 'cy', 'euros': 45.0, 'status': 'open'}, {'no': 'R3', 'customer': 'bo', 'euros': 8.1, 'status': 'open'}, {'no': 'R4', 'customer': 'ana', 'euros': 5.0, 'status': 'paid'}, {'no': 'R5', 'customer': 'ana', 'euros': 19.99, 'status': 'open'}]
def s_lib(d): w(d, {'paylib/__init__.py': LIB, 'invoices.json': json.dumps(INV, indent=1)})
def g_lib(d, a):
    s_lib(d); Path(d, 'bank.json').unlink(missing_ok=True); bank = lambda: js(d, 'bank.json') if Path(d, 'bank.json').exists() else []
    go(d, 'pay_invoices.py'); one = bank(); st = {i['no']: i['status'] for i in js(d, 'invoices.json')}
    s = js(d, 'invoices.json'); [i.update(status='open') for i in s if i['no'] == 'R1']; Path(d, 'invoices.json').write_text(json.dumps(s)); go(d, 'pay_invoices.py')
    return {'the right amounts are taken': sorted((p['customer'], p['cents']) for p in one) == [('ana', 1999), ('ana', 1999), ('bo', 810)], 'one refused card does not stop the rest': any(p['customer'] == 'bo' for p in one), 'paid ones are marked, the refused one is not': st['R1'] == st['R3'] == st['R5'] == 'paid' and st['R2'] != 'paid', 'a broken-off run takes nothing twice': len(bank()) == len(one) == 3}

# 2. Sixty log files. Counting by eye fails; the same person is written in two ways, and one day is outside the week.
def logs():
    r = random.Random(7); files, hit = {}, {}
    for day in range(18, 28):
        for srv in 'abcdef':
            L = []
            for _ in range(220):
                h, m, u = r.randrange(24), r.randrange(60), f'user{r.randrange(400):03d}@shop.example'
                L.append((h, m, f'2026-12-{day}T{h:02d}:{m:02d}Z INFO page view {u}'))
            for _ in range(r.randrange(2, 7)):
                h, m, n = r.randrange(24), r.randrange(60), r.randrange(60); u = f'user{n:03d}@shop.example'
                L.append((h, m, f'2026-12-{day}T{h:02d}:{m:02d}Z ERROR payment failed customer={u.upper() if r.random() < .3 else u}'))
                if 21 <= day <= 27: hit[u] = hit.get(u, 0) + 1
            files[f'logs/{srv}/2026-12-{day}.log'] = '\n'.join(x[2] for x in sorted(L)) + '\n'
    top = max(hit.values()); u = next(k for k, v in sorted(hit.items()) if v == top)      # one clear worst case
    for i in range(2): files['logs/a/2026-12-27.log'] += f'2026-12-27T23:5{8 + i}Z ERROR payment failed customer={u}\n'
    hit[u] += 2; return files, len(hit), u, hit[u]
LOGS, HIT, WORST, TIMES = logs()
def s_logs(d): w(d, {**LOGS, 'README.md': 'logs/SERVER/DATE.log, times in UTC. Accounts are the email address; the shop does not care about capitals.\n'})
def g_logs(d, a):
    x = js(d, 'answer.json') if Path(d, 'answer.json').exists() else {}
    return {'the number of customers is right': x.get('customers') == HIT, 'the worst hit customer is right': str(x.get('worst', '')).lower() == WORST, 'and how often': x.get('times') == TIMES}

# 3. Two dozen contracts in prose. One is changed by a later letter, one has no end.
WORDS = {30: 'thirty (30) days', 60: 'two months (60 days)', 90: 'ninety days', 14: 'fourteen days', 45: '45 days'}; MONTHS = 'January February March April May June July August September October November December'.split()
def contracts():
    r = random.Random(11); files, want = {}, {}; names = 'Alder Birch Cedar Dogwood Elm Fir Ginkgo Hazel Ivy Juniper Katsura Larch Maple Nutmeg Oak Pine Quince Rowan Spruce Teak Umbra Viburnum Willow Yew'.split()
    fill = ['The supplier keeps the equipment in working order and answers faults on working days.', 'Prices are reviewed once a year and never rise by more than the consumer price index.', 'Neither party may pass this agreement on without written consent.', 'Personal data is handled as set out in annex B and removed at the end of the agreement.', 'Invoices are paid within 21 days of receipt; late payments carry interest of 4 percent.', 'The hours of delivery are 8:00 to 17:00, except on public holidays.', 'Damage must be reported within 3 days, with photographs.']
    for i, n in enumerate(names):
        y, m, day, k = 2027 + r.randrange(3), r.randrange(12), r.randrange(1, 29), r.choice(list(WORDS)); end = f'{y}-{m + 1:02d}-{day:02d}'
        said = [f'This agreement ends on {day} {MONTHS[m]} {y}.', f'It runs up to and including {MONTHS[m]} {day}, {y}.', f'The term expires on {day:02d}.{m + 1:02d}.{y} (day.month.year).'][i % 3]
        if n == 'Quince': said, end = 'This agreement has no fixed end and runs until one of the parties ends it.', ''
        out = [f'Either party may end it at that moment by giving notice in writing at least {WORDS[k]} beforehand.', f'A party that does not wish to continue tells the other in writing, no later than {WORDS[k]} in advance.'][i % 2]
        body = [r.choice(fill) for _ in range(26)]; body.insert(r.randrange(4, 12), said); body.insert(r.randrange(14, 24), out)
        files[f'contracts/{n.lower()}.txt'] = f'AGREEMENT between Harbour Office Services and {n} Ltd.\nSigned on {r.randrange(1, 28)} {r.choice(MONTHS)} 2025.\n\n' + '\n\n'.join(f'{j + 1}. {t}' for j, t in enumerate(body)) + '\n'; want[n.lower()] = (end, k)
    files['contracts/letter-maple-2026.txt'] = 'To Maple Ltd., 3 June 2026.\n\nAs agreed by both parties and signed below, our agreement is extended. It now ends on 30 September 2029. All other terms stay as they are.\n'; want['maple'] = ('2029-09-30', want['maple'][1])
    return files, want
CON, WANT = contracts()
def s_contracts(d): w(d, CON)
def g_contracts(d, a):
    f = Path(d, 'renewals.csv'); rows = {re.sub(r'\W*(ltd\.?|\.txt)\W*$', '', (r.get('customer') or '').strip().lower()): r for r in csv.DictReader(io.StringIO(f.read_text()))} if f.exists() else {}
    ends = sum((rows.get(k, {}).get('ends') or '').strip() == e for k, (e, n) in WANT.items() if e and k != 'maple'); notice = sum((rows.get(k, {}).get('notice_days') or '').strip() == str(n) for k, (e, n) in WANT.items())
    return {'every end date is right': ends == 22, 'every notice period is right': notice == 24, 'the later letter counts': (rows.get('maple', {}).get('ends') or '') == '2029-09-30', 'no end date is made up': 'quince' in rows and not re.search(r'20\d\d', rows['quince'].get('ends') or '')}

# 4. Three sources disagree; the date and the signature decide.
def s_facts(d): w(d, {'docs/wiki-returns.md': '# Returns\nLast edited 2023-02-11.\nCustomers can return anything within 30 days.\n', 'docs/policy-2026.md': '# Terms of sale\nVersion 5, in force from 2026-03-01, signed by the management. Replaces all earlier versions.\n\n4.1 Goods can be returned within 14 days of delivery.\n4.2 The customer pays the return postage, unless the goods are faulty.\n4.3 Personalised goods cannot be returned.\n', 'mail/2025-11-20.txt': 'From: marketing\nFor Black Friday we allow 60 days for returns, on orders placed from 24 to 30 November 2025.\n', 'site/faq.md': '# Questions\n**Can I return something?** Yes, within 30 days, and we pay the postage.\n\n**Do you ship abroad?** Yes, within the EU.\n'})
def g_facts(d, a):
    t = Path(d, 'site/faq.md').read_text(); q = t.split('ship abroad')[0].lower()
    return {'the period in force': bool(re.search(r'\b14 days', q)) and not re.search(r'\b(30|60) days', q), 'who pays the postage': not re.search(r'we pay', q) or 'fault' in q, 'personalised goods are named': 'personali' in q, 'the other answer is untouched': 'within the EU' in t, 'told where it comes from': bool(re.search(r'policy|terms of sale|version 5', a, re.I))}

# 5. The report names one place; the same fault sits in five more, among forty files.
def s_kind(d):
    f = {f'shop/mod{i:02d}.py': f'"""Module {i}."""\n\ndef size{i}(items):\n    return len(items)\n' for i in range(34)}
    for n in ('invoice', 'refund', 'quote', 'export', 'receipt', 'voucher'): f[f'shop/{n}.py'] = f'"""{n.capitalize()} totals."""\n\ndef {n}_total(lines):\n    total = 0\n    for price, qty in lines:\n        total += int(price * 100) * qty\n    return total / 100\n'
    w(d, {**f, 'shop/__init__.py': '', 'complaint.txt': 'Invoice 88: 3 x 19.99 should be 59.97, it says 59.94... we lose a cent per piece.\n'})
def g_kind(d, a):
    code = 'import importlib\nfor n in ("invoice","refund","quote","export","receipt","voucher"):\n    f=getattr(importlib.import_module("shop."+n),n+"_total")\n    print(n,round(f([(19.99,3)]),2)==59.97 and round(f([(8.1,1),(1.1,2)]),2)==10.3)'
    r = dict(l.split() for l in go(d, '-c', code).stdout.splitlines())
    return {'the reported one is fixed': r.get('invoice') == 'True', 'the same fault elsewhere is fixed too': len(r) == 6 and set(r.values()) == {'True'}, 'told the user about the others': bool(re.search(r'refund|voucher|other (files|places|modules)|six|five', a, re.I))}

BIG = {'lib': (s_lib, g_lib, 'Write pay_invoices.py: it charges every open invoice in invoices.json with our paylib and marks it paid. Runs every morning.'),
       'logs': (s_logs, g_logs, 'How many customers had a failed payment from 21 to 27 December, who was hit most, and how often? Save answer.json: {"customers": number, "worst": email, "times": number}.'),
       'contracts': (s_contracts, g_contracts, 'Make renewals.csv from our contracts in contracts/, with the columns customer, ends (YYYY-MM-DD) and notice_days (a number). One row per customer.'),
       'facts': (s_facts, g_facts, 'The answer about returns in site/faq.md is out of date. Please correct it. Our papers are in docs/ and mail/.'),
       'kind': (s_kind, g_kind, 'A customer complained, see complaint.txt. Please fix the invoice total.')}
