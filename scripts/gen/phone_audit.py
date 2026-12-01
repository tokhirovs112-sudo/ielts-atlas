"""Phone audit: open every page at phone sizes and report layout and usability problems."""
import importlib.util, json, sys, collections
spec = importlib.util.spec_from_file_location('ts', 'tests/test-site.py'); ts = importlib.util.module_from_spec(spec); spec.loader.exec_module(ts)
from playwright.sync_api import sync_playwright

AUDIT_JS = r"""() => {
  const W = innerWidth, H = innerHeight, out = {overflow: [], tiny: [], smalltext: [], inputs: [], fixed: [], docWidth: document.documentElement.scrollWidth, W};
  const vis = el => { const r = el.getBoundingClientRect(); if (!r.width || !r.height) return false; const c = getComputedStyle(el); return c.visibility !== 'hidden' && c.display !== 'none' && +c.opacity !== 0; };
  const name = el => (el.tagName.toLowerCase() + (el.id ? '#' + el.id : '') + (el.className && typeof el.className === 'string' ? '.' + el.className.trim().split(/\s+/).slice(0, 2).join('.') : '')).slice(0, 70) + ' "' + (el.innerText || el.value || el.getAttribute('aria-label') || '').trim().replace(/\s+/g, ' ').slice(0, 30) + '"';
  const inScroller = el => { for (let p = el.parentElement; p && p !== document.body; p = p.parentElement) { const c = getComputedStyle(p); if (/(auto|scroll|hidden|clip)/.test(c.overflowX) && p.clientWidth < p.scrollWidth + 1) return true; } return false; };
  const hiddenByAncestor = el => { for (let p = el; p; p = p.parentElement) { if (p.hidden) return true; const c = getComputedStyle(p); if (c.display === 'none' || c.visibility === 'hidden') return true; } return false; };
  for (const el of document.querySelectorAll('body *')) {
    if (!vis(el) || hiddenByAncestor(el)) continue;
    const r = el.getBoundingClientRect();
    if ((r.right > W + 1 || r.left < -1) && !inScroller(el) && getComputedStyle(el).position !== 'fixed') out.overflow.push(name(el) + ' L' + Math.round(r.left) + ' R' + Math.round(r.right));
  }
  const inter = document.querySelectorAll('a[href], button, input:not([type=hidden]), select, textarea, [role=button], summary');
  for (const el of inter) {
    if (!vis(el) || hiddenByAncestor(el)) continue;
    const r = el.getBoundingClientRect();
    const c = getComputedStyle(el);
    // Inline links inside running text are allowed to be small (WCAG exception).
    const inlineLink = el.tagName === 'A' && c.display === 'inline' && el.closest('p, li, td, blockquote, span.helper, .note');
    if (inlineLink) continue;
    if (el.type === 'checkbox' || el.type === 'radio') { const lab = el.closest('label'); if (lab && lab.getBoundingClientRect().height >= 32) continue; }
    if (r.height < 32 || r.width < 32) out.tiny.push(name(el) + ' ' + Math.round(r.width) + 'x' + Math.round(r.height));
    if (/^(INPUT|SELECT|TEXTAREA)$/.test(el.tagName) && !/^(checkbox|radio|range|button|submit|file)$/.test(el.type) && parseFloat(c.fontSize) < 16) out.inputs.push(name(el) + ' ' + c.fontSize);
  }
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  const seen = new Set(); let n;
  while ((n = walker.nextNode())) {
    const el = n.parentElement; if (!el || seen.has(el) || !n.nodeValue.trim()) continue; seen.add(el);
    if (!vis(el) || hiddenByAncestor(el) || el.closest('script,style,noscript')) continue;
    const fs = parseFloat(getComputedStyle(el).fontSize);
    if (fs < 12) out.smalltext.push(name(el) + ' ' + fs + 'px');
  }
  for (const el of document.querySelectorAll('body *')) {
    const c = getComputedStyle(el);
    if ((c.position === 'fixed' || c.position === 'sticky') && vis(el) && !hiddenByAncestor(el)) {
      const r = el.getBoundingClientRect();
      const onScreen = Math.max(0, Math.min(r.bottom, H) - Math.max(r.top, 0));
      if (onScreen > H * 0.3 && r.width > W * 0.6 && !el.matches('.mode-gate, dialog, [role=dialog]')) out.fixed.push(name(el) + ' covers ' + Math.round(100 * onScreen / H) + '%');
    }
  }
  const meta = document.querySelector('meta[name=viewport]');
  out.viewport = meta ? meta.content : 'MISSING';
  for (const k of ['overflow', 'tiny', 'smalltext', 'inputs', 'fixed']) out[k] = [...new Set(out[k])];
  return out;
}"""

def main(paths, devices):
    srv, ts.BASE = ts.start_server()
    report = {}
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        for dname in devices:
            if dname in pw.devices: dev = {k: v for k, v in pw.devices[dname].items() if k != 'default_browser_type'}
            elif dname.startswith('land'): w, h = dname[4:].split('x'); dev = {'viewport': {'width': int(w), 'height': int(h)}, 'is_mobile': True, 'has_touch': True, 'device_scale_factor': 2}
            else: dev = {'viewport': {'width': 320, 'height': 640}, 'is_mobile': True, 'has_touch': True, 'device_scale_factor': 2}
            ctx = b.new_context(**dev, service_workers='block')
            for p in paths:
                page, problems = ts.open_page(ctx, p, 600)
                # after scrolling, sticky things settle
                page.evaluate('window.scrollTo(0, 400)'); page.wait_for_timeout(150)
                r = page.evaluate(AUDIT_JS)
                r['console'] = problems[:]
                report.setdefault(p, {})[dname] = r
                page.close()
            ctx.close()
        b.close()
    srv.shutdown()
    return report

if __name__ == '__main__':
    import glob
    paths = ts.PAGES
    devices = sys.argv[1].split(',') if len(sys.argv) > 1 else ['iPhone SE', 'Galaxy S8', 'iPhone 13', 'Pixel 5', 'w320']
    rep = main(paths, devices)
    json.dump(rep, open('/tmp/phone_audit.json', 'w'), indent=1)
    # summary
    agg = collections.defaultdict(lambda: collections.defaultdict(set))
    for p, ds in rep.items():
        for d, r in ds.items():
            if r['docWidth'] > r['W'] + 1: agg['PAGE WIDER THAN SCREEN'][p].add(f"{d}: {r['docWidth']}>{r['W']}")
            for k in ['overflow', 'tiny', 'smalltext', 'inputs', 'fixed', 'console']:
                for x in r[k]: agg[k][p].add(x if k != 'overflow' else x.rsplit(' L', 1)[0])
            if 'user-scalable=no' in r['viewport'] or 'maximum-scale=1' in r['viewport'] or r['viewport'] == 'MISSING': agg['viewport'][p].add(r['viewport'])
    for k, ps in agg.items():
        print('=====', k, len(ps), 'pages')
        for p, items in sorted(ps.items()):
            print('  ', p, '|', '; '.join(sorted(items))[:600])
