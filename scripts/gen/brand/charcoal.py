"""Dark mode: neutral grey instead of navy (21 Dec 2026, owner approved the idea).

Only rules whose selector mentions "dark" are touched (CSS files, <style> blocks in pages, CSS strings in JS):
1. Dark navy surfaces and borders (background, border, shadow, custom properties) keep their lightness but lose
   their blue tint (near-neutral charcoal). Header banners (the night-sky look), the streak card and rules for right/wrong marks keep theirs.
2. Pale lilac FILLED buttons (#a5b4fc-like backgrounds) become strong indigo, and dark text in the same rule
   or in a button-like rule becomes white. Lilac text and links are left alone (readable on dark grey).
Run from the repo root: python3 scripts/gen/brand/charcoal.py [--dry]
"""
import glob, re, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from indigo import to_oklch, from_oklch, lin_to_srgb, HEX, RGBA

KEEP_SEL = re.compile(r'dash-banner|sec-banner|page-hero|dash-hills|dash-snow|dash-ny|dash-count|sb-streak|winter|snow|firework|correct|wrong|right|good|bad|known|done|success|error|mark\b|highlight', re.I)
BTN_SEL = re.compile(r'btn|button|cta|choice|dash-act|#exam|start|tab|\.on\b|active|selected|aria-selected|pri\b|primary|submit|open|pill|chip|badge|go\b', re.I)
INDIGO, INDIGO_HOVER = "#5753e6", "#4a45d6"

def hexrgb(h):
    h = h if len(h) == 6 else ''.join(c*2 for c in h)
    return tuple(int(h[i:i+2], 16)/255 for i in (0, 2, 4))

def to_hex(rgb):
    return '#%02x%02x%02x' % tuple(round(min(1, max(0, lin_to_srgb(max(0, c))))*255) for c in rgb)

def classify(r, g, b):
    L, C, H = to_oklch(r, g, b)
    if L < 0.42 and 0.012 <= C <= 0.12 and 235 <= H <= 300: return "navy", L
    if L > 0.66 and C > 0.045 and 262 <= H <= 292: return "lilac", L
    return None, L

def rules(text):
    """Yield (selector, body_start, body_end) for simple CSS rules."""
    for m in re.finditer(r'([^{}]+)\{([^{}]*)\}', text):
        yield m.group(1), m.start(2), m.end(2)

def process(text):
    out = list(text); n = 0
    edits = []
    for sel, a, b in rules(text):
        if 'dark' not in sel: continue
        keep = bool(KEEP_SEL.search(sel))
        body = text[a:b]
        decls = body.split(';')
        pos = a; new_decls = []; lilac_bg = False
        for d in decls:
            prop = d.split(':', 1)[0].strip().lower() if ':' in d else ''
            is_text = prop in ('color', '-webkit-text-fill-color', 'fill', 'caret-color', 'text-decoration-color', 'outline', 'outline-color')
            def sub(m):
                nonlocal n, lilac_bg
                if m.re is HEX: rgb = hexrgb(m.group(1))
                else: rgb = tuple(int(m.group(i))/255 for i in (1, 2, 3))
                kind, L = classify(*rgb)
                if is_text or not kind: return m.group(0)
                if kind == "navy" and not keep:
                    n += 1
                    nv = to_hex(from_oklch(L, 0.005, 265))
                    if m.re is RGBA and m.group(4): r_, g_, b_ = (int(nv[i:i+2], 16) for i in (1, 3, 5)); return 'rgba(%d,%d,%d%s)' % (r_, g_, b_, m.group(4))
                    return nv
                if kind == "lilac" and prop.startswith('background'):
                    n += 1; lilac_bg = True
                    return INDIGO if L < 0.86 else INDIGO_HOVER
                return m.group(0)
            d2 = HEX.sub(sub, d); d2 = RGBA.sub(sub, d2)
            new_decls.append(d2)
        # dark text on a (now indigo) button -> white
        if lilac_bg or BTN_SEL.search(sel):
            for i, d in enumerate(new_decls):
                prop = d.split(':', 1)[0].strip().lower() if ':' in d else ''
                if prop != 'color': continue
                def tw(m):
                    nonlocal n
                    rgb = hexrgb(m.group(1)) if m.re is HEX else tuple(int(m.group(k))/255 for k in (1, 2, 3))
                    L, C, H = to_oklch(*rgb)
                    if L < 0.3 and (lilac_bg or 'dark' in sel): n += 1; return '#ffffff'
                    return m.group(0)
                if lilac_bg or re.search(r'#0[0-9a-f]{5}|#1[0-9a-f]{5}', d, re.I):
                    new_decls[i] = RGBA.sub(tw, HEX.sub(tw, d))
        nb = ';'.join(new_decls)
        if nb != body: edits.append((a, b, nb))
    for a, b, nb in reversed(edits): text = text[:a] + nb + text[b:]
    return text, n

if __name__ == '__main__':
    files = glob.glob('css/*.css') + ['index.html'] + glob.glob('pages/*.html') + glob.glob('articles/*.html') + glob.glob('js/*.js')
    total = 0
    for f in sorted(files):
        s = open(f, encoding='utf-8').read()
        t, n = process(s)
        if n:
            total += n; print(f, n)
            if '--dry' not in sys.argv: open(f, 'w', encoding='utf-8').write(t)
    print('changed', total)
