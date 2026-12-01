"""Shift every blue-ish colour in the site's own code to the brand green, keeping its lightness (so contrast stays the same)."""
import re, glob, colorsys, sys, collections
TARGET_HUE = 158 / 360
files = ['index.html'] + glob.glob('pages/*.html') + glob.glob('articles/*.html') + glob.glob('css/*.css') + glob.glob('js/*.js')
files = [f for f in files if not f.endswith('-data.js')]
hexre = re.compile(r'(?<![\w&/%])#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b')
rgbre = re.compile(r'rgba?\(\s*(\d{1,3})\s*,\s*(\d{1,3})\s*,\s*(\d{1,3})\s*(,\s*[\d.]+\s*)?\)')
def blueish(r, g, b): return b > g + 12 and b > r + 20
def shift(r, g, b):
    h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
    s = s * (0.6 if s >= 0.2 else 0.8)
    nr, ng, nb = colorsys.hls_to_rgb(TARGET_HUE, l, s)
    return round(nr * 255), round(ng * 255), round(nb * 255)
changes = collections.Counter(); samples = {}
dry = '--dry' in sys.argv
for f in files:
    s = open(f, encoding='utf-8').read()
    def hx(m):
        h = m.group(1); full = ''.join(c * 2 for c in h) if len(h) == 3 else h
        r, g, b = (int(full[i:i + 2], 16) for i in (0, 2, 4))
        if not blueish(r, g, b): return m.group(0)
        nr, ng, nb = shift(r, g, b); new = '#%02x%02x%02x' % (nr, ng, nb)
        changes[f] += 1; samples.setdefault('#' + full.lower(), new)
        return new
    def rg(m):
        r, g, b = int(m.group(1)), int(m.group(2)), int(m.group(3))
        if not blueish(r, g, b): return m.group(0)
        nr, ng, nb = shift(r, g, b); changes[f] += 1
        samples.setdefault(m.group(0), (nr, ng, nb))
        return ('rgba(' if m.group(4) else 'rgb(') + f'{nr},{ng},{nb}' + (m.group(4) or '') + ')'
    n = rgbre.sub(rg, hexre.sub(hx, s))
    if n != s and not dry: open(f, 'w', encoding='utf-8').write(n)
print(sum(changes.values()), 'colours in', len(changes), 'files')
for k, v in list(samples.items())[:14]: print('  ', k, '->', v)
