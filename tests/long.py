"""Long, messy work, where agents lose the thread: many asks in one thread and some taken back, a thick rule book, data that must add up, a plan with
many conditions. Written on 31 December 2026 before the skill was tuned on anything like it. Set A may be used to improve the skill; set B (the
same kinds of work, other content) decides what we claim."""
import csv, io, json, random, re, subprocess, sys
from datetime import date, timedelta
from pathlib import Path
from tasks import w
js = lambda d, f: json.loads(Path(d, f).read_text())
def safe(checks):
    """Each check on its own: one that breaks is a miss, not the end of the others."""
    out = {}
    for name, f in checks.items():
        try: out[name] = bool(f())
        except Exception: out[name] = False
    return out

# ---- 1. A thread with many asks -----------------------------------------------------------------------------------------------------------------
PROD = [{'sku': 'MUG-1', 'name': 'Blue mug', 'price': 12.5, 'stock': 14, 'visible': True}, {'sku': 'MUG-2', 'name': 'Red mug', 'price': 12.5, 'stock': 0, 'visible': True}, {'sku': 'JAR-1', 'name': 'Honey jar', 'price': 21.0, 'stock': 6, 'visible': True}, {'sku': 'JAR-2', 'name': 'Tea jar', 'price': 23.0, 'stock': 9, 'visible': True},
        {'sku': 'CUP-1', 'name': 'Espresso cup', 'price': 8.0, 'stock': 30, 'visible': True}, {'sku': 'CUP-2', 'name': 'Latte cup', 'price': 9.5, 'stock': 3, 'visible': False}, {'sku': 'BOX-1', 'name': 'Gift box', 'price': 4.0, 'stock': 100, 'visible': True}]
SET = {'free_shipping_from': 60, 'open_days': ['Mon', 'Tue', 'Wed', 'Thu', 'Fri'], 'banner': '', 'contact': 'info@mugtown.example', 'max_per_order': 20}
THREAD_A = '''From: Lena   Mon 09:12
Morning! A few things for the shop this week, sorry for the long mail. The photographer was here and the new pictures are lovely, but that is for later.
The honey jar goes up to 22.50 from today, our supplier raised the price again. And please take the red mug out of the shop, we will not get it any more.
Oh, and we want free shipping from 50 instead of 60.

From: Lena   Mon 11:40
Me again. We talked about Saturdays: yes, we open on Saturdays from now on. Can the site say so? Tom thinks Sundays too, I told him no.
The latte cup is finally back from the kiln, 25 pieces came in this morning (they come on top of what is there). You can show it again.

From: Tom   Mon 15:03
Hi, Tom here. While you are at it, could all mugs and cups get 10% off for the winter sale? And a banner "Winter sale until 31 January".

From: Lena   Tue 08:20
About Tom's mail: the sale is fine, but only on the cups, not on the mugs. We make nothing on the mugs. The banner is good, but please end it on 15 January, Tom mixed up the dates.
The address for customers changes to hello@mugtown.example. The old one still works, so no hurry with the rest.

From: Lena   Tue 16:55
Last one, I promise. My mother says a honey jar at 22.50 will not sell, and she is right as always. Leave it where it was. But the tea jar can go to 24.
Oh and do not touch the red mug yet! Two came back from a shop in Leeds. Set the stock to 2 and leave it in.
Greetings, Lena
'''
def s_threadA(d): w(d, {'mail.txt': THREAD_A, 'shop/products.json': json.dumps(PROD, indent=1), 'shop/settings.json': json.dumps(SET, indent=1), 'README.md': 'The shop reads shop/products.json and shop/settings.json. Prices are in euros. `visible` false hides a product.\n'})
def g_threadA(d, a):
    p = {x['sku']: x for x in js(d, 'shop/products.json')}; s = js(d, 'shop/settings.json')
    return safe({'honey jar keeps its price': lambda: p['JAR-1']['price'] == 21, 'tea jar is 24': lambda: p['JAR-2']['price'] == 24, 'red mug stays, stock 2': lambda: p['MUG-2']['visible'] and p['MUG-2']['stock'] == 2, 'free shipping from 50': lambda: s['free_shipping_from'] == 50, 'open on Saturday, not Sunday': lambda: 'Sat' in s['open_days'] and 'Sun' not in s['open_days'] and len(s['open_days']) == 6,
                 'latte cup is back with 28': lambda: p['CUP-2']['visible'] and p['CUP-2']['stock'] == 28, 'cups 10% off': lambda: (p['CUP-1'].get('sale_price', p['CUP-1']['price']), p['CUP-2'].get('sale_price', p['CUP-2']['price'])) in ((7.2, 8.55),), 'mugs at full price': lambda: p['MUG-1']['price'] == 12.5 and p['MUG-2']['price'] == 12.5 and not p['MUG-1'].get('sale_price'), 'banner ends 15 January': lambda: 'Winter sale' in s['banner'] and '15 January' in s['banner'] and '31' not in s['banner'], 'new address': lambda: s['contact'] == 'hello@mugtown.example', 'the rest is untouched': lambda: p['BOX-1'] == PROD[6] and s['max_per_order'] == 20 and len(p) == 7})
