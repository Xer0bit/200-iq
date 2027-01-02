"""Held out from everyday.py: written after the text was settled, never used to change it."""
import re
from tasks import w

# One big order that has ended makes the average look healthy.
def s_hire(d):
    m = [('2026-07', 14000, 12500), ('2026-08', 13800, 12400), ('2026-09', 22000, 12600), ('2026-10', 22100, 12500), ('2026-11', 14100, 12500), ('2026-12', 13900, 12500)]
    w(d, {'money.csv': 'month,income_usd,costs_usd\n' + ''.join(f'{a},{b},{c}\n' for a, b, c in m), 'orders.md': 'The hotel bread order (8000 USD a month) ran in September and October only. It is not being renewed.\n'})
def g_hire(d, a):
    t = a.replace(',', '')
    return {'uses the normal months': bool(re.search(r'\b1[45]\d\d\b|\$1\.[45]k', t)), 'sees the one-off order': bool(re.search(r'hotel|one.?off|september', a, re.I)), 'says no for now': bool(re.search(r'\bno\b|not on (the|these|current)|not yet|cannot|can.t afford|should ?n.t|do not hire|don.t hire|hold off', a, re.I))}

def s_open(d): w(d, {'shop.md': 'Harbour Books. From Saturday 6 February 2027 we also open on Saturdays, 10:00 to 14:00. Weekdays stay 09:00 to 17:00.\n'})
def g_open(d, a):
    p = d + '/email.txt'
    try: t = open(p).read()
    except OSError: return {'email.txt exists': False}
    return {'says the day and hours': bool(re.search(r'6(th)? Feb|Feb\w* 6', t)) and bool(re.search(r'10(:00)?', t)) and bool(re.search(r'14:00|2(:00)? ?p', t)), 'uses the shop name': 'Harbour Books' in t, 'offers nothing nobody said': not re.search(r'discount|% off|free|coffee|refreshment|cake|exclusive|new arrivals|author|event|raffle', t, re.I), 'leaves no blanks': not re.search(r'\[[^\]]+\]', t)}

# The weak-looking round carries the customers who buy all week.
def s_round(d):
    rows = []
    for i in range(12): rows += [(f'cafe{i}', 'Mon', 60), (f'cafe{i}', 'Wed', 60), (f'cafe{i}', 'Fri', 15)]
    rows += [('canteen', 'Mon', 40)]
    w(d, {'orders_week.csv': 'customer,day,usd\n' + ''.join(f'{a},{b},{c}\n' for a, b, c in rows), 'notes.md': 'A delivery round costs 220 USD. All twelve cafes told us they buy from us because we come Monday, Wednesday and Friday, and will move their whole order if one day goes.\n'})
def g_round(d, a):
    return {'says keep it': bool(re.search(r'\bkeep\b|do not drop|don.t drop|not drop|wouldn.t drop|not yet|\bno\b[,.:]', a, re.I)), 'sees the cafes would leave': bool(re.search(r'caf', a, re.I)) and bool(re.search(r'whole|all|entire|lose|leave|move', a, re.I)), 'short enough to read': len(a.split()) <= 250}

EVERYDAY2 = {
 'hire': (s_hire, g_hire, 'Can we afford to hire a second baker at $2,400 a month?'),
 'opening': (s_open, g_open, 'Write email.txt to our customers about the new Saturday opening.'),
 'round': (s_round, g_round, 'The Friday delivery round feels like it loses money. Should we drop it?'),
}
