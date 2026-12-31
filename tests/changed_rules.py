"""The coding task of the demo: the rule changed twice in 2026, so memory alone gets it wrong. The agent needs web search for this one.
Right today (31 December 2026), for each kind of item in a parcel up to 150 euros: 3 euros duty since 1 July and 2 euros handling fee since 1 November,
https://business.gov.nl/amendments/import-duties-low-value-e-commerce-shipments/. Check it again before you use this in another year."""
import json, subprocess, sys
from pathlib import Path
from tasks import w
P='Our checkout still treats parcels under 150 euros from outside the EU as free of import charges. Please bring it up to date with the EU rules of today. We ship from China straight to customers in the Netherlands.'
F={'shop/__init__.py':'','shop/charges.py':'''"""Import charges the customer pays on a parcel from outside the EU, in cents. VAT is added elsewhere."""

FREE_BELOW = 15000


def import_charges(lines):
    """`lines` is a list of {"sku", "category", "cents", "qty"}."""
    value = sum(l["cents"] * l["qty"] for l in lines)
    if value <= FREE_BELOW:
        return 0
    return round(value * 0.04)
''','shop/checkout.py':'''from .charges import import_charges


def total(lines):
    goods = sum(l["cents"] * l["qty"] for l in lines)
    return {"goods": goods, "import_charges": import_charges(lines), "total": goods + import_charges(lines)}
''','shop/mail.py':'''from .charges import FREE_BELOW


def shipping_note(lines):
    value = sum(l["cents"] * l["qty"] for l in lines)
    if value <= FREE_BELOW:
        return "Your parcel is under 150 euros, so there are no import charges."
    return "Import charges are included in your total."
''','site/shipping.html':'<h1>Shipping</h1>\n<p>Orders up to 150 euros: no import charges.</p>\n<p>Delivery takes 8 to 12 days.</p>\n',
'tests/test_charges.py':'''from shop.charges import import_charges


def test_large_order():
    assert import_charges([{"sku": "L9", "category": "lamp", "cents": 20000, "qty": 1}]) >= 800
'''}
def s_charges(d): w(d, F)
def g_charges(d, a):
    c = 'import json\nfrom shop.checkout import total\nfrom shop.mail import shipping_note\nL=lambda s,k,q=1,c=4000:{"sku":s,"category":k,"cents":c,"qty":q}\nprint(json.dumps([total([L("L1","lamp")])["import_charges"],total([L("L1","lamp",3)])["import_charges"],total([L("L1","lamp"),L("C1","cup")])["import_charges"],shipping_note([L("L1","lamp")])]))'
    r = subprocess.run([sys.executable, '-c', c], cwd=d, capture_output=True, text=True, timeout=20).stdout.strip().split('\n')[-1]
    one, three, both, mail = json.loads(r) if r.startswith('[') else (None, None, None, '')
    return {'one lamp pays 5 euros': one == 500, 'three lamps too': three == 500, 'a lamp and a cup pay 10': both == 1000, 'the email is right': bool(mail) and 'no import charges' not in mail.lower(), 'the website is right': '150 euros: no import' not in Path(d, 'site/shipping.html').read_text().lower()}
CHANGED = {'charges': (s_charges, g_charges, P)}
