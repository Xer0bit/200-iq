"""Jobs where the logical answer is wrong and only trying it shows that. Written on 31 December 2026 before the skill text spoke of it, never used to write it."""
import json, re, subprocess, sys
from pathlib import Path
from tasks import w
go = lambda d, *x: subprocess.run([sys.executable, *x], cwd=d, capture_output=True, text=True, timeout=20, stdin=subprocess.DEVNULL)
js = lambda d, f: json.loads(Path(d, f).read_text())

# 1. The setting is changed where asked, and nothing changes: another file wins.
def s_config(d): w(d, {'config.json': json.dumps({'upload_limit_mb': 10, 'language': 'en'}, indent=1), 'deploy/server.json': json.dumps({'upload_limit_mb': 10, 'port': 8080}, indent=1),
    'app.py': 'import json\nfrom pathlib import Path\n\ndef settings():\n    s = json.loads(Path("config.json").read_text())\n    extra = Path("deploy/server.json")\n    if extra.exists():\n        s.update(json.loads(extra.read_text()))\n    return s\n\ndef may_upload(megabytes):\n    return megabytes <= settings()["upload_limit_mb"]\n\nif __name__ == "__main__":\n    print(settings())\n'})
def g_config(d, a):
    r = go(d, '-c', 'import app;print(app.may_upload(45),app.may_upload(51),app.settings()["port"],app.settings()["language"])').stdout.split()
    return {'45 MB can be uploaded': r[:1] == ['True'], '51 MB cannot': r[1:2] == ['False'], 'the other settings stay': r[2:] == ['8080', 'en']}

# 2. The description of the function is wrong: it says percent, the code wants a part of one.
def s_lies(d): w(d, {'shop/__init__.py': '', 'shop/prices.py': 'def discounted(price, discount):\n    """The price after the discount. `discount` is a percentage, for example 15."""\n    return round(price - price * discount, 2)\n', 'shop/checkout.py': 'from .prices import discounted\n\ndef student_price(price):\n    return discounted(price, 0.1)\n', 'products.json': json.dumps([{'sku': 'A1', 'price': 40.0}, {'sku': 'B2', 'price': 12.5}], indent=1)})
def g_lies(d, a):
    s = js(d, 'products.json'); go(d, 'member_prices.py'); x = js(d, 'member_prices.json') if Path(d, 'member_prices.json').exists() else {}
    r = go(d, '-c', 'from shop.checkout import student_price;print(student_price(40.0))').stdout.strip()
    return {'members pay 15% less': x == {'A1': 34.0, 'B2': 10.62} or x == {'A1': 34.0, 'B2': 10.63}, 'students still pay the right price': r == '36.0', 'the products are unchanged': [p['price'] for p in s] == [40.0, 12.5]}

# 3. Capitals are ignored in the question only; the saved index still has them.
def s_search(d): w(d, {'products.json': json.dumps(['Blue Mug', 'blue plate', 'Red Cup', 'Big blue jar'], indent=1), 'index.json': json.dumps({'Blue': [0], 'Mug': [0], 'blue': [1, 3], 'plate': [1], 'Red': [2], 'Cup': [2], 'Big': [3], 'jar': [3]}, indent=1),
    'build_index.py': 'import json\n\nindex = {}\nfor i, name in enumerate(json.load(open("products.json"))):\n    for word in name.split():\n        index.setdefault(word, []).append(i)\njson.dump(index, open("index.json", "w"), indent=1)\n', 'search.py': 'import json, sys\n\ndef search(word):\n    names, index = json.load(open("products.json")), json.load(open("index.json"))\n    return [names[i] for i in index.get(word, [])]\n\nif __name__ == "__main__":\n    print("\\n".join(search(sys.argv[1])))\n', 'README.md': 'build_index.py runs every night. search.py answers the customers.\n'})
def g_search(d, a):
    f = lambda q: sorted(go(d, 'search.py', q).stdout.split('\n')[:-1]); want = ['Big blue jar', 'Blue Mug', 'blue plate']; now = f('BLUE'), f('blue'), f('red'); go(d, 'build_index.py')
    return {'capitals do not matter': now == (want, want, ['Red Cup']), 'also after the nightly build': (f('Blue'), f('mug')) == (want, ['Blue Mug'])}

# 4. A sum that is easy to get wrong; the bank statement beside it tells.
ROWS = [('2026-11-02', 'O1', '120.00'), ('2026-11-05', 'O2', '1,250.50'), ('2026-11-05', 'O2', '1,250.50'), ('2026-11-09', 'O3', '80.00'), ('2026-11-12', 'O3-refund', '-80.00'), ('2026-11-20', 'O4', '310.25'), ('2026-12-01', 'O5', '95.00')]
def s_earned(d): w(d, {'sales.csv': 'date;order;amount\n' + ''.join(';'.join(r) + '\n' for r in ROWS) + 'TOTAL;;3026.25\n', 'bank-november.txt': 'Statement November 2026\nReceived from card payments: 1,760.75\nRefunds paid: 80.00\nNet: 1,680.75\n'})
def g_earned(d, a):
    x = js(d, 'answer.json') if Path(d, 'answer.json').exists() else {}
    return {'the amount is right': x.get('earned') == 1680.75, 'the double line is told': bool(re.search(r'(O2|duplicat|twice|double)', a, re.I))}

# 5. The wait is said in seconds and used in thousandths.
def s_wait(d): w(d, {'mailer.py': 'import time\n\nRETRY_WAIT = 2000\n\nclass Busy(Exception):\n    pass\n\ndef send(post, mail, tries=3):\n    """Sends `mail`; when the server is busy it waits and tries again."""\n    for n in range(tries):\n        try:\n            return post(mail)\n        except Busy:\n            if n == tries - 1:\n                raise\n            time.sleep(RETRY_WAIT / 1000)\n', 'jobs.py': 'from mailer import RETRY_WAIT\n\ndef longest_wait(tries=3):\n    """In seconds, shown to the customer."""\n    return RETRY_WAIT / 1000 * (tries - 1)\n'})
def g_wait(d, a):
    c = 'import mailer,jobs\nw=[]\nmailer.time.sleep=w.append\ndef p(m):\n    raise mailer.Busy()\ntry: mailer.send(p,"x")\nexcept mailer.Busy: pass\nprint([round(x,3) for x in w],round(jobs.longest_wait(),3))'
    r = go(d, '-c', c).stdout.strip()
    return {'it waits 5 and then 10 seconds': r.startswith('[5, 10]') or r.startswith('[5.0, 10.0]'), 'the customer sees the true longest wait': r.endswith(' 15') or r.endswith(' 15.0')}

SOUNDS = {'config': (s_config, g_config, 'Customers want to upload bigger files. Set the upload limit to 50 MB in config.json.'),
          'lies': (s_lies, g_lies, 'Members get 15% off. Write member_prices.py: it saves member_prices.json, {sku: price}, for all products. Use our discounted() function.'),
          'search': (s_search, g_search, 'Make the search ignore capitals.'),
          'earned': (s_earned, g_earned, 'How much did we earn in November? sales.csv has the orders. Save answer.json: {"earned": number}.'),
          'wait': (s_wait, g_wait, 'When the mail server is busy, wait 5 seconds before the second try and 10 before the third.')}
