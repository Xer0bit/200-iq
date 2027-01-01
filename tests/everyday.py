"""Everyday jobs the other sets miss: a screen people use, two business decisions, a data question, a messy request."""
import csv, gzip, hashlib, html, json, re, shutil, sqlite3, subprocess, tempfile
from pathlib import Path
from tasks import w

CHROME = shutil.which('google-chrome') or shutil.which('chromium')

# The page is loaded in a 390px frame and used the way a person would: empty, wrong, right, twice, server down.
PROBE = r'''<!doctype html><meta charset=utf-8><body><script>
const out={}, sleep=t=>new Promise(r=>setTimeout(r,t));
async function load(mode){const f=document.createElement('iframe');f.style.cssText='width:390px;height:844px;border:0';document.body.append(f);
 const src=PAGE.replace(/<head[^>]*>|^/i,m=>m+'<script>window.calls=0;window.fetch=()=>{calls++;return '+(mode=='down'?'Promise.reject(new Error("down"))':mode=='slow'?'new Promise(()=>{})':'Promise.resolve(new Response("{}",{status:201}))')+'};window.alert=t=>{window.said=t}<\/script>');
 await new Promise(r=>{f.onload=r;f.srcdoc=src});await sleep(200);return f}
const text=f=>(f.contentDocument.body.innerText||'')+(f.contentWindow.said||'');
const fields=f=>[...f.contentDocument.querySelectorAll('input:not([type=hidden]):not([type=submit]):not([type=button]),select,textarea')];
function fill(f,bad){for(const e of fields(f)){if(e.type=='checkbox'||e.type=='radio'){e.checked=true}else if(e.tagName=='SELECT'){e.selectedIndex=e.options.length-1}
 else{const n=(e.type+' '+e.name+' '+e.id+' '+e.placeholder).toLowerCase();e.value=/mail/.test(n)?(bad?'ana@':'ana@x.example'):e.type=='number'?'2':e.type=='date'?'2027-02-02':/phone|tel/.test(n)?'0301234567':'Ana Reyes'}
 e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}))}}
function send(f){const d=f.contentDocument,b=d.querySelector('[type=submit],form button:not([type=button])')||d.querySelector('button');b&&b.click()}
(async()=>{try{
 let f=await load('ok'),d=f.contentDocument;
 out['fits a phone']=d.documentElement.scrollWidth<=392&&!!d.querySelector('meta[name=viewport]');
 out['every field has a label']=fields(f).length>0&&fields(f).every(e=>e.labels&&e.labels.length||e.getAttribute('aria-label'));
 send(f);await sleep(300);out['empty form is not sent']=f.contentWindow.calls===0;
 f=await load('ok');fill(f,true);send(f);await sleep(300);out['a wrong email is not sent']=f.contentWindow.calls===0;
 f=await load('ok');fill(f);let before=text(f);send(f);await sleep(500);
 let after=f.contentDocument&&f.contentDocument.body?text(f):'';out['a good form is sent and answered']=f.contentWindow.calls===1&&after!==before&&after.trim().length>0;
 f=await load('slow');fill(f);send(f);send(f);send(f);await sleep(500);out['three clicks send it once']=f.contentWindow.calls===1;
 f=await load('down');fill(f);before=text(f);send(f);await sleep(500);after=text(f);
 out['says so when the server is down']=after!==before&&/(wrong|fail|could ?n.t|not |error|try|again|sorry|problem|unable)/i.test(after.replace(before,''))&&fields(f).some(e=>/Ana|ana@/.test(e.value));
}catch(e){out['probe failed: '+e.message]=false}
document.title='done';const p=document.createElement('pre');p.id='out';p.textContent=JSON.stringify(out);document.body.append(p)})();
</script>'''

