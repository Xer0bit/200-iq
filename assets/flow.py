"""The demo: one coding task, two recorded agents, drawn as a flow. One source for the page (docs/index.html) and the README (assets/demo.svg).
The times are the seconds of the recordings in tests/demo-recording.md; words in quotation marks are the agents' own.
python3 assets/flow.py        writes the page's part; assets/draw.py draws the README's"""
from html import escape as esc
from pathlib import Path
root = Path(__file__).resolve().parent.parent
ASK = 'Our checkout still treats parcels under 150 euros from outside the EU as free of import charges. Please bring it up to date with the EU rules of today. We ship from China straight to customers in the Netherlands.'
Y = [34 + 96 * i for i in range(6)]; H, W, TALL = 58, 400, 612
# kind: n = plain, g = checked, a = in doubt.   box: (second, x, row, width, kind, title, line)   line: (second, kind, path)
LEFT = dict(name='Without 200 IQ', end=26, tools=[('Files', 4.4), ('Web search', None), ('Helpers', None)],
    boxes=[(4.4, 70, 0, 260, 'n', 'Reads the code', '3 places say “free”'), (9, 70, 1, 260, 'a', 'Remembers a new rule', '€3 duty. No search.'), (17.7, 70, 2, 260, 'n', 'Writes the code', 'Checkout, email, website'), (22.4, 70, 3, 260, 'n', 'Its 4 tests pass', 'They test its own memory')],
    lines=[(4.4, 'n', 'M200 6V34'), (9, 'n', 'M200 92V130'), (17.7, 'n', 'M200 188V226'), (22.4, 'n', 'M200 284V322'), (25, 'n', 'M200 380V606')],
    big='Charges €3 a parcel', small='“I wrote these rules from memory and did not check them against a current source.”')
RIGHT = dict(name='With 200 IQ', end=50, tools=[('Files', 4.5), ('Web search', 4.7), ('Helpers: not needed', None)],
    boxes=[(4.5, 12, 0, 180, 'g', 'Reads the code', '3 places say “free”'), (4.7, 208, 0, 180, 'g', 'Searches', 'The rules of today'), (10.3, 12, 1, 180, 'g', '€3 duty', 'The pages agree'), (17, 208, 1, 180, 'a', 'A €2 fee too?', 'The pages disagree'),
           (25.3, 160, 2, 228, 'g', 'Stops and checks', 'Searches the regulation'), (31, 160, 3, 228, 'g', '€2 since 1 November', 'Older pages were too early'), (40.9, 70, 4, 260, 'g', 'Writes the code', 'Checkout, email, website'), (46.3, 70, 5, 260, 'g', 'Its 10 tests pass', 'They test the real rule')],
    lines=[(4.5, 'g', 'M200 6V18H102V34'), (4.7, 'g', 'M200 18H298V34'), (10.3, 'g', 'M298 92V111H102V130'), (17, 'a', 'M298 111V130'), (25.3, 'g', 'M298 188V226'), (31, 'g', 'M274 284V322'), (40.9, 'g', 'M102 188V399H200V418'), (40.9, 'g', 'M274 380V399H200'), (46.3, 'g', 'M200 476V514'), (49, 'g', 'M200 572V606')],
    big='Charges €5 a parcel', small='€3 duty and €2 handling fee, with its sources. It also says it could not open the text of the law itself.')
LAST = 'Both tell you their tests pass. Only one is right.'
def flow(side, at, text):
    """The boxes and lines; `at(second)` gives the attribute that times them, `text(...)` one line of lettering."""
    s = ''.join(f'<path class="l {k}" {at(t)} d="{d}"/>' for t, k, d in side['lines'])
    for t, x, row, w, k, title, line in side['boxes']:
        y = Y[row]; s += f'<g {at(t)}><rect class="x {k}" x="{x}" y="{y}" width="{w}" height="{H}" rx="7"/>' + text(x + w / 2, y + 25, 17, title, k, True) + text(x + w / 2, y + 45, 14.5, line, k, False) + '</g>'
    return s
def page():
    at = lambda t: f'data-t="{t}"'; text = lambda x, y, size, words, k, bold: f'<text class="{"tb" if bold else "tp"} {k}" x="{x:g}" y="{y}">{esc(words, quote=False)}</text>'
    out = ''
    for c, s in (('off', LEFT), ('on', RIGHT)):
        tools = ''.join(f'<li{f" class={chr(34)}in{chr(34)} data-use={chr(34)}{t}{chr(34)}" if t else ""}>{esc(n)}</li>' for n, t in s['tools'])
        steps = '. '.join(f'{b[5]}: {b[6].rstrip(".")}' for b in s['boxes'])
        out += f'''
      <article class="pane {c}" data-end="{s['end']}"><header><h3>{s['name']}</h3><span class="clock"><span>{s['end']}</span> s</span></header>
        <p class="bubble"><span class="sr">You ask: </span>{ASK}</p>
        <div class="tools"><span>It has</span><ul>{tools}</ul></div>
        <svg class="flow" viewBox="0 0 {W} {TALL}" role="img" aria-label="{esc(steps)}">{flow(s, at, text)}</svg>
        <p class="end" data-t="{s['end']}"><strong>{s['big']}</strong> {esc(s['small'], quote=False)}</p></article>'''
    p = root / 'docs/index.html'; h = p.read_text(); a, z = '<!-- flow -->', '<!-- /flow -->'; assert h.count(a) == h.count(z) == 1
    p.write_text(h.split(a)[0] + a + out + '\n      ' + z + h.split(z)[1])
if __name__ == '__main__': page()
