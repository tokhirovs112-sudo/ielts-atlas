"""Contrast audit: find text that is hard to read (WCAG contrast below 3:1) on every page and in key interactive states."""
import importlib.util, sys, glob, json
spec = importlib.util.spec_from_file_location('ts', 'tests/test-site.py'); ts = importlib.util.module_from_spec(spec); spec.loader.exec_module(ts)
from playwright.sync_api import sync_playwright

CONTRAST_JS = r"""(limit) => {
  const p = s => (s.match(/[\d.]+/g) || []).map(Number);
  const lum = ([r, g, b]) => { const f = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }; return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b); };
  const ratio = (a, b) => { const A = lum(a), B = lum(b); return (Math.max(A, B) + 0.05) / (Math.min(A, B) + 0.05); };
  const blend = (top, under) => { const a = top[3] === undefined ? 1 : top[3]; return [0, 1, 2].map(i => top[i] * a + under[i] * (1 - a)); };
  function bgOf(el) {
    const stack = [];
    for (let e = el; e; e = e.parentElement) {
      const c = getComputedStyle(e);
      if (c.backgroundImage && c.backgroundImage !== 'none' && !/url\(/.test(c.backgroundImage)) {
        // gradient: approximate with its first colour stop
        const m = c.backgroundImage.match(/rgba?\([^)]+\)/);
        if (m) { const col = p(m[0]); stack.push(col.length === 3 ? [...col, 1] : col); if ((col[3] ?? 1) >= 0.95) break; }
      }
      const col = p(c.backgroundColor);
      if (col.length >= 3) { const a = col.length > 3 ? col[3] : 1; if (a > 0) { stack.push([col[0], col[1], col[2], a]); if (a >= 0.95) break; } }
    }
    let base = document.documentElement.dataset.theme === 'dark' ? [17, 27, 26] : [255, 255, 255];
    for (let i = stack.length - 1; i >= 0; i--) base = blend(stack[i], base);
    return base;
  }
  const out = [], seen = new Set();
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  let n;
  while ((n = walker.nextNode())) {
    const el = n.parentElement;
    if (!el || seen.has(el) || !n.nodeValue.trim()) continue;
    seen.add(el);
    if (el.closest('script,style,noscript,svg,option,[aria-hidden=true],.sr-only')) continue;
    const r = el.getBoundingClientRect(); if (!r.width || !r.height) continue;
    let hidden = false;
    for (let e = el; e; e = e.parentElement) { const c = getComputedStyle(e); if (e.hidden || c.display === 'none' || c.visibility === 'hidden' || +c.opacity < 0.15) { hidden = true; break; } }
    if (hidden) continue;
    const c = getComputedStyle(el);
    const fg = p(c.color); if (fg.length < 3) continue;
    const bg = bgOf(el);
    const col = fg.length > 3 ? blend(fg, bg) : fg;
    // disabled controls are allowed to be faint
    if (el.closest('button:disabled, input:disabled, select:disabled, [aria-disabled=true]')) continue;
    const cr = ratio(col, bg);
    if (cr < limit) {
      const key = el.tagName + '.' + [...el.classList].slice(0, 2).join('.');
      if (out.some(o => o.startsWith(key + ' '))) continue;
      out.push(key + (el.id ? '#' + el.id : '') + ' "' + n.nodeValue.trim().replace(/\s+/g, ' ').slice(0, 30) + '" ' + cr.toFixed(2) + ' fg=' + col.map(Math.round) + ' bg=' + bg.map(Math.round));
    }
  }
  return out.slice(0, 15);
}"""

def run(dark, device='Galaxy S8', limit=3.0):
    srv, ts.BASE = ts.start_server()
    found = {}
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        d = {k: v for k, v in pw.devices[device].items() if k != 'default_browser_type'}
        ctx = b.new_context(**d, service_workers='block')
        if dark: ctx.add_init_script("try{localStorage.setItem('englisity-theme','dark')}catch(e){}")
        page = ctx.new_page(); ts.watch(page)
        def scan(label):
            r = page.evaluate(CONTRAST_JS, limit)
            if r: found[label] = r
        def go(path, w=500):
            page.goto(ts.BASE + path, wait_until='load'); page.wait_for_timeout(w)
        for p in ['index.html'] + sorted(glob.glob('pages/*.html')) + sorted(glob.glob('articles/*.html')):
            go(p, 400); scan(p)
        # Interactive states
        for slug in ts.READING_TESTS:
            go(f'pages/{slug}.html')
            try:
                ts.choose_practice_mode(page); scan(f'{slug} practice')
                page.click('#checkAnswers'); page.wait_for_timeout(300)
                if page.query_selector('#submitAnyway') and page.is_visible('#submitAnyway'): page.click('#submitAnyway'); page.wait_for_timeout(300)
                scan(f'{slug} submitted')
            except Exception as e: found[f'{slug} ERROR'] = [str(e)[:200]]
        for slug in ts.LISTENING_TESTS:
            go(f'pages/{slug}.html')
            try:
                page.click('#practice'); page.wait_for_timeout(400); scan(f'{slug} practice')
                page.evaluate("document.getElementById('submit') && document.getElementById('submit').click()"); page.wait_for_timeout(500); scan(f'{slug} checked')
            except Exception as e: found[f'{slug} ERROR'] = [str(e)[:200]]
        go('pages/speaking.html#part1'); page.locator('.topic-button').first.click(); page.wait_for_timeout(300); scan('speaking topic')
        page.locator('.practise-question').first.click(); page.wait_for_timeout(300); scan('speaking practice')
        go('pages/speaking.html#mock/1'); scan('mock start')
        page.uncheck('#mockRecord'); page.click('#mockBegin'); page.wait_for_timeout(300); page.click('#mockNext'); page.wait_for_timeout(200); scan('mock question')
        for _ in range(30):
            if page.query_selector('#mockNotes'): break
            page.click('#mockNext'); page.wait_for_timeout(80)
        scan('mock cue card')
        go('pages/writing.html#task1/australia-reservoir-levels', 600); scan('writing task1')
        go('pages/writing.html#task2/climate', 600); scan('writing task2')
        for tab in ['today', 'topics', 'flashcards', 'quiz', 'words']:
            go('pages/vocabulary.html#' + tab, 400); scan('vocab ' + tab)
        go('pages/vocabulary.html#quiz', 400)
        try:
            page.locator('#quizArea button').first.click(); page.wait_for_timeout(200)
            chk = page.query_selector('#quizArea button:has-text("Check")')
            if chk: chk.click(); page.wait_for_timeout(200)
            scan('vocab quiz answered')
        except Exception as e: found['vocab quiz ERROR'] = [str(e)[:200]]
        go('articles/sleep.html', 500)
        try:
            page.click('text=Start article quiz'); page.wait_for_timeout(400); scan('article quiz')
        except Exception as e: found['article quiz ERROR'] = [str(e)[:200]]
        b.close()
    srv.shutdown()
    return found

if __name__ == '__main__':
    dark = len(sys.argv) > 1 and sys.argv[1] == 'dark'
    limit = float(sys.argv[2]) if len(sys.argv) > 2 else 3.0
    res = run(dark, limit=limit)
    json.dump(res, open('/tmp/contrast-' + ('dark' if dark else 'light') + '.json', 'w'), indent=1)
    for k, v in res.items():
        print('==', k)
        for x in v: print('    ', x)