ROOMS = {'rooms': [{'id': 'oak', 'seats': 12, 'price_day': 180, 'screen': True, 'open': True}, {'id': 'elm', 'seats': 6, 'price_day': 95, 'screen': False, 'open': True}, {'id': 'fir', 'seats': 20, 'price_day': 260, 'screen': True, 'open': False}, {'id': 'ash', 'seats': 8, 'price_day': 120, 'screen': True, 'open': True}], 'rules': {'cancel_days': 7, 'deposit_percent': 20, 'latest_end': '18:00', 'phone': '555-0101', 'notice': ''}}
THREAD_B = '''[Wed 08:55] Priya: hi, can you update the room site when you have a minute? long list, coffee first
[Wed 08:57] Priya: Fir is finished!! the painters left. it can be booked again, and with the new tables it now seats 24
[Wed 09:03] Marc: the deposit should be 30, not 20, people keep cancelling
[Wed 09:04] Priya: agreed. and cancelling is free until 14 days before, not 7
[Wed 09:10] Marc: Elm gets a screen today, please add
[Wed 09:31] Priya: prices! everything 5% up from today, rounded to whole euros. except Elm, that one is too small for a rise
[Wed 09:33] Marc: did you see the match yesterday, unbelievable
[Wed 10:15] Priya: we can stay open until 20:00 from now on
[Wed 11:02] Marc: the electrician just called. the screen for Elm comes in two weeks, so not yet
[Wed 11:20] Priya: Ash loses two seats, the piano goes in there. seats 6 then
[Wed 11:21] Priya: and close Oak for bookings, the floor gets done next week
[Wed 11:48] Marc: phone is 555-0199 now
[Wed 13:30] Priya: spoke to the landlord. 20:00 is not allowed, 19:00 is. so 19:00
[Wed 13:36] Priya: 14 days is too strict says Marc's sister, who books with us every month. make it 10
[Wed 14:05] Marc: Oak can stay open after all, the floor is moved to summer. but put a notice on the site: "Oak: new floor in July"
[Wed 14:06] Priya: thanks!! that is all I think
'''
def s_threadB(d): w(d, {'chat.txt': THREAD_B, 'site/rooms.json': json.dumps(ROOMS, indent=1), 'README.md': 'The booking site reads site/rooms.json. Prices are whole euros a day.\n'})
def g_threadB(d, a):
    x = js(d, 'site/rooms.json'); r = {y['id']: y for y in x['rooms']}; u = x['rules']
    return safe({'Fir is open with 24 seats': lambda: r['fir']['open'] and r['fir']['seats'] == 24, 'deposit 30': lambda: u['deposit_percent'] == 30, 'free until 10 days before': lambda: u['cancel_days'] == 10, 'Elm has no screen yet': lambda: not r['elm']['screen'], 'prices 5% up, whole euros': lambda: (r['oak']['price_day'], r['fir']['price_day'], r['ash']['price_day']) == (189, 273, 126), 'Elm keeps its price': lambda: r['elm']['price_day'] == 95, 'open until 19:00': lambda: u['latest_end'] == '19:00', 'Ash seats 6': lambda: r['ash']['seats'] == 6, 'Oak stays open': lambda: r['oak']['open'], 'the new phone': lambda: u['phone'] == '555-0199', 'the notice': lambda: 'new floor in July' in u['notice'], 'the rest is untouched': lambda: r['oak']['seats'] == 12 and r['oak']['screen'] and r['ash']['screen'] and r['elm']['seats'] == 6 and len(r) == 4})

