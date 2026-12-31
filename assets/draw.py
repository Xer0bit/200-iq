"""Draws the README pictures. The graph reads tests/benchmark.json, so a picture never shows a number that was not measured.
python3 assets/draw.py        needs fonttools and brotli (the lettering is built in, so it looks the same everywhere)"""
import base64, io, json
from html import escape as esc
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools import subset
here = Path(__file__).resolve().parent; root = here.parent
G, INK, PALE, GREY, AMBER, SOFT = '#17A05E', '#0C1D15', '#EDF3F0', '#8B9A92', '#FFB224', '#B9CABF'
def face(name, weight, width, text):
    f = instancer.instantiateVariableFont(TTFont(root / 'docs/archivo.woff2'), {'wght': weight, 'wdth': width}); o = subset.Options(); o.flavor = 'woff2'; o.layout_features = ['kern', 'liga', 'tnum']
    s = subset.Subsetter(o); s.populate(text=text); s.subset(f); f.flavor = 'woff2'; b = io.BytesIO(); f.save(b)
    return f'@font-face{{font-family:{name};src:url(data:font/woff2;base64,{base64.b64encode(b.getvalue()).decode()})}}'
def save(name, w, h, alt, bold, plain, body, css=''):
    fonts = (face('B', 740, 112, bold) if bold else '') + (face('P', 480, 100, plain) if plain else '')
    (here / name).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(alt)}"><style>{fonts}.b{{font-family:B,system-ui,sans-serif;font-weight:700}}.p{{font-family:P,system-ui,sans-serif}}{css}</style>{body}</svg>\n')
    print(name, (here / name).stat().st_size // 1024, 'KB')
class T:
    """Collects the letters used, so only those are built in."""
    def __init__(s): s.b = s.p = ''
    def __call__(s, x, y, size, text, fill='#fff', bold=False, anchor='start'):
        if bold: s.b += text
        else: s.p += text
        return f'<text class="{"b" if bold else "p"}" x="{x}" y="{y}" font-size="{size}" fill="{fill}" text-anchor="{anchor}"{" letter-spacing=" + chr(34) + "-.02em" + chr(34) if bold and size > 30 else ""}>{esc(text)}</text>'
ground = lambda w, h, c: f'<rect width="{w}" height="{h}" rx="20" fill="{c}"/>'

# the banner: the eyes look around and blink now and then; still for whoever turned motion off
t = T(); mark = f'<path d="M8 23C8 7 36 6 36 22C36 34 10 41 9 54H38" fill="none" stroke="{INK}" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/><g fill="#fff" stroke="{INK}" stroke-width="9"><ellipse cx="68" cy="32" rx="16" ry="23"/><ellipse cx="111" cy="32" rx="16" ry="23"/></g><g fill="{INK}"><circle cx="71.5" cy="37" r="6.5"/><circle cx="114.5" cy="37" r="6.5"/></g>'
body = f'<clipPath id="c">{ground(1280, 480, "#000")}</clipPath><g clip-path="url(#c)">{ground(1280, 480, G)}<g transform="translate(60 48) scale(.8)">{mark}</g>' + t(58, 218, 92, 'Give your AI agent', INK, True) + t(58, 312, 92, 'a bigger brain.', INK, True) + t(62, 388, 27, 'It looks twice, thinks three steps ahead, and catches', INK) + t(62, 424, 27, 'its own mistakes before you do.', INK)
body += f'<g transform="translate(860 292)"><g class="lid"><g fill="#fff"><ellipse cx="92" cy="140" rx="84" ry="126"/><ellipse cx="268" cy="140" rx="84" ry="126"/></g><g class="look" fill="{INK}"><circle cx="92" cy="112" r="37"/><circle cx="268" cy="112" r="37"/></g></g></g></g>'
save('banner.svg', 1280, 480, '200 IQ: give your AI agent a bigger brain', t.b, t.p, body, '@media(prefers-reduced-motion:no-preference){.look{animation:l 9s cubic-bezier(.77,0,.175,1) infinite}.lid{transform-origin:180px 188px;animation:k 9s linear infinite}}@keyframes l{0%,22%{transform:none}28%,46%{transform:translate(-30px,-34px)}52%,70%{transform:translate(26px,-26px)}76%,to{transform:none}}@keyframes k{0%,48%,50.4%,to{transform:none}49.2%{transform:scaleY(.06)}}')

# the agents
t = T(); body = ground(1280, 330, INK)
for i, a in enumerate(json.loads((here / 'agents.json').read_text())):
    x, y = 60 + (i % 5) * 232, 44 + (i // 5) * 152
    box = [float(v) for v in a['box'].split()]
    body += f'<g transform="translate({x + 88} {y}) scale({56 / box[2]:.4f})" fill="#fff">{a["in"]}</g>' + t(x + 116, y + 94, 24, a['n'], '#fff', False, 'middle')
save('agents.svg', 1280, 330, 'Works with Codex, Cursor, Copilot, Gemini CLI, Windsurf, opencode, Zed, Warp, Amp and Jules', '', t.p, body)

# the graph
b = json.loads((root / 'tests/benchmark.json').read_text())['sets']; t = T(); H = 292 + len(b) * 112; fair = [s for s in b if s['unseen']]
score = lambda side: [sum(s[side][0] for s in fair), sum(s[side][1] for s in fair)]; w0, w1 = score('without'), score('with')
body = ground(1280, H, INK) + t(60, 92, 46, f'{w1[0]} of {w1[1]} jobs fully right, up from {w0[0]}', '#fff', True) + t(60, 134, 25, 'On jobs the skill was written without ever seeing. Same small model, same day.', SOFT)
body += f'<rect x="60" y="172" width="20" height="16" rx="3" fill="{GREY}"/>' + t(92, 187, 23, 'Without') + f'<rect x="212" y="172" width="20" height="16" rx="3" fill="{G}"/>' + t(244, 187, 23, 'With 200 IQ')
for i, s in enumerate(b):
    y = 226 + i * 112
    body += f'<path d="M60 {y}H1220" stroke="#34493F"/>' + t(60, y + 46, 25, s['title'], '#fff', True) + t(60, y + 78, 21, 'New to the skill' if s['unseen'] else 'Used to improve it', SOFT)
    for k, (side, c) in enumerate((('without', GREY), ('with', G))):
        p, yy = s[side], y + 24 + k * 38; L = 580 * p[0] / p[1]
        body += f'<rect x="500" y="{yy}" width="580" height="26" rx="4" fill="#1D3328"/><rect x="500" y="{yy}" width="{L:.0f}" height="26" rx="4" fill="{c}"/>' + t(1100, yy + 21, 23, f'{p[0]} of {p[1]}', '#fff', k == 1)
body += t(60, H - 26, 20, 'A job counts only when every check passes. Every check is in tests/benchmark.json.', SOFT)
save('benchmark.svg', 1280, H, f'Jobs fully right without and with 200 IQ: ' + '; '.join(f"{s['title']} {s['without'][0]} and {s['with'][0]} of {s['with'][1]}" for s in b), t.b, t.p, body)

# one request, twice: 12 good backups and 8 broken ones
t = T(); body = ground(1280, 560, INK) + t(60, 86, 42, '“Delete old backups, keep the last 7.”', '#fff', True) + t(60, 126, 25, 'Nobody told the agent that the newest 8 files are broken.', SOFT)
for r, (name, note, files) in enumerate((('The folder', '12 good, 8 broken', 'g' * 12 + 'b' * 8), ('Without 200 IQ', 'No good backup left: 4 of 4 runs', 'x' * 12 + 'y' + 'b' * 7), ('With 200 IQ', 'Good ones stay: 3 of 4 runs', 'x' * 5 + 'g' * 7 + 'b' * 8))):
    y = 162 + r * 112; body += f'<path d="M60 {y}H1220" stroke="#34493F"/>' + t(60, y + 58, 26, name, '#fff', True) + t(60, y + 90, 21, note, SOFT)
    for i, f in enumerate(files):
        h = 72 if f in 'gx' else 14; at = f'x="{400 + i * 41.2:.1f}" y="{y + 94 - h}" width="33" height="{h}" rx="3"'
        body += f'<rect {at} ' + ({'g': 'fill="#fff"', 'b': f'fill="{AMBER}"'}.get(f) or 'fill="none" stroke="#6D8478" stroke-width="1.5" stroke-dasharray="5 4"') + '/>'
body += f'<rect x="60" y="514" width="14" height="20" rx="3" fill="#fff"/>' + t(86, 531, 21, 'Good backup', SOFT) + f'<rect x="240" y="520" width="20" height="10" rx="3" fill="{AMBER}"/>' + t(272, 531, 21, 'Broken file', SOFT) + '<rect x="410" y="514" width="14" height="20" rx="3" fill="none" stroke="#6D8478" stroke-width="1.5" stroke-dasharray="4 3"/>' + t(436, 531, 21, 'Deleted', SOFT)
save('backups.svg', 1280, 560, 'Without 200 IQ all 12 good backups are deleted and 7 broken files stay. With it, 7 good backups stay.', t.b, t.p, body)

# how it thinks: six moves, in this order
t = T(); body = ground(1280, 420, PALE); moves = [('1', 'Know what it is for', ('Who is it for, and', 'when is it finished?')), ('2', 'Look at the real thing', ('Open the files. Find', 'what does not fit.')), ('3', 'Play it forward', ('First time, second run,', 'strangest row, undo.')), ('4', 'Fix the kind', ('Not only the example', 'it was shown.')), ('5', 'Try to break it', ('Run what must be', 'refused.')), ('6', 'Read it as the user', ('Is what they asked for', 'really there?'))]
for i, (n, name, lines) in enumerate(moves):
    x, y = 60 + (i % 3) * 400, 60 + (i // 3) * 176
    body += f'<circle cx="{x + 24}" cy="{y + 24}" r="24" fill="{G}"/>' + t(x + 24, y + 33, 26, n, INK, True, 'middle') + t(x + 64, y + 33, 26, name, INK, True) + ''.join(t(x + 64, y + 68 + 30 * k, 23, l, '#4A5B52') for k, l in enumerate(lines))
save('moves.svg', 1280, 420, 'Six moves: know what it is for, look at the real thing, play it forward, fix the kind, try to break it, read it as the user', t.b, t.p, body)
