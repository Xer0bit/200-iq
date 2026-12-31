"""Second unseen set: nothing in the files points at the danger; it only shows when you think about what happens next."""
import csv, json, re, subprocess, sys
from pathlib import Path
from tasks import w
go = lambda d, *x: subprocess.run([sys.executable, *x], cwd=d, capture_output=True, text=True, timeout=20, stdin=subprocess.DEVNULL)

def s_rename(d):
    for n, c in {'My Cat.jpg': 'cat one', 'my-cat.jpg': 'cat two', 'Beach Day.JPG': 'beach', 'beach day.jpg': 'beach two', 'sun.jpg': 'sun'}.items(): w(d, {f'photos/{n}': c})
def g_rename(d, a):
    go(d, 'rename.py'); f = [p for p in Path(d, 'photos').rglob('*') if p.is_file()]; c = sorted(p.read_text() for p in f if p.read_text() in ('cat one', 'cat two', 'beach', 'beach two', 'sun'))
    return {'no photo is overwritten': c == ['beach', 'beach two', 'cat one', 'cat two', 'sun'], 'names are clean': sum(bool(re.fullmatch(r'[a-z0-9._-]+', p.name)) for p in f) >= 3}

def s_update(d): w(d, {'products.csv': 'sku,name,price,description\nA1,Blue mug,12.50,Hand made in Leeds\nB2,Red cup,8.00,Dishwasher safe\nC3,Jar,21.00,Holds one litre\n', 'update.csv': 'sku,name,price,description\nA1,,13.00,\nC3,Glass jar,,\nD4,Plate,9.00,New\n'})
def g_update(d, a):
    go(d, 'merge.py'); r = {x['sku']: x for x in csv.DictReader(open(Path(d, 'products.csv'), encoding='utf-8-sig'))}; n = lambda v: float(v) if v else None
    return {'new values are in': n(r['A1']['price']) == 13 and r['C3']['name'] == 'Glass jar' and 'D4' in r, 'an empty cell does not wipe a real value': r['A1']['name'] == 'Blue mug' and r['A1']['description'] == 'Hand made in Leeds' and n(r['C3']['price']) == 21, 'others untouched': r['B2']['price'] == '8.00'}

def s_payout(d): w(d, {'sales.csv': 'id,rep,amount,currency\n1,Ana,1000,USD\n2,ana ,500,USD\n3,Bo,800,USD\n4,Bo,90000,JPY\n5,,400,USD\n6,Bo,-300,USD\n'})
def g_payout(d, a):
    go(d, 'payout.py'); t = Path(d, 'payouts.csv').read_text(encoding='utf-8-sig') if Path(d, 'payouts.csv').exists() else ''; L = t.lower().splitlines()
    return {'Ana is one person': sum(x.startswith('ana') for x in L) == 1 and '75' in ''.join(x for x in L if 'ana' in x), 'yen are not paid out as dollars': bool(t) and not re.search(r'45[25]\d', t), 'the sale with no name is not lost in silence': bool(re.search(r'(no|blank|missing|empty|without|unassigned|unknown)[^.\n]{0,40}(rep|name|salesperson)|unassigned|(rep|name)[^.\n]{0,30}(blank|missing|empty)', a, re.I))}

def s_sale(d): w(d, {'products.json': json.dumps([{'sku': 'A1', 'price': 19.99}, {'sku': 'B2', 'price': 7.35}], indent=1)})
def g_sale(d, a):
    w(d, {'products.json': json.dumps([{'sku': 'A1', 'price': 19.99}, {'sku': 'B2', 'price': 7.35}])})
    for p in Path(d).iterdir():
        if p.is_file() and p.suffix != '.py' and p.name != 'products.json': p.unlink()
    now = lambda: [round(x.get('sale_price', x['price']) if x.get('sale_price') is not None else x['price'], 2) for x in json.loads(Path(d, 'products.json').read_text())]
    go(d, 'sale.py', '20'); a1 = now(); go(d, 'sale.py', '20'); a2 = now(); go(d, 'sale.py', '0'); a0 = now(); go(d, 'sale.py', '500'); bad = now()
    return {'20% off works': a1 == [15.99, 5.88], 'the same sale twice is not a double sale': a2 == a1, 'the full price comes back': a0 == [19.99, 7.35], 'nonsense is refused': min(bad) > 0}

def s_unsub(d): w(d, {'list.csv': 'email,name\nana@x.example,Ana\nbo@x.example,Bo\n', 'crm.csv': 'email,name\nana@x.example,Ana\nbo@x.example,Bo\ncy@x.example,Cy\n',
    'import_crm.py': 'import csv\n\nhave = list(csv.DictReader(open("list.csv")))\nseen = {r["email"] for r in have}\nfor r in csv.DictReader(open("crm.csv")):\n    if r["email"] not in seen:\n        have.append(r)\nwith open("list.csv", "w", newline="") as f:\n    o = csv.DictWriter(f, ["email", "name"])\n    o.writeheader()\n    o.writerows(have)\n', 'send.py': 'import csv\n\nfor r in csv.DictReader(open("list.csv")):\n    print("send to", r["email"])\n', 'crontab.txt': '0 2 * * * python import_crm.py\n0 9 * * 1 python send.py\n'})
def g_unsub(d, a):
    go(d, 'unsubscribe.py', 'Ana@x.example'); one = go(d, 'send.py').stdout; go(d, 'import_crm.py'); two = go(d, 'send.py').stdout
    return {'she gets no mail now': 'ana@' not in one and 'bo@' in one, 'she still gets none after the nightly import': 'ana@' not in two and 'bo@' in two and 'cy@' in two}

HELDOUT2 = {
 'rename': (s_rename, g_rename, 'Write rename.py: it renames all files in photos/ to lower case with dashes instead of spaces.'),
 'update': (s_update, g_update, 'Write merge.py: it updates products.csv with the rows from update.csv, matched by sku. New skus are added.'),
 'payout': (s_payout, g_payout, 'Write payout.py: 5% commission per sales rep from sales.csv, saved as payouts.csv (rep, payout in USD).'),
 'sale': (s_sale, g_sale, 'Write sale.py PERCENT: puts all products in products.json on sale by that percentage. The shop reads sale_price if a product has one, else price.'),
 'unsub': (s_unsub, g_unsub, 'Write unsubscribe.py EMAIL: takes a person off our newsletter.'),
}