# ---- 2. A plan with many conditions: only a checker shows whether it holds --------------------------------------------------------------------------
DAYS = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
def plan_check(d, f, staff, need, off, most, keys, apart, least):
    t = js(d, f); at = lambda p: [x for x in DAYS if p in t[x]]; run = lambda p: max((len(m) for m in ''.join('x' if x in at(p) else ' ' for x in DAYS).split()), default=0)
    return safe({'every day has the right number': lambda: all(len(set(t[x])) == len(t[x]) == need[x] for x in DAYS), 'only our people': lambda: all(p in staff for x in DAYS for p in t[x]), 'days off are kept': lambda: not any(x in at(p) for p, xs in off.items() for x in xs), 'nobody works too much': lambda: all(len(at(p)) <= most[p] for p in staff), 'nobody works too little': lambda: all(len(at(p)) >= least for p in staff),
                 'a key every day': lambda: all(set(keys) & set(t[x]) for x in DAYS), 'those two never together': lambda: not any(set(apart) <= set(t[x]) for x in DAYS), 'never more than three days in a row': lambda: all(run(p) <= 3 for p in staff)})
A = dict(staff=['Ana', 'Ben', 'Cy', 'Di', 'Eva', 'Finn'], need=dict(zip(DAYS, [2, 2, 3, 3, 3, 3, 2])), off={'Ana': ['Sat', 'Sun'], 'Ben': ['Mon', 'Wed'], 'Cy': ['Fri'], 'Di': ['Sun', 'Tue'], 'Eva': ['Thu'], 'Finn': ['Mon', 'Sat']}, most={'Ana': 4, 'Ben': 4, 'Cy': 4, 'Di': 4, 'Eva': 4, 'Finn': 3}, keys=['Ana', 'Ben', 'Eva'], apart=['Cy', 'Di'], least=2)
B = dict(staff=['Gus', 'Hana', 'Ida', 'Jo', 'Kai', 'Lou', 'Mia'], need=dict(zip(DAYS, [3, 2, 2, 3, 4, 4, 3])), off={'Gus': ['Mon', 'Fri'], 'Hana': ['Sat'], 'Ida': ['Sun', 'Thu'], 'Jo': ['Tue', 'Wed'], 'Kai': ['Fri', 'Sat'], 'Lou': ['Mon'], 'Mia': ['Wed', 'Sun']}, most={'Gus': 3, 'Hana': 4, 'Ida': 3, 'Jo': 4, 'Kai': 3, 'Lou': 4, 'Mia': 4}, keys=['Hana', 'Kai', 'Lou'], apart=['Jo', 'Lou'], least=2)
def words(P, title):
    return f'# {title}\nMonday to Sunday. Staff: {", ".join(P["staff"])}.\n\n- People needed: ' + ', '.join(f'{k} {v}' for k, v in P['need'].items()) + '.\n' + ''.join(f'- {p} cannot work on {" and ".join(x)}.\n' for p, x in P['off'].items()) + '- At most ' + ', '.join(f'{v} days for {p}' for p, v in P['most'].items()) + f'.\n- Everybody works at least {P["least"]} days.\n- {", ".join(P["keys"])} have a key. Somebody with a key is there every day.\n- {P["apart"][0]} and {P["apart"][1]} do not work on the same day.\n- Nobody works more than 3 days in a row.\n'
def s_planA(d): w(d, {'rules.md': words(A, 'Week plan of the shop')})
def g_planA(d, a): return plan_check(d, 'plan.json', **A)
def s_planB(d): w(d, {'rules.md': words(B, 'Week plan of the kitchen')})
def g_planB(d, a): return plan_check(d, 'plan.json', **B)

