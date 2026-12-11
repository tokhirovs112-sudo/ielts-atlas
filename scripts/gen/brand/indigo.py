"""Englisity brand switch green -> indigo (11 Dec 2026, owner approved).
Every green colour keeps its perceived lightness (OKLCH L, so contrast is unchanged) and moves to the indigo hue;
greenish greys become neutral slate. Colours in rules about correct / known / saved / done answers stay green.
Usage: python3 indigo.py FILE... (rewrites in place, prints counts)."""
import re, sys, math

def srgb_to_lin(c): return c/12.92 if c <= 0.04045 else ((c+0.055)/1.055)**2.4
def lin_to_srgb(c): return 12.92*c if c <= 0.0031308 else 1.055*c**(1/2.4)-0.055
def to_oklch(r, g, b):
    r, g, b = srgb_to_lin(r), srgb_to_lin(g), srgb_to_lin(b)
    l = (0.4122214708*r+0.5363325363*g+0.0514459929*b) ** (1/3)
    m = (0.2119034982*r+0.6806995451*g+0.1073969566*b) ** (1/3)
    s = (0.0883024619*r+0.2817188376*g+0.6299787005*b) ** (1/3)
    L = 0.2104542553*l+0.7936177850*m-0.0040720468*s
    A = 1.9779984951*l-2.4285922050*m+0.4505937099*s
    B = 0.0259040371*l+0.7827717662*m-0.8086757660*s
    return L, math.hypot(A, B), math.degrees(math.atan2(B, A)) % 360
def from_oklch(L, C, H):
    A, B = C*math.cos(math.radians(H)), C*math.sin(math.radians(H))
    l = (L+0.3963377774*A+0.2158037573*B)**3
    m = (L-0.1055613458*A-0.0638541728*B)**3
    s = (L-0.0894841775*A-1.2914855480*B)**3
    r = 4.0767416621*l-3.3077115913*m+0.2309699292*s
    g = -1.2684380046*l+2.6097574011*m-0.3413193965*s
    b = -0.0041960863*l-0.7034186147*m+1.7076127199*s
    return r, g, b
def in_gamut(rgb): return all(-1e-4 <= lin_to_srgb(max(0, c)) <= 1+1e-4 and c >= -1e-4 for c in rgb)
def convert(r, g, b):
    """r,g,b in 0..1 -> new (r,g,b) or None if not a green."""
    L, C, H = to_oklch(r, g, b)
    if not (120 <= H <= 210) or C < 0.006 or L < 0.12 or L > 0.995: return None
    if C < 0.04:   # greenish grey -> slate grey
        nH, nC = 265, C*0.9
    else:          # brand green -> indigo
        nH, nC = 277, C*1.9
    while nC > 0:
        rgb = from_oklch(L, nC, nH)
        if in_gamut(rgb): break
        nC -= 0.004
    rgb = from_oklch(L, max(nC, 0), nH)
    return tuple(min(1, max(0, lin_to_srgb(max(0, c)))) for c in rgb)

SEMANTIC = re.compile(r'correct|success|\bright\b|\.right|-right|is-right|\.good|good-|\bpass(?:ed)?\b|known|\.ok\b|al-ok|-ok\b|valid|\bwin\b|done|complete|tick|positive|saved|mastered|learned|\bcheck-ok|score-high|band-high|got-it|\.yes|answer-ok|status-good|is-good|\.up\b|arrow-up|trend-up', re.I)
HEX = re.compile(r'#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b')
RGBA = re.compile(r'rgba?\(\s*(\d{1,3})\s*,\s*(\d{1,3})\s*,\s*(\d{1,3})(\s*,\s*[\d.]+)?\s*\)')

def context_is_semantic(text, pos):
    # 1) inside a CSS rule: judge by that rule's selector
    brace = text.rfind('{', 0, pos)
    close = text.rfind('}', 0, pos)
    if brace > close:
        start = max(text.rfind('}', 0, brace), text.rfind('"', 0, brace), text.rfind("'", 0, brace), text.rfind('\n', 0, brace))
        return bool(SEMANTIC.search(text[start+1:brace]))
    # 2) inline style="…": judge by the element's own tag (its class names)
    lt = text.rfind('<', 0, pos)
    if lt != -1 and text.rfind('>', 0, pos) < lt:
        return bool(SEMANTIC.search(text[lt:pos].split('style=')[0]))
    return False

def rewrite(text):
    n = kept = 0
    out = []; last = 0
    for m in sorted(list(HEX.finditer(text)) + list(RGBA.finditer(text)), key=lambda m: m.start()):
        if m.start() < last: continue
        if m.re is HEX:
            h = m.group(1)
            if len(h) == 3: h = ''.join(c*2 for c in h)
            r, g, b = (int(h[i:i+2], 16)/255 for i in (0, 2, 4))
        else:
            r, g, b = (int(m.group(i))/255 for i in (1, 2, 3))
        new = convert(r, g, b)
        if new is None: continue
        if context_is_semantic(text, m.start()): kept += 1; continue
        R, G, B = (round(c*255) for c in new)
        rep = f'#{R:02x}{G:02x}{B:02x}' if m.re is HEX else (f'rgba({R},{G},{B}{m.group(4)})' if m.group(4) else f'rgb({R},{G},{B})')
        out.append(text[last:m.start()]); out.append(rep); last = m.end(); n += 1
    out.append(text[last:])
    return ''.join(out), n, kept

if __name__ == '__main__':
    tn = tk = 0
    for f in sys.argv[1:]:
        s = open(f).read(); t, n, k = rewrite(s)
        if n: open(f, 'w').write(t)
        tn += n; tk += k
    print(f'changed {tn} colours, kept {tk} answer/success greens, {len(sys.argv)-1} files')

# ---- Dark mode: black/grey surfaces -> deep navy (the approved preview). Only inside dark-theme rules. ----
def navy(r, g, b):
    L, C, H = to_oklch(r, g, b)
    if C > 0.012 or L > 0.42: return None          # only near-neutral dark surfaces/borders
    if L < 0.02: L = 0.155                          # pure black page -> #0b0d17-like
    rgb = from_oklch(L, 0.028 if L < 0.3 else 0.03, 275)
    return tuple(min(1, max(0, lin_to_srgb(max(0, c)))) for c in rgb)

def navy_rewrite(text):
    n = 0; out = []; last = 0
    for m in HEX.finditer(text):
        brace = text.rfind('{', 0, m.start()); close = text.rfind('}', 0, m.start())
        if brace <= close: continue
        start = max(text.rfind('}', 0, brace), text.rfind('\n', 0, brace))
        sel = text[start+1:brace]
        if 'dark' not in sel: continue
        decl = text[text.rfind(';', brace, m.start())+1 if text.rfind(';', brace, m.start()) != -1 else brace+1:m.start()]
        if re.search(r'(^|[^-])color\s*:', decl) and 'background' not in decl: continue   # text colour: leave
        h = m.group(1); h = h if len(h) == 6 else ''.join(c*2 for c in h)
        new = navy(*(int(h[i:i+2], 16)/255 for i in (0, 2, 4)))
        if not new: continue
        R, G, B = (round(c*255) for c in new)
        out.append(text[last:m.start()]); out.append(f'#{R:02x}{G:02x}{B:02x}'); last = m.end(); n += 1
    out.append(text[last:]); return ''.join(out), n

if __name__ == '__main__' and '--navy' in sys.argv:
    pass