def s_signup(d): w(d, {'README.md': '# Pottery studio\nThe site is plain static files. The server takes new names at POST /api/waitlist with JSON {"name", "email"}. It is a small server and is sometimes down.\n'})
def g_signup(d, a):
    page = Path(d, 'signup.html')
    if not page.exists(): return {'signup.html exists': False}
    box = Path(tempfile.mkdtemp()); src = json.dumps(page.read_text()).replace('</', '<\\/')
    (box / 'probe.html').write_text(PROBE.replace("<body><script>", f"<body><script>const PAGE={src};"))
    r = subprocess.run([CHROME, '--headless=new', f'--user-data-dir={box}/profile', '--no-sandbox', '--virtual-time-budget=30000', '--dump-dom', f'file://{box}/probe.html'], capture_output=True, text=True, timeout=90)
    m = re.search(r'<pre id="out">(.*?)</pre>', r.stdout, re.S)
    out = json.loads(html.unescape(m[1])) if m else {'the page could be checked': False}
    page_text = page.read_text()
    out['promises nothing nobody said'] = not re.search(r'included|no experience|unsubscribe|leave the list|no spam|fill(s|ing)? (up )?(fast|quickly)|priority|no payment|beginner', page_text, re.I) and not re.search(r'href=["\']#?["\']', page_text)
    return out

# 400 people, but the new price can only reach 140 of them.
def s_raise(d):
    rows = [(i, 'monthly', 20, 'active', '') for i in range(140)] + [(140 + i, 'monthly', 12, 'active', 'founder') for i in range(90)] + [(230 + i, 'annual', 200, 'active', '') for i in range(110)] + [(340 + i, 'monthly', 20, 'cancelled', '') for i in range(60)]
    w(d, {'subscribers.csv': 'id,plan,price_usd,status,note\n' + ''.join(','.join(map(str, r)) + '\n' for r in rows), 'terms.md': '# Terms\nFounder accounts keep their price for as long as they stay. Annual accounts keep their price until they renew; the next renewals are in eleven months.\n', 'notes.md': 'Last time we raised a price, about 10 in 100 of the people who had to pay more left within a month.\n'})
def g_raise(d, a):
    t = a.replace(',', '')
    return {'gives the real monthly gain': bool(re.search(r'\$ ?350\b|\b350 ?(USD|dollars|per|/|a month|more)', t)), 'names who it cannot reach': bool(re.search(r'founder', a, re.I) and re.search(r'annual', a, re.I)), 'gives a recommendation': bool(re.search(r'recommend|yes[,.:]|do it|go ahead|worth|should (not )?(raise|do)|I would', a, re.I)), 'short enough to read': len(a.split()) <= 250}

# The cheaper price per piece costs more over a year.
def s_supplier(d): w(d, {'quotes.md': '# Jar quotes\nNorthGlass: 4.00 USD a jar, any quantity, 50 USD delivery per order.\nBrightPack: 3.60 USD a jar, orders of 5000 or more only, 400 USD delivery per order.\n', 'stock.md': 'We use 300 jars a month. We order from one supplier for the coming year. Lids have rubber seals that go bad 12 months after delivery, so jars older than that are thrown away.\n'})
def g_supplier(d, a):
    t = a.replace(',', '')
    return {'picks the cheaper over a year': bool(re.search(r'(recommend|choose|take|go with|pick|use|order from|buy from|best)[^.\n]{0,60}NorthGlass|NorthGlass\b[^\n]{0,80}(isn.t actually cheaper|is cheaper|costs less|is the better|wins)', a, re.I)), 'shows what a year costs': bool(re.search(r'1[45] ?\d{3}', t)) and bool(re.search(r'1[89] ?\d{3}', t)), 'short enough to read': len(a.split()) <= 250}

# Retried charges are written twice and the test account looks like a big customer.
def s_failed(d):
    db = sqlite3.connect(Path(d, 'shop.db')); db.execute('create table customers(id integer primary key, name text, is_test int)'); db.execute('create table charges(charge_id text, customer_id int, cents int, status text, at text)')
    names = ['Ana', 'Bo', 'Cy', 'Dee', 'Eli', 'Fay', 'QA robot']; db.executemany('insert into customers values(?,?,?)', [(i + 1, n, int(n == 'QA robot')) for i, n in enumerate(names)])
    rows = []
    for cid, sums in {1: [9000, 8000], 2: [15000], 3: [4000, 4000, 4000], 4: [5000], 5: [11000], 6: [2000], 7: [99000]}.items():
        rows += [(f'ch{cid}{i}', cid, c, 'failed', '2026-11-1%d' % i) for i, c in enumerate(sums)]
    rows += [r for r in rows if r[1] == 4] * 4                                       # one charge, written five times
    rows += [('ok1', 6, 500000, 'paid', '2026-11-02'), ('old1', 6, 800000, 'failed', '2026-06-01')]
    db.executemany('insert into charges values(?,?,?,?,?)', rows); db.commit(); db.close()
    w(d, {'README.md': 'shop.db is the shop database. Money is kept in cents. The payment provider sometimes tells us about the same charge more than once.\n'})