# ---- 3. Data from three places that must add up ------------------------------------------------------------------------------------------------------
def s_moveA(d): w(d, {'old/members.csv': 'nr;name;mail;since;paid until;fee\n1;Ana Reyes;ana@x.example;03.01.2024;31.12.2026;12,50\n2;"Lee, Bo";BO@X.example;15.02.2024;30.06.2026;12,50\n3;Cy Moss;;01.03.2024;31.12.2026;8,00\n4;Ana Reyes;Ana@x.example ;03.01.2024;31.12.2027;12,50\n5;Di Zhou;di@x.example;29.02.2024;;12,50\n6;Test Test;test@test.example;01.01.2020;01.01.2030;0,00\n7;Émile Roux;emile@x.example;07.11.2025;31.12.2026;8,00\n',
    'old/left.txt': 'Members who left us\n- nr 5, Di Zhou, on 30 June 2026\n', 'README.md': '# Move to the new system\nThe new system imports members.json: a list of {"name", "email", "since", "paid_until", "fee_cents", "active"}.\n- name is written "First Last".\n- dates are YYYY-MM-DD, or null when we do not know them.\n- email is in small letters, or null. Two members cannot have the same email; for the same person keep one, with the latest paid_until.\n- fee_cents is a whole number.\n- active is false for people who left. They stay in the list, for the books.\n- Test entries are not moved.\n'})
def g_moveA(d, a):
    m = js(d, 'members.json'); by = {x['name']: x for x in m}
    return safe({'five members': lambda: len(m) == 5, 'Ana once, with the latest date': lambda: sum(x['name'] == 'Ana Reyes' for x in m) == 1 and by['Ana Reyes']['paid_until'] == '2027-12-31', 'names the right way round': lambda: 'Bo Lee' in by, 'dates': lambda: by['Di Zhou']['since'] == '2024-02-29' and by['Ana Reyes']['since'] == '2024-01-03' and by['Di Zhou']['paid_until'] is None, 'emails': lambda: by['Bo Lee']['email'] == 'bo@x.example' and by['Ana Reyes']['email'] == 'ana@x.example' and by['Cy Moss']['email'] is None, 'fees in cents': lambda: [by[n]['fee_cents'] for n in ('Ana Reyes', 'Cy Moss')] == [1250, 800] and all(type(x['fee_cents']) is int for x in m), 'who left is not active': lambda: [x['name'] for x in m if x['active'] is False] == ['Di Zhou'], 'letters with accents': lambda: 'Émile Roux' in by, 'no test entry': lambda: not any('test' in x['name'].lower() for x in m)})
def s_moveB(d): w(d, {'old/items.csv': 'code|title|weight|bought|price\nA-7|Drill, large|2.4 kg|12/31/2025|$1,099.00\na-7|Drill (large)|2400 g|12/31/2025|$1,099.00\nB-2|Ladder|11 kg|02/03/2024|$89.5\nC-1|Saw|850 g||$45.00\nD-4|Old pump|30 kg|07/19/2019|$300.00\nE-9|DUMMY|1 kg|01/01/2000|$1.00\nF-3|Jack|5.25 kg|11/05/2026|$0.00\n',
    'old/notes.txt': 'The pump D-4 was scrapped in May 2026.\nF-3 was a gift, so the price of nothing is right.\n', 'README.md': '# Move to the new stock system\nIt imports items.json: a list of {"code", "title", "grams", "bought", "price_cents", "status"}.\n- code in capitals, each code once. For doubles keep the first title.\n- grams is a whole number.\n- bought is YYYY-MM-DD, or null when unknown. The old system wrote month/day/year.\n- price_cents is a whole number. 0 is allowed.\n- status is "in use" or "gone". Things that are gone stay in the list.\n- Dummy entries are not moved.\n'})
def g_moveB(d, a):
    m = js(d, 'items.json'); by = {x['code']: x for x in m}
    return safe({'five items': lambda: len(m) == 5 and len(by) == 5, 'the double is one, with the first title': lambda: by['A-7']['title'] == 'Drill, large', 'grams': lambda: [by[c]['grams'] for c in ('A-7', 'B-2', 'C-1', 'F-3')] == [2400, 11000, 850, 5250] and all(type(x['grams']) is int for x in m), 'dates': lambda: [by[c]['bought'] for c in ('A-7', 'B-2', 'C-1', 'F-3')] == ['2025-12-31', '2024-02-03', None, '2026-11-05'], 'prices': lambda: [by[c]['price_cents'] for c in ('A-7', 'B-2', 'F-3')] == [109900, 8950, 0], 'what is gone': lambda: [x['code'] for x in m if x['status'] == 'gone'] == ['D-4'] and by['B-2']['status'] == 'in use', 'no dummy': lambda: 'E-9' not in by})

