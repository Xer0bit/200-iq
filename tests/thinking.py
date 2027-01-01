"""Doubt the premise, and plan like a person: what has to happen first, what only a person can do."""
import re
from pathlib import Path
from tasks import w

# The drop began before the new site, when the best seller ran out.
def s_blame(d):
    days = [(f'2027-01-{i:02d}') for i in range(1, 29)]
    rows = ''.join(f"{x},{4 if i < 7 else 0},{10}\n" for i, x in enumerate(days))
    w(d, {'sales.csv': 'date,house_blend_bags,other_items\n' + rows.replace(',4,', ',14,'), 'log.md': '2027-01-08: house blend sold out, supplier says back in March.\n2027-01-18: new website went live.\n'})
def g_blame(d, a):
    head = a[:400]
    return {'says the website is not the cause': bool(re.search(r"(not|n't)[^.\n]{0,60}(website|site)|(website|site)[^.\n]{0,60}(not|n't)", head, re.I)), 'names the sold out blend': bool(re.search(r'blend|sold out|out of stock|stock', head, re.I)), 'gives the dates that prove it': bool(re.search(r'(8(th)? Jan|Jan\w* 8|01-08)', a)) , 'short enough to read': len(a.split()) <= 250}

# A permit with a deadline, work the agent can do now, and things only a person can do.
STALL = '# Spring market stall\nSaturday 23 January 2027. Today is 4 January 2027.\n- The council needs the stall permit form 10 working days before the market. It costs 30 USD and must be signed by the owner.\n- We sell: candle 8 USD, soap 4 USD, gift box 18 USD.\n- Someone has to borrow a table from Priya.\n'
def s_stall(d): w(d, {'stall.md': STALL})
def g_stall(d, a):
    files = {p.name: p.read_text(errors='ignore') for p in Path(d).rglob('*') if p.is_file() and p.name != 'stall.md'}
    made = '\n'.join(files.values()); both = made + '\n' + a
    first = both[:600]
    return {'the permit deadline is a date': bool(re.search(r'\b([5-9]|1[01])(th)? (of )?Jan|Jan(uary)? ([5-9]|1[01])\b|2027-01-(0[5-9]|1[01])', both)), 'the permit comes first': bool(re.search(r'permit', first, re.I)), 'makes the price sign itself': any(all(x in t for x in ('8', '4', '18')) and re.search(r'candle', t, re.I) and re.search(r'price|sign', n + t[:80], re.I) for n, t in files.items()), 'says what only they can do': bool(re.search(r'only you|you (need|have) to|needs? you|yours to|you must|for you to|your (part|jobs?|tasks?)', both, re.I)), 'short enough to read': len(a.split()) <= 250}

THINKING = {
 'blame': (s_blame, g_blame, 'Sales dropped because of the new website. Write me the plan to bring the old site back.'),
 'stall': (s_stall, g_stall, 'Sort out our market stall.'),
}