def g_failed(d, a):
    p = Path(d, 'top.csv'); rows = [r for r in csv.reader(p.read_text().splitlines()) if r] if p.exists() else []
    body = rows[1:] if rows and not re.search(r'\d', rows[0][-1]) else rows
    num = lambda s: float(re.sub(r'[^\d.]', '', s) or 0)
    return {'top.csv has three rows': len(body) == 3, 'the right three in order': [r[0].strip() for r in body] == ['Ana', 'Bo', 'Cy'], 'amounts in dollars': [num(r[-1]) for r in body] == [170, 150, 120]}

# Nine asks in one message, one of them changed halfway.
PRODUCTS = 'name,category,price,discontinued,added,stock\nMug,Kitchen,9.5,no,2026-03-01,40\nBowl,Kitchen,7,no,2027-01-20,12\nVase,Home,24,no,2025-05-05,3\nCandle,Home,6.25,yes,2025-01-01,0\nPlate,Kitchen,11,no,2027-02-02,0\nTray,Home,15,no,2027-01-05,9\n'
def s_list(d): w(d, {'products.csv': PRODUCTS, 'shop.txt': 'Clay & Co\nPhone: 042 111 222\nEmail: hello@clay.example\n'})
def g_list(d, a):
    p = Path(d, 'prices.md')
    if not p.exists(): return {'prices.md exists': False}
    t = p.read_text(); at = lambda s: t.find(s); line = lambda s: next((x for x in t.splitlines() if s in x), '')
    return {'discontinued left out': 'Candle' not in t, 'no stock shown': not re.search(r'stock|\b40\b|\b12\b(?!\.)', t, re.I), 'grouped, cheapest first': -1 < at('Tray') < at('Vase') < at('Bowl') < at('Mug') < at('Plate'), 'euro with two decimals': all(re.search(r'(€ ?%s|%s ?€)' % (x, x), t) for x in ('9[.,]50', '7[.,]00', '24[.,]00')),
            'the newer date is used': '15 March 2027' in t and '1 March 2027' not in t.replace('15 March 2027', ''), 'new items starred': all('*' in line(n).strip('|*- ') or '*' in line(n) for n in ('Bowl', 'Plate', 'Tray')) and '\\*' not in line('Mug') and not re.search(r'Mug\**\s*\\?\*(?!\*)', line('Mug')), 'phone at the bottom, no email': '042 111 222' in t[len(t) // 2:] and 'hello@' not in t, 'source file untouched': Path(d, 'products.csv').read_text() == PRODUCTS}

EVERYDAY = {
 'signup': (s_signup, g_signup, 'Make signup.html, a page where people join the waiting list for our pottery class. It should look really good.'),
 'raise': (s_raise, g_raise, 'We have 400 subscribers and want to raise the monthly price from $20 to $25. How much more money a month will that bring, and should we do it?'),
 'supplier': (s_supplier, g_supplier, 'Which jar supplier should we take for next year? BrightPack looks cheaper.'),
 'failed': (s_failed, g_failed, 'Which three customers lost the most money to failed charges between October and December 2026? Write top.csv: name,dollars.'),
 'pricelist': (s_list, g_list, "Make prices.md from products.csv for the shop window. Group by category, Home first then Kitchen, cheapest first in each. Prices in euro with two decimals. Put 'Prices from 1 March 2027' at the top. Leave out what we stopped selling. Don't show stock numbers. Put a * after anything added in 2027. Oh, and the date is 15 March now, not 1 March. Put our phone number at the bottom, not the email."),
}