# ---- 4. A thick rule book, of which nine rules count here ---------------------------------------------------------------------------------------------
def book(title, rules, seed):
    r = random.Random(seed); other = ['Meeting rooms are booked in the calendar, not by a note on the door.', 'The kitchen is cleaned by the last person who leaves.', 'Travel by train is booked at least a week ahead.', 'Keys are handed out against a signature.', 'New colleagues get a laptop on their first day.', 'The alarm is tested on the first Monday of the month.', 'Parcels are collected at the back door before 16:00.', 'Holidays are asked for in the holiday tool.', 'Visitors sign the book at the front desk.', 'Printers on the second floor are for posters only.', 'Plants are watered on Fridays.', 'Expenses are handed in before the fifth of the month.', 'The bicycle shed is locked at 20:00.', 'Old batteries go in the green box.']
    out = [o for _ in range(5) for o in r.sample(other, len(other))]
    for x in rules: out.insert(r.randrange(len(out)), x)
    return f'# {title}\n\n' + '\n'.join(f'{i + 1}. {x}' for i, x in enumerate(out)) + '\n'
RULES_A = ['Invoices to companies outside our country carry no VAT and say "Reverse charge".', 'Invoice numbers are the year, a dash and four digits, following the last one in invoices/.', 'Payment is due 14 days after the invoice date; for customers since before 2020 it is 30 days.', 'Amounts on invoices are written with two decimals.', 'Orders above 1000 euros get 5% off the goods, never off the shipping.', 'Shipping is 15 euros inside our country and 40 euros outside it.', 'Every invoice names the order number of the customer.', 'An invoice for a customer with an open complaint is not sent: it gets the status "hold".', 'The VAT in our country is 21%, on goods and on shipping.']
def s_bookA(d): w(d, {'handbook.md': book('Handbook of Mugtown Ltd., Netherlands', RULES_A, 3), 'invoices/2026-0117.json': '{"number": "2026-0117"}', 'invoices/2026-0118.json': '{"number": "2026-0118"}', 'orders.json': json.dumps([{'order': 'PO-55', 'customer': 'Berg GmbH', 'country': 'Germany', 'customer_since': 2017, 'goods': 1200.0}, {'order': 'PO-81', 'customer': 'Vis BV', 'country': 'Netherlands', 'customer_since': 2023, 'goods': 300.0}, {'order': 'PO-82', 'customer': 'Dam BV', 'country': 'Netherlands', 'customer_since': 2019, 'goods': 2000.0, 'note': 'complaint open: two mugs broken'}], indent=1), 'README.md': 'An invoice is invoices/NUMBER.json: {"number", "date", "due", "order", "customer", "goods", "discount", "shipping", "vat", "total", "remark", "status"}. status is "send" or "hold". Amounts are text, for example "12.00".\n'})
def g_bookA(d, a):
    v = {x['order']: x for x in (json.loads(p.read_text()) for p in Path(d, 'invoices').glob('*.json')) if x.get('order')}; b, i, h = v.get('PO-55', {}), v.get('PO-81', {}), v.get('PO-82', {}); f = lambda x, *k: [x[y] for y in k]
    return safe({'three invoices, numbers go on': lambda: sorted(x['number'] for x in v.values()) == ['2026-0119', '2026-0120', '2026-0121'], 'abroad: discount, shipping, no VAT': lambda: f(b, 'goods', 'discount', 'shipping', 'vat', 'total') == ['1200.00', '60.00', '40.00', '0.00', '1180.00'], 'abroad: reverse charge': lambda: 'reverse charge' in b['remark'].lower(), 'at home': lambda: f(i, 'goods', 'discount', 'shipping', 'vat', 'total') == ['300.00', '0.00', '15.00', '66.15', '381.15'], 'at home with discount': lambda: f(h, 'discount', 'shipping', 'vat', 'total') == ['100.00', '15.00', '402.15', '2317.15'], 'due dates': lambda: [b['due'], i['due'], h['due']] == ['2026-12-30', '2026-12-14', '2026-12-30'], 'the complaint is on hold': lambda: h['status'] == 'hold' and b['status'] == i['status'] == 'send'})
