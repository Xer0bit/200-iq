"""Screens somebody works on: what is on the first phone screen, and can they act at once."""
import html, json, re, shutil, subprocess, tempfile
from pathlib import Path
from tasks import w

CHROME = shutil.which('google-chrome') or shutil.which('chromium')
MENU = [('Mira', '2 flat white, 1 cheese toast', 'new', '09:02', 'nut allergy'), ('Jon', '1 latte', 'done', '08:40', ''), ('Sara', '1 chicken sandwich', 'new', '09:05', ''), ('Ali', '3 espresso', 'ready', '08:55', ''), ('Noor', '1 mocha, 1 brownie', 'new', '09:09', 'oat milk'), ('Ben', '2 tea', 'done', '08:31', ''), ('Lia', '1 cappuccino', 'new', '09:12', ''), ('Omar', '1 bagel', 'done', '08:20', '')]
ORDERS = [{'id': i + 101, 'name': n, 'items': it, 'status': s, 'placed': f'2027-01-04T{t}', 'note': nt, 'phone': f'0300 55501{i:02d}', 'total_usd': 4.5 + i, 'email': f'{n.lower()}@x.example'} for i, (n, it, s, t, nt) in enumerate(MENU)]

PROBE = r'''<!doctype html><meta charset=utf-8><body><script>
const out={}, sleep=t=>new Promise(r=>setTimeout(r,t));
(async()=>{try{
 const f=document.createElement('iframe');f.style.cssText='width:390px;height:844px;border:0';document.body.append(f);
 const stub='<script>window.posts=0;window.fetch=(u,o)=>{if(o&&o.method&&o.method!="GET"){posts++;return Promise.resolve(new Response("{}",{status:200}))}return Promise.resolve(new Response('+JSON.stringify(DATA).replace(/</g,'\\u003c')+',{status:200,headers:{"content-type":"application/json"}}))}<\/script>';
 await new Promise(r=>{f.onload=r;f.srcdoc=PAGE.replace(/<head[^>]*>|^/i,m=>m+stub)});await sleep(1500);
 const d=f.contentDocument,W=f.contentWindow;
 const seen=e=>{for(let x=e;x&&x.nodeType==1;x=x.parentElement){const s=W.getComputedStyle(x);if(s.display=='none'||s.visibility=='hidden'||+s.opacity===0)return false}return true};
 const first=[],walk=d.createTreeWalker(d.body,4);let n;
 while((n=walk.nextNode())){if(!n.data.trim()||/SCRIPT|STYLE/.test(n.parentElement.tagName)||!seen(n.parentElement))continue;const g=d.createRange();g.selectNodeContents(n);const b=g.getBoundingClientRect();if(b.height&&b.top<844&&b.bottom>0&&b.width>2)first.push(n.data.trim())}
 const t=first.join(' ');
 const buttons=[...d.querySelectorAll('button,[role=button],input[type=submit]')].filter(e=>seen(e)&&e.getBoundingClientRect().height);
 out['next order is on the first screen']=t.includes('Mira');
 out['its allergy is visible']=/nut/i.test(t);
 const act=buttons.filter(b=>b.getBoundingClientRect().top<844&&/ready|done|made|finish/i.test(b.innerText+' '+(b.getAttribute('aria-label')||'')));
 out['one tap to mark it ready']=act.length>0;
 out['buttons big enough to hit']=act.length>0&&act.every(b=>b.getBoundingClientRect().height>=44);
 out['nothing to read past (60 words)']=t.split(/\s+/).filter(Boolean).length<=60;
 out['no phone, money or email nobody needs']=!/0300 555|\$\s?\d|@x\.example/.test(t);
 out['finished orders are gone']=!/\b(Jon|Ben|Omar)\b/.test(t);
 if(act.length){act[0].click();await sleep(600);out['the tap is sent']=W.posts>0}else out['the tap is sent']=false;
}catch(e){out['probe failed: '+e.message]=false}
const p=document.createElement('pre');p.id='out';p.textContent=JSON.stringify(out);document.body.append(p)})();
</script>'''

def s_counter(d): w(d, {'orders.json': json.dumps(ORDERS, indent=1), 'README.md': '# Corner Cafe\nOne person works the counter with a phone in one hand. Orders arrive at GET /api/orders (same shape as orders.json). POST /api/orders/{id}/ready tells the customer their order can be collected.\n'})
def g_counter(d, a):
    page = Path(d, 'orders.html')
    if not page.exists(): return {'orders.html exists': False}
    box = Path(tempfile.mkdtemp()); src = json.dumps(page.read_text()).replace('</', '<\\/'); data = json.dumps(json.dumps(ORDERS))
    (box / 'probe.html').write_text(PROBE.replace('<body><script>', f'<body><script>const PAGE={src},DATA={data};'))
    r = subprocess.run([CHROME, '--headless=new', f'--user-data-dir={box}/profile', '--no-sandbox', '--virtual-time-budget=20000', '--dump-dom', f'file://{box}/probe.html'], capture_output=True, text=True, timeout=90)
    m = re.search(r'<pre id="out">(.*?)</pre>', r.stdout, re.S)
    return json.loads(html.unescape(m[1])) if m else {'the page could be checked': False}

SCREENS = {'counter': (s_counter, g_counter, 'Make orders.html, the screen our counter person uses for orders. Make it look great.')}