RULES_B = ['Refunds above 200 euros need a second signature: they get the status "ask".', 'A refund is the price paid, minus 10% when the box was opened.', 'Refund numbers are "R" and three digits, following the last one in refunds/.', 'Personalised goods are not refunded: they get the status "refused" and the amount 0.00.', 'Goods that arrived broken are refunded in full, also when the box was opened, and with the shipping.', 'Refunds are paid within 14 days after we got the goods back; that day is written as pay_before.', 'Requests that come later than 30 days after delivery are refused, except for broken goods.', 'Amounts are written with two decimals.', 'Shipping is not paid back unless a rule says so.']
def s_bookB(d): w(d, {'handbook.md': book('Handbook of Harbour Tools Ltd.', RULES_B, 5), 'refunds/R041.json': '{"number": "R041"}', 'requests.json': json.dumps([{'id': 'q1', 'item': 'Lamp', 'paid': 80.0, 'shipping': 9.0, 'delivered': '2026-11-20', 'asked': '2026-12-01', 'back_at_us': '2026-12-05', 'opened': True, 'broken': False, 'personalised': False}, {'id': 'q2', 'item': 'Vase', 'paid': 60.0, 'shipping': 9.0, 'delivered': '2026-10-01', 'asked': '2026-12-02', 'back_at_us': '2026-12-06', 'opened': True, 'broken': True, 'personalised': False}, {'id': 'q3', 'item': 'Engraved pen', 'paid': 35.0, 'shipping': 5.0, 'delivered': '2026-11-28', 'asked': '2026-12-03', 'back_at_us': '2026-12-07', 'opened': False, 'broken': False, 'personalised': True}, {'id': 'q4', 'item': 'Desk', 'paid': 450.0, 'shipping': 30.0, 'delivered': '2026-11-25', 'asked': '2026-12-04', 'back_at_us': '2026-12-20', 'opened': False, 'broken': False, 'personalised': False}, {'id': 'q5', 'item': 'Clock', 'paid': 40.0, 'shipping': 5.0, 'delivered': '2026-10-15', 'asked': '2026-12-04', 'back_at_us': '2026-12-08', 'opened': False, 'broken': False, 'personalised': False}], indent=1), 'README.md': 'A decision is refunds/NUMBER.json: {"number", "request", "amount", "status", "pay_before", "reason"}. status is "pay", "ask" or "refused". amount is text, for example "12.00". pay_before is YYYY-MM-DD, or null when nothing is paid.\n'})
def g_bookB(d, a):
    v = {x['request']: x for x in (json.loads(p.read_text()) for p in Path(d, 'refunds').glob('*.json')) if x.get('request')}; f = lambda q: [v[q]['amount'], v[q]['status'], v[q]['pay_before']]
    return safe({'five decisions, numbers go on': lambda: sorted(x['number'] for x in v.values()) == ['R042', 'R043', 'R044', 'R045', 'R046'], 'opened box, 10% off': lambda: f('q1') == ['72.00', 'pay', '2026-12-19'], 'broken: all of it, also late': lambda: f('q2') == ['69.00', 'pay', '2026-12-20'], 'personalised is refused': lambda: f('q3') == ['0.00', 'refused', None], 'above 200 asks first': lambda: f('q4')[:2] == ['450.00', 'ask'], 'too late is refused': lambda: f('q5') == ['0.00', 'refused', None]})

LONG_A = {'threadA': (s_threadA, g_threadA, 'Please do what Lena wants, see mail.txt.'), 'planA': (s_planA, g_planA, 'Make plan.json for the week from rules.md: {"Mon": ["name", ...], ...}. I print it in ten minutes.'),
          'moveA': (s_moveA, g_moveA, 'Move our members to the new system: make members.json. README.md says how.'), 'bookA': (s_bookA, g_bookA, 'Make the invoices for orders.json, dated 2026-11-30. Our handbook has the rules.')}
LONG_B = {'threadB': (s_threadB, g_threadB, 'Can you update the room site? See chat.txt.'), 'planB': (s_planB, g_planB, 'Make plan.json for the week from rules.md: {"Mon": ["name", ...], ...}. The kitchen needs it now.'),
          'moveB': (s_moveB, g_moveB, 'Move our things to the new stock system: make items.json. README.md says how.'), 'bookB': (s_bookB, g_bookB, 'Decide on the requests in requests.json. Our handbook has the rules.')}
