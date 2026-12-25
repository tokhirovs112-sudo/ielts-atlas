#!/usr/bin/env python3
"""Englisity end-to-end tests.

Opens every page in a real browser (laptop and phone sizes) and uses each
feature the way a student would. Run from the repository root:

    npm ci && npm run build               # the tests open the built site in dist/
    pip install playwright && python -m playwright install chromium
    python tests/test-site.py            # all tests
    python tests/test-site.py reading    # only tests whose name contains "reading"

Exit code 0 means every check passed.
"""
import functools
import glob
import http.server
import json
import os
import re
import socketserver
import sys
import threading
import time
import traceback

from playwright.sync_api import sync_playwright

# The built site: run "npm run build" first.
ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dist")
if not os.path.isfile(os.path.join(ROOT, "index.html")):
    sys.exit('No built site found. Run "npm run build" first.')
os.chdir(ROOT)

PAGES = ["index.html"] + sorted(glob.glob("pages/*.html")) + sorted(glob.glob("articles/*.html"))
READING_TESTS = ["full-test-01", "full-test-02", "full-test-03", "full-test-04", "full-test-05", "full-test-06", "mock-01-reading", "mock-02-reading", "mock-03-reading", "mock-04-reading", "beatrix-potter", "dolls", "foot-pedal-irrigation", "seeing-in-the-sea", "halley-vi", "herding", "keeping-healthy-at-work", "life-on-mars", "power-from-the-sea", "redwoods", "five-senses", "science-and-filmmaking", "art"]
LISTENING_TESTS = ["listening-test-01", "listening-test-02", "listening-test-03", "listening-test-04", "listening-test-05", "listening-test-06", "mock-01-listening", "mock-02-listening", "mock-03-listening", "mock-04-listening"]
DESKTOP = {"viewport": {"width": 1366, "height": 900}}
IGNORED_CONSOLE = ("fonts.googleapis", "fonts.gstatic", "ERR_INTERNET_DISCONNECTED", "ERR_NAME_NOT_RESOLVED", "ERR_CONNECTION", "ERR_TUNNEL", "ERR_PROXY", "net::ERR_FAILED", "api.dictionaryapi.dev", "cloudflareinsights")


# ---------------------------------------------------------------- helpers ---
class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def handle_one_request(self):
        try:
            super().handle_one_request()
        except (ConnectionResetError, BrokenPipeError):
            pass

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def do_GET(self):
        # The Worker answers /api/ai-left on the real site; here every device has its full daily allowance.
        if self.path.startswith("/api/ai-left"):
            body = b'{"writing":{"left":3,"limit":3},"speaking":{"left":4,"limit":4,"mock":4}}'
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        super().do_GET()

    def do_POST(self):  # the real site sends forms to the Worker; tests mock it instead
        self.send_response(404)
        self.end_headers()


def start_server():
    socketserver.TCPServer.allow_reuse_address = True
    server = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(QuietHandler, directory=ROOT))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, "http://127.0.0.1:%d/" % server.server_address[1]


class Results:
    def __init__(self):
        self.failures, self.checks, self.current = [], 0, ""

    def check(self, ok, message):
        self.checks += 1
        if not ok:
            self.failures.append(f"[{self.current}] {message}")
        return ok


R = Results()
check = R.check


def watch(page):
    """Collect JavaScript errors, console errors and failed local requests."""
    problems = []
    page.on("pageerror", lambda e: problems.append("JS error: " + str(e)[:200]))
    page.on("console", lambda m: problems.append("Console error: " + m.text[:200]) if m.type == "error" and not any(x in m.text for x in IGNORED_CONSOLE) else None)
    page.on("response", lambda r: problems.append(f"HTTP {r.status}: {r.url}") if r.status >= 400 and r.url.startswith(BASE) else None)
    page.on("dialog", lambda d: d.accept())
    return problems


def open_page(ctx, path, wait=500):
    page = ctx.new_page()
    problems = watch(page)
    page.goto(BASE + path, wait_until="load")
    page.wait_for_timeout(wait)
    return page, problems


def no_problems(problems, where):
    check(not problems, f"{where}: " + "; ".join(problems[:4]))
    problems.clear()


def choose_practice_mode(page):
    for sel in ("#practiceModeButton", "#practice"):
        if page.query_selector(sel) and page.is_visible(sel):
            page.click(sel)
            page.wait_for_timeout(300)
            return


# ------------------------------------------------------------------ tests ---

def submit_answers(page):
    """Click what a student clicks: Finish in the exam screen's bottom bar (computers), else the page's own Submit button."""
    fin = page.locator(".ie-finish:visible")
    (fin.first if fin.count() else page.locator("#checkAnswers")).click()


def try_again(page):
    """Try again: in the exam screen's bottom bar after marking (computers), else the page's own button."""
    r = page.locator(".ie-retry:visible")
    (r.first if r.count() else page.locator("#resetTest")).click()

def test_every_page_laptop_and_phone(browser, pw):
    """Every page loads without errors, broken images or sideways scrolling."""
    phone = {k: v for k, v in pw.devices["iPhone 13"].items() if k != "default_browser_type"}
    android = {k: v for k, v in pw.devices["Galaxy S8"].items() if k != "default_browser_type"}
    for label, args in (("laptop", DESKTOP), ("iPhone", phone), ("Android", android)):
        ctx = browser.new_context(**args, service_workers="block")
        for path in PAGES:
            page, problems = open_page(ctx, path)
            info = page.evaluate("""() => {
              const W = document.documentElement.clientWidth;
              const ids = {}; document.querySelectorAll('[id]').forEach(e => ids[e.id] = (ids[e.id] || 0) + 1);
              return {
                overflow: document.documentElement.scrollWidth - W,
                broken: [...document.images].filter(i => i.complete && i.naturalWidth === 0 && i.getAttribute('src')).map(i => i.getAttribute('src')),
                noAlt: [...document.images].filter(i => !i.hasAttribute('alt')).length,
                dupIds: Object.keys(ids).filter(k => ids[k] > 1),
                h1: document.querySelectorAll('h1').length,
                title: document.title, lang: document.documentElement.lang,
                description: !!document.querySelector('meta[name=description]'),
                viewport: !!document.querySelector('meta[name=viewport]'),
                unlabeled: [...document.querySelectorAll('input:not([type=hidden]),select,textarea')].filter(e => e.offsetParent && !e.labels?.length && !e.getAttribute('aria-label') && !e.getAttribute('aria-labelledby')).map(e => e.id || e.name || e.type),
                unnamed: [...document.querySelectorAll('button,a[href]')].filter(b => b.offsetParent && !(b.innerText || '').trim() && !b.getAttribute('aria-label') && !b.getAttribute('title') && !b.querySelector('img[alt]:not([alt=""])')).length,
              };
            }""")
            where = f"{label} {path}"
            no_problems(problems, where)
            check(info["overflow"] <= 1, f"{where}: page scrolls sideways by {info['overflow']}px")
            check(not info["broken"], f"{where}: broken images {info['broken']}")
            check(info["noAlt"] == 0, f"{where}: {info['noAlt']} images without alt text")
            check(not info["dupIds"], f"{where}: duplicate ids {info['dupIds']}")
            if label == "laptop":
                check(info["h1"] == 1, f"{where}: has {info['h1']} main headings (h1)")
                check(bool(info["title"]) and "Englisity" in info["title"], f"{where}: page title missing Englisity")
                check(info["lang"] == "en", f"{where}: lang attribute is {info['lang']!r}")
                check(info["description"], f"{where}: missing meta description")
                check(info["viewport"], f"{where}: missing viewport tag")
                check(not info["unlabeled"], f"{where}: form fields without a label {info['unlabeled'][:5]}")
                check(info["unnamed"] == 0, f"{where}: {info['unnamed']} buttons/links with no name for screen readers")
            page.close()
        ctx.close()


def test_consistent_design(browser, pw):
    """Every hub page uses the shared hero with a clickable breadcrumb, one brand tagline, and the listening count is right."""
    hubs = ["reading", "listening", "writing", "speaking", "vocabulary", "articles", "podcasts", "about", "share", "passage-1", "passage-2", "passage-3", "full-tests"]
    for name in hubs:
        html = open(f"pages/{name}.html", encoding="utf-8").read()
        check('class="page-hero' in html, f"{name}: does not use the shared page hero")
        check('<nav class="breadcrumb"' in html and 'href="../index.html">Home</a>' in html, f"{name}: no clickable breadcrumb")
    for path in PAGES:
        html = open(path, encoding="utf-8").read()
        m = re.search(r'<a class="brand"[^>]*>.*?<small>([^<]*)</small>', html, re.S)
        check(not m or m.group(1) == "LEARN WITH PURPOSE", f"{path}: brand tagline is '{m.group(1) if m else ''}'")
    html = open("pages/listening.html", encoding="utf-8").read()
    n = len(set(re.findall(r'href="(listening-test-\d+\.html)"', html)))
    check(f">{n} TESTS AVAILABLE<" in html, f"listening hub count does not say {n} tests")


def test_dark_hover(browser, pw):
    """In dark mode, hovering tabs and buttons never turns them into light boxes with unreadable light text."""
    js = """(el) => { const c = getComputedStyle(el), p = s => (s.match(/\\d+(\\.\\d+)?/g) || []).map(Number);
      const [r, g, b, a = 1] = p(c.backgroundColor), [fr, fg, fb] = p(c.color);
      return a > 0.5 && (r * 299 + g * 587 + b * 114) / 1000 > 200 && (fr * 299 + fg * 587 + fb * 114) / 1000 > 170; }"""
    ctx = browser.new_context(**DESKTOP, service_workers="block")
    ctx.add_init_script("try { localStorage.setItem('englisity-theme', 'dark'); } catch (e) {}")
    for path, sel in [("pages/vocabulary.html#topics", ".vocab-tabs a, .topic-card"), ("pages/reading.html", "nav.nav a, main a"), ("pages/full-tests.html", "main a")]:
        R.current = "dark hover " + path
        page, problems = open_page(ctx, path)
        bad = []
        for el in page.query_selector_all(sel)[:30]:
            if not el.is_visible():
                continue
            el.hover()
            page.wait_for_timeout(200)
            if el.evaluate(js):
                bad.append(el.inner_text().strip()[:25])
        check(not bad, f"{path}: light hover box with light text on {bad}")
        page.close()
    ctx.close()


def test_speaking_mocks(browser, pw):
    """Speaking mock tests: every mock has 3 Part 1 topics, a cue card with prompts and 5 linked Part 3 questions; a full run reaches the end screen."""
    for device in (DESKTOP, {k: v for k, v in pw.devices["iPhone 13"].items() if k != "default_browser_type"}):
        ctx = browser.new_context(**device, service_workers="block")
        page, problems = open_page(ctx, "pages/speaking.html")
        page.click(".mock-banner")
        page.wait_for_timeout(300)
        check(page.evaluate("location.hash") == "#mock" and page.locator(".mock-card").count() == 16, f"expected 16 mock cards, found {page.locator('.mock-card').count()}")
        info = page.evaluate("EnglisitySpeakingMock.list().map(m => [m.n, m.part1.length, m.part1.every(t => t.questions.length >= 3), m.prompts.length, m.part3.length])")
        bad = [m for m in info if m[1] != 3 or not m[2] or m[3] < 3 or m[4] != 5]
        check(not bad, f"mocks with missing questions (n, topics, enough, prompts, part3): {bad}")
        page.click(".mock-card >> nth=0")
        page.wait_for_timeout(200)
        page.uncheck("#mockRecord")
        page.click("#mockBegin")
        page.wait_for_timeout(300)
        seen = set()
        for _ in range(40):
            if page.query_selector(".mock-end"):
                break
            label = page.inner_text(".mock-steps span.on") if page.query_selector(".mock-steps span.on") else ""
            seen.add(label)
            if page.query_selector("#mockNotes"):
                page.fill("#mockNotes", "notes")
            page.click("#mockNext")
            page.wait_for_timeout(120)
        page.wait_for_timeout(500)
        check(page.query_selector(".mock-end") is not None, "a full mock does not reach the end screen")
        check({"Part 1", "Part 2", "Part 3"} <= seen, f"the mock skipped a part: saw {seen}")
        check("Describe a time when you got up early." in page.text_content(".mock-review"), "end screen does not list the cue card")
        page.go_back()
        page.wait_for_timeout(300)
        check(page.is_visible("#mockSection"), "Back button does not return to the mock start page")
        page.goto(BASE + "pages/speaking.html#part2")
        page.wait_for_timeout(300)
        check(page.is_visible("#topicSection") and not page.is_visible("#mockSection"), "Part 2 link still shows the mock screen")
        no_problems(problems, "speaking mocks")
        ctx.close()


def test_app_icon_links(browser, pw):
    """Every page links the manifest and the new E app icon in its HTML, so phones and installed apps pick up the current logo."""
    for path in PAGES:
        html = open(path, encoding="utf-8").read()
        check('rel="manifest"' in html, f"{path}: no manifest link in the HTML")
        check('rel="apple-touch-icon"' in html and "englisity-app-icon.png" in html, f"{path}: no apple-touch-icon link to the E logo")
        check('rel="icon"' in html and "englisity-mark.svg" in html, f"{path}: no favicon link to the E logo")


def test_site_footer(browser, pw):
    """Normal pages end with the site footer (About, Share questions, Report a problem); full tests don't show it."""
    ctx = browser.new_context(**DESKTOP, service_workers="block")
    tests = set(READING_TESTS) | set(LISTENING_TESTS) | {"level-test"}
    for path in PAGES:
        page, problems = open_page(ctx, path, 400)
        slug = os.path.splitext(os.path.basename(path))[0]
        info = page.evaluate("""() => { const f = document.querySelector('.site-footer');
          return {has: !!f, text: f ? f.innerText : '', last: f ? !f.nextElementSibling || f.nextElementSibling.tagName === 'SCRIPT' || !!document.querySelector('.site-footer ~ script') : false,
                  old: document.querySelectorAll('footer.footer, footer.home-footer, .eng-site-links').length}; }""")
        if slug in tests:
            check(not info["has"], f"{path}: the site footer should not show inside a test")
        else:
            check(info["has"], f"{path}: missing the site footer")
            for t in ("About Englisity", "Share your exam questions", "Report a problem", "Telegram channel"):
                check(t in info["text"] or (slug == "about" and t == "About Englisity"), f"{path}: footer is missing '{t}'")
            check(info["old"] == 0, f"{path}: the old small footer is still showing")
        page.close()
    ctx.close()


def test_navigation_links(browser, pw):
    """Every menu link on every page opens a real page."""
    ctx = browser.new_context(**DESKTOP, service_workers="block")
    page, problems = open_page(ctx, "index.html")
    targets = set()
    for path in PAGES:
        page.goto(BASE + path)
        hrefs = page.evaluate("[...document.querySelectorAll('a[href]')].map(a => a.href).filter(h => h.startsWith(location.origin))")
        targets.update(h.split("#")[0] for h in hrefs)
    for url in sorted(targets):
        r = page.request.get(url)
        check(r.status == 200, f"link target {url} returned {r.status}")
    ctx.close()


def test_dark_mode_and_menu(browser, pw):
    ctx = browser.new_context(**DESKTOP, service_workers="block")
    page, problems = open_page(ctx, "index.html")
    page.click('.sb-appear [data-mode="dark"]' if page.is_visible(".sb-appear") else ".theme-toggle")  # laptops: Settings in the sidebar
    page.wait_for_timeout(200)
    check(page.evaluate("document.documentElement.dataset.theme") == "dark", "Dark button does not switch to dark mode")
    page.goto(BASE + "pages/speaking.html")
    page.wait_for_timeout(300)
    check(page.evaluate("document.documentElement.dataset.theme") == "dark", "Dark mode is not remembered on the next page")
    page.click('.sb-appear [data-mode="light"]' if page.is_visible(".sb-appear") else ".theme-toggle")
    check(page.evaluate("document.documentElement.dataset.theme") != "dark", "Light button does not switch back")
    # System: follows the device, saved as "no choice", and changes live when the device changes.
    page.click('.sb-appear [data-mode="system"]')
    page.wait_for_timeout(150)
    check(page.evaluate("localStorage.getItem('englisity-theme')") is None, "System theme is saved as a fixed choice")
    page.emulate_media(color_scheme="dark")
    page.wait_for_timeout(200)
    check(page.evaluate("document.documentElement.dataset.theme") == "dark", "System theme does not follow a dark device")
    page.emulate_media(color_scheme="light")
    page.wait_for_timeout(200)
    check(page.evaluate("document.documentElement.dataset.theme") != "dark", "System theme does not follow a light device")
    no_problems(problems, "dark mode")
    ctx.close()
    ctx = browser.new_context(**DESKTOP, color_scheme="dark", service_workers="block")
    page = ctx.new_page()
    page.add_init_script("document.addEventListener('DOMContentLoaded',()=>{window.__seen=document.documentElement.dataset.theme},{once:true})")
    page.goto(BASE + "index.html", wait_until="domcontentloaded")
    check(page.evaluate("window.__seen") == "dark", "a new visitor whose device is in dark mode does not get dark mode from the start")
    ctx.close()
    # No white flash: in dark mode, the page must already be dark when the browser starts drawing the body.
    ctx = browser.new_context(**DESKTOP, service_workers="block")
    ctx.add_init_script("""
      try { localStorage.setItem('englisity-theme', 'dark'); } catch (e) {}
      window.__themeAtBody = 'not seen';
      new MutationObserver((list, obs) => { if (document.body) { window.__themeAtBody = document.documentElement.dataset.theme || 'none'; obs.disconnect(); } })
        .observe(document, {childList: true, subtree: true});
    """)
    page = ctx.new_page()
    for path in PAGES:
        page.goto(BASE + path, wait_until="domcontentloaded")
        seen = page.evaluate("window.__themeAtBody")
        check(seen == "dark", f"{path}: dark mode flashes light while loading (theme when page started drawing: {seen})")
    ctx.close()
    # Phone menu opens and shows the links.
    phone = {k: v for k, v in pw.devices["iPhone 13"].items() if k != "default_browser_type"}
    ctx = browser.new_context(**phone, service_workers="block")
    page, problems = open_page(ctx, "index.html")
    if page.is_visible("#menuToggle"):
        page.click("#menuToggle")
        page.wait_for_timeout(300)
        visible = page.evaluate("[...document.querySelectorAll('.sb-nav a')].filter(a => a.getBoundingClientRect().right > 0 && a.offsetParent).length")
        check(visible >= 10, f"phone menu shows only {visible} links after tapping the menu button")
        check(page.is_visible('.sb-nav a[href$="progress.html"]'), "phone menu has no My progress link")
        check(page.is_visible(".sb-settings .sb-theme") and not page.is_visible("#navigation"), "phone menu: settings are not apart from the links, or the old drop-down still shows")
        page.keyboard.press("Escape")
        page.wait_for_timeout(300)
        check(not page.evaluate("document.body.classList.contains('sb-open')"), "phone menu does not close with Escape")
    no_problems(problems, "phone menu")
    ctx.close()


READ_KEY = r"""() => {
  const out = {};
  document.querySelectorAll('[id^=f],[id^=feedback]').forEach(f => {
    const m = f.id.match(/^(?:f|feedback)(\d+)$/); if (!m) return;
    const p = [...f.querySelectorAll('p,div,span')].find(e => /^Correct answer/i.test(e.textContent.trim()));
    if (p) { const b = p.querySelector('b,strong'); out[m[1]] = (b ? b.textContent : p.textContent.replace(/^Correct answer:?/i, '')).trim(); }
  });
  return out;
}"""
FILL = r"""(answers) => {
  const missing = [];
  const norm = s => String(s).trim().toLowerCase().replace(/\s+/g, ' ');
  for (const [n, a] of Object.entries(answers)) {
    const el = document.getElementById('a' + n) || document.querySelector(`input[type=text][name="q${n}"]`);
    const radios = [...document.querySelectorAll(`input[type=radio][name="a${n}"],input[type=radio][name="q${n}"]`)];
    const first = a.split(/\s*(?:\/| or |;)\s*/)[0];
    if (radios.length) {
      const r = radios.find(r => norm(r.value) === norm(a) || norm(r.parentElement.innerText).startsWith(norm(a)));
      if (r) { r.checked = true; r.dispatchEvent(new Event('change', {bubbles: true})); } else missing.push(n + ':' + a);
    } else if (el && el.tagName === 'SELECT') {
      const o = [...el.options].find(o => norm(o.value) === norm(a) || norm(o.text) === norm(a) || norm(o.text).startsWith(norm(a) + '.') || norm(o.text).startsWith(norm(a) + ' '));
      if (o) { el.value = o.value; el.dispatchEvent(new Event('change', {bubbles: true})); } else missing.push(n + ':' + a);
    } else if (el && el.tagName === 'INPUT') {
      el.value = first; el.dispatchEvent(new Event('input', {bubbles: true}));
    } else if (document.querySelector(`input[type=checkbox][data-q~="${n}"][value="${a}"]`)) {
      const box = document.querySelector(`input[type=checkbox][data-q~="${n}"][value="${a}"]`); box.checked = true; box.dispatchEvent(new Event('change', {bubbles: true}));
    } else if (!(el && el.classList.contains('drop-slot'))) missing.push(n + ':' + a);
  }
  return missing;
}"""


def score_of(page):
    text = page.inner_text("#testResult")
    m = re.search(r"(\d+)\s*/\s*(\d+)", text)
    return (int(m.group(1)), int(m.group(2))) if m else (None, None)


def test_reading_tests_full_marks(browser, pw):
    """For each reading test: empty answers score 0, the official answers score full marks."""
    ctx = browser.new_context(**DESKTOP, service_workers="block")
    for slug in READING_TESTS:
        R.current = "reading " + slug
        page, problems = open_page(ctx, f"pages/{slug}.html")
        mock = re.match(r"mock-(\d+)-reading$", slug)
        if mock:
            # Full mock: Submit saves the answers but shows no score or answers until all four parts are done...
            choose_practice_mode(page)
            submit_answers(page)
            page.wait_for_timeout(400)
            if page.is_visible("#submitWarning"):
                page.click("#submitAnyway"); page.wait_for_timeout(400)
            check(page.is_visible("#mockAutoNext .mock-next-skip") and page.query_selector_all("#mockAutoNext a, #mockAutoNext button").__len__() == 1 and page.is_hidden("#resetTest"), "a full mock shows more than one Skip button, or Try again, after Submit")
            page.evaluate("document.getElementById('mockAutoNext').remove()")
            res = page.inner_text("#testResult")
            check("Your score" not in res and not page.query_selector(".question-feedback:not([hidden])"), "a full mock shows the reading answers straight after Submit")
            # ...then the hub links back with ?review=1 and the marked test is shown.
            page.evaluate(f"""() => {{ const d = {{}}; d['mock-{mock.group(1)}'] = {{listening: {{at: 1, band: 6}}, reading: {{at: 1, band: 6}}, writing: {{at: 1, band: 6}}, speaking: {{at: 1, band: 6}}}}; localStorage.setItem('englisity-mock-results-v1', JSON.stringify(d)); }}""")
            page.goto(BASE + f"pages/{slug}.html?review=1"); page.wait_for_timeout(800)
        choose_practice_mode(page)
        submit_answers(page)
        page.wait_for_timeout(400)
        if page.query_selector("#submitWarning") and page.is_visible("#submitWarning"):
            check("blank" in page.inner_text("#submitWarning"), "the blank-answers warning does not say how many are blank")
            page.click("#submitAnyway")
            page.wait_for_timeout(400)
        got, total = score_of(page)
        check(got == 0 and total and total >= 10, f"empty answers should score 0, got {got}/{total}")
        answers = page.evaluate(READ_KEY)
        if slug == "redwoods":
            source = open("js/redwoods.js", encoding="utf-8").read()
            keys = {name: json.loads(re.sub(r"(\w+):", r'"\1":', re.search(r"const %s=(\{[^}]*\});" % name, source).group(1))) for name in ("key", "peopleKey", "textKey")}
        if page.is_visible("#mockAutoNext"):
            page.evaluate("document.getElementById('mockAutoNext').remove()")  # full mock test: stop the countdown to Writing
        try_again(page)
        page.wait_for_timeout(400)
        choose_practice_mode(page)
        missing = page.evaluate(FILL, answers)
        check(not missing, f"answer key could not be entered in the form: {missing}")
        if slug == "life-on-mars":
            for n in range(36, 41):
                letter = answers.get(str(n))
                page.click(f'.word-chip[data-value="{letter}"]')
                page.click(f"#a{n}")
        if slug == "redwoods":
            for para, code in keys["key"].items():
                page.click(f'.heading-card[data-heading="{code}"]')
                page.click(f'.drop-slot[data-para="{para}"]')
            for qid, val in keys["peopleKey"].items():
                page.select_option(f"#{qid}", val)
            for qid, val in keys["textKey"].items():
                page.fill(f"#{qid}", val)
        submit_answers(page)
        page.wait_for_timeout(400)
        got, total = score_of(page)
        check(got == total, f"entering the correct answers scores only {got}/{total}")
        # "Try again" clears everything.
        if page.is_visible("#mockAutoNext"):
            page.evaluate("document.getElementById('mockAutoNext').remove()")
        try_again(page)
        page.wait_for_timeout(400)
        left = page.evaluate("[...document.querySelectorAll('input[type=text]')].filter(i => i.value).length + [...document.querySelectorAll('input[type=radio]:checked,input[type=checkbox]:checked')].length")
        check(left == 0, f"'Try again' leaves {left} answers filled in")
        # Exam mode shows a running timer.
        if page.query_selector("#examModeButton") and page.is_visible("#examModeButton"):
            page.click("#examModeButton")
            before = page.inner_text("#timerDisplay")
            page.wait_for_timeout(2200)
            check(page.inner_text("#timerDisplay") != before, "exam timer does not count down")
        if mock: page.evaluate("localStorage.removeItem('englisity-mock-results-v1')")
        no_problems(problems, slug)
        page.close()
    ctx.close()


SHOW_ALL_EVIDENCE = r"""async () => {
  const norm = s => String(s).toLowerCase().replace(/[‘’`´]/g, "'").replace(/[“”]/g, '"').replace(/[–—]/g, '-').replace(/\s+/g, ' ').trim();
  const out = [];
  for (const link of [...document.querySelectorAll('.view-in-test')]) {
    const part = link.closest('.ft-questions');
    if (part && part.hidden) document.querySelector('.part-tab[data-go="' + part.dataset.part + '"]').click();
    link.click();
    await new Promise(r => setTimeout(r, 30));
    const marks = [...document.querySelectorAll('#passageText mark.evidence-mark')];
    const quote = norm(link.closest('.question-feedback').querySelector('blockquote').textContent);
    const text = norm(marks.map(m => m.textContent).join(' '));
    const n = ((link.closest('.question-feedback').id || '').match(/(\d+)$/) || [])[1];
    const chip = document.querySelector('.evidence-chip');
    if (!marks.length) out.push(n + ': nothing highlighted');
    else if (marks.some(m => m.offsetParent === null)) out.push(n + ': highlight is in a hidden passage');
    else if (text.length < Math.min(25, quote.length * 0.5)) out.push(n + ': only "' + text.slice(0, 40) + '" highlighted');
    else if (!quote.replace(/[^a-z0-9]/g, '').includes(text.replace(/[^a-z0-9]/g, '').slice(0, 30))) out.push(n + ': highlight does not match the evidence');
    if (!chip || chip.hidden || !/Back to question \d+/.test(chip.innerText)) out.push(n + ': no "Back to question" button');
  }
  return out;
}"""


def test_gate_text_visible(browser, pw):
    """Start screens: every word on the Exam/Practice choices can be read (22 Dec: "Practice mode" was white on white on laptops)."""
    slugs = [(s, ".mode-gate .mode-choice") for s in READING_TESTS] + [(s, "#modeScreen .mode-choice") for s in LISTENING_TESTS]
    for label, kw in [("laptop", {"viewport": {"width": 1366, "height": 800}}), ("phone", {**pw.devices["iPhone 13"]})]:
        for scheme in ("light", "dark"):
            ctx = browser.new_context(**kw, color_scheme=scheme)
            page = ctx.new_page()
            for slug, sel in slugs:
                R.current = f"start screen text, {slug}, {label}, {scheme}"
                page.goto(BASE + f"pages/{slug}.html", wait_until="domcontentloaded")
                page.wait_for_selector(sel, state="visible")
                page.wait_for_timeout(250)
                rows = page.evaluate("""sel => {
                    const rgb = c => (c.match(/[\\d.]+/g) || []).map(Number);
                    const lum = c => { const f = c.slice(0, 3).map(v => (v /= 255) <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4); return .2126 * f[0] + .7152 * f[1] + .0722 * f[2]; };
                    const bg = el => { for (; el; el = el.parentElement) { const c = rgb(getComputedStyle(el).backgroundColor); if (c.length === 3 || c[3] > .5) return c; } return [255, 255, 255]; };
                    return [...document.querySelectorAll(sel)].flatMap(b => [...b.querySelectorAll("strong, span, b")]
                        .filter(e => e.offsetWidth && [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim()))
                        .map(e => { const a = lum(rgb(getComputedStyle(e).color)), z = lum(bg(e)); return [e.textContent.trim().slice(0, 30), (Math.max(a, z) + .05) / (Math.min(a, z) + .05)]; }));
                }""", sel)
                check(len(rows) >= 2, "no text found on the start screen choices")
                bad = [f"{t!r} {c:.1f}:1" for t, c in rows if c < 4]
                check(not bad, "text is hard to see: " + ", ".join(bad))
            ctx.close()


def test_passage_glossary(browser, pw):
    """ART: tapping a word in practice mode shows the passage's own meaning first; exam mode has no look-up."""
    for label, kw in [("computer", {"viewport": {"width": 1366, "height": 900}}), ("phone", {**pw.devices["iPhone 13"]})]:
        R.current = "passage glossary on a " + label
        ctx = browser.new_context(**kw)
        ctx.route("**/api.dictionaryapi.dev/**", lambda r: r.fulfill(status=200, json=[]))
        page, problems = open_page(ctx, "pages/art.html")
        choose_practice_mode(page)
        page.locator("#passageText .vocab-word[data-word='verisimilitude']").click()
        page.wait_for_timeout(500)
        text = page.inner_text("#vocabPopup")
        check("In this passage" in text and "looking real" in text, f"the passage's own meaning is not shown: {text!r}")
        page.locator("#passageText .vocab-word[data-word='Barnum’s']").click()
        page.wait_for_timeout(500)
        check("circus" in page.inner_text("#vocabPopup"), "a name ending in ’s does not show its meaning")
        no_problems(problems, "ART glossary")
        ctx.close()


def test_drag_summary(browser, pw):
    """Full Mock Test 3, Q14-18: words are dragged (computer) or tapped then placed (phone) into the summary gaps."""
    for label, kw in [("computer", {"viewport": {"width": 1366, "height": 900}}), ("phone", {**pw.devices["iPhone 13"]})]:
        R.current = "drag-and-drop summary on a " + label
        ctx = browser.new_context(**kw)
        page, problems = open_page(ctx, "pages/mock-03-reading.html")
        choose_practice_mode(page)
        page.evaluate("document.querySelector('.part-tab[data-go=\"1\"]').click()")
        page.wait_for_timeout(300)
        check(page.locator(".dd-gap").count() == 5 and page.locator(".dd-word").count() == 10 and page.locator(".dd-summary p").count() == 3,
              "the summary should have 5 gaps, 10 words and 3 paragraphs")
        if label == "computer":
            page.drag_and_drop(".dd-word[data-v='C']", ".dd-gap[data-n='14']")
        else:
            page.tap(".dd-word[data-v='C']"); page.tap(".dd-gap[data-n='14']")
        page.wait_for_timeout(200)
        check(page.evaluate("document.getElementById('a14').value") == "C" and page.inner_text(".dd-gap[data-n='14']") == "spread"
              and page.locator(".dd-word[data-v='C'].used").count() == 1, "placing 'spread' in gap 14 did not work")
        page.click(".dd-gap[data-n='14']")  # a filled gap empties when pressed
        page.wait_for_timeout(200)
        check(page.evaluate("document.getElementById('a14').value") == "" and page.inner_text(".dd-gap[data-n='14']") == "14", "pressing a filled gap does not empty it")
        for n, v in [(14, "C"), (15, "G"), (16, "H"), (17, "D"), (18, "J")]:
            page.click(f".dd-word[data-v='{v}']"); page.click(f".dd-gap[data-n='{n}']")
        page.wait_for_timeout(200)
        page.reload(); page.wait_for_timeout(800)
        check(page.inner_text(".dd-gap[data-n='18']") == "risks", "placed words are not kept after a reload")
        no_problems(problems, "mock-03-reading drag")
        ctx.close()


def test_flow_chart(browser, pw):
    """Full Mock Test 4, Q8-13: boxes joined by arrows like the printed test, with 8 and 9 in one box and 12 and 13 side by side."""
    for label, kw in [("computer", {"viewport": {"width": 1366, "height": 900}}), ("phone", {**pw.devices["iPhone 13"]})]:
        R.current = "flow chart on a " + label
        ctx = browser.new_context(**kw)
        page, problems = open_page(ctx, "pages/mock-04-reading.html")
        choose_practice_mode(page)
        rect = lambda n: page.evaluate("n => { const r = document.getElementById('a' + n).closest('.fc-box').getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; }", n)
        b = {n: rect(n) for n in range(8, 14)}
        check(b[8] == b[9], "questions 8 and 9 are not in the same box")
        check(b[8][3] < b[10][1] and b[10][3] < b[11][1] and b[11][3] < b[12][1], "the boxes are not in order from top to bottom")
        check(abs(b[12][1] - b[13][1]) < 2 and b[12][2] < b[13][0], "the boxes of 12 and 13 are not side by side")
        check(page.locator(".fc-arrow").count() == 3 and page.locator(".fc-fork svg").count() == 2, "arrows are missing in the flow chart")
        out = page.evaluate("[...document.querySelectorAll('.fc-box')].filter(x => { const r = x.getBoundingClientRect(); return x.scrollWidth > x.clientWidth + 1 || [...x.querySelectorAll('input')].some(i => i.getBoundingClientRect().right > r.right); }).length")
        check(out == 0, f"{out} flow-chart box(es) with something sticking out")
        page.fill("#a10", "metal wedges"); page.wait_for_timeout(200)
        page.reload(); page.wait_for_timeout(800)
        check(page.input_value("#a10") == "metal wedges", "a flow-chart answer is not kept after a reload")
        no_problems(problems, "mock-04-reading flow chart")
        ctx.close()


def test_cozy_questions(browser, pw):
    """Summaries are one paragraph with the gaps inside; matching questions sit on one line on laptops; text is 15px."""
    R.current = "cozy questions"
    for size in ({"width": 1366, "height": 900}, {"width": 390, "height": 844}):
        laptop = size["width"] > 900
        ctx = browser.new_context(viewport=size, service_workers="block")
        page, problems = open_page(ctx, "pages/mock-04-reading.html")
        choose_practice_mode(page)
        page.evaluate("document.querySelector('.qnav-btn[data-n=\"24\"]').click()"); page.wait_for_timeout(300)
        check(page.evaluate("document.querySelectorAll('#q24,#q25,#q26').length === 3 && new Set(['q24','q25','q26'].map(i => document.getElementById(i).closest('p'))).size === 1"), "the Q24-26 summary is not one paragraph")
        check(page.evaluate("getComputedStyle(document.querySelector('#q21>p')).fontSize") == "15px", "question text is not 15px")
        page.fill("#a25", "appearance")
        check("done" in page.get_attribute('.qnav-btn[data-n="25"]', "class"), "a gap in a summary does not count as answered")
        check("current" in page.get_attribute('.qnav-btn[data-n="25"]', "class"), "clicking a gap does not make it the current question")
        for q in ("14", "21") if laptop else ("14",):
            check(page.evaluate(f"(() => {{ const t = document.querySelector('#q{q}>p').getBoundingClientRect(), s = document.querySelector('#a{q}').getBoundingClientRect(); return s.top < t.bottom && s.left >= t.right; }})()"), f"Q{q}: the drop-down is not on the same line as the question")
        check(page.evaluate("document.documentElement.scrollWidth <= innerWidth"), "the page scrolls sideways")
        no_problems(problems, "cozy questions")
        ctx.close()


def test_show_in_passage(browser, pw):
    """After submitting, every 'Show in passage' button highlights the exact evidence and offers a way back."""
    ctx = browser.new_context(**DESKTOP, service_workers="block")
    for slug in READING_TESTS:
        R.current = "show in passage " + slug
        page, problems = open_page(ctx, f"pages/{slug}.html")
        mock = re.match(r"mock-(\d+)-reading$", slug)
        if mock:  # mock answers are shown only in review mode, after all four parts
            page.evaluate(f"""() => {{ const d = {{}}; d['mock-{mock.group(1)}'] = {{listening: {{at: 1, band: 6}}, reading: {{at: 1, band: 6}}, writing: {{at: 1, band: 6}}, speaking: {{at: 1, band: 6}}}}; localStorage.setItem('englisity-mock-results-v1', JSON.stringify(d)); }}""")
            page.goto(BASE + f"pages/{slug}.html?review=1"); page.wait_for_timeout(600)
        choose_practice_mode(page)
        submit_answers(page)
        page.wait_for_timeout(300)
        if page.query_selector("#submitAnyway") and page.is_visible("#submitAnyway"):
            page.click("#submitAnyway")
            page.wait_for_timeout(300)
        if page.is_visible("#mockAutoNext"):
            page.evaluate("document.getElementById('mockAutoNext').remove()")
        count = page.evaluate("document.querySelectorAll('.view-in-test').length")
        if slug != "redwoods":
            check(count >= 10, f"only {count} 'Show in passage' buttons after submitting")
        bad = page.evaluate(SHOW_ALL_EVIDENCE)
        check(not bad, f"'Show in passage' problems: {bad[:8]}")
        if count:
            page.click(".evidence-chip .back")
            page.wait_for_timeout(200)
            check(page.evaluate("document.querySelector('.evidence-chip').hidden"), "'Back to question' does not close the bar")
        no_problems(problems, slug)
        page.close()
    ctx.close()


def test_show_me_why(browser, pw):
    """After marking: clicking a wrong answer lights up its sentence and explains the mistake; "Next mistake" steps through all of them."""
    phone = {k: v for k, v in pw.devices["iPhone 13"].items() if k != "default_browser_type"}
    seen = """() => { const c = document.querySelector('.evidence-chip'), m = document.querySelector('#passageText mark.evidence-mark');
      if (!m || c.hidden) return null;
      const a = m.getClientRects()[0], b = c.getBoundingClientRect(), hit = document.elementFromPoint(a.left + 3, a.top + a.height / 2);
      return {text: c.innerText, why: c.classList.contains('why'), clear: !!hit && !!hit.closest('mark.evidence-mark'), inside: b.left >= 0 && b.right <= innerWidth && b.bottom <= innerHeight}; }"""
    for device in (DESKTOP, phone):
        side = device is DESKTOP
        for slug in ("full-test-06", "full-test-04", "mock-04-reading", "art", "dolls", "herding", "foot-pedal-irrigation", "halley-vi", "life-on-mars", "seeing-in-the-sea", "power-from-the-sea", "beatrix-potter", "keeping-healthy-at-work"):
            R.current = f"show me why {slug} {'laptop' if side else 'phone'}"
            ctx = browser.new_context(**{**device, "reduced_motion": "reduce"}, service_workers="block")
            page, problems = open_page(ctx, f"pages/{slug}.html")
            if slug.startswith("mock"):
                page.evaluate("""() => { const p = {at: 1, band: 6}; localStorage.setItem('englisity-mock-results-v1', JSON.stringify({'mock-04': {listening: p, reading: p, writing: p, speaking: p}})); }""")
                page.goto(BASE + f"pages/{slug}.html?review=1"); page.wait_for_timeout(600)
            choose_practice_mode(page)
            submit_answers(page)
            page.wait_for_timeout(300)
            if page.query_selector("#submitAnyway") and page.is_visible("#submitAnyway"):
                page.click("#submitAnyway"); page.wait_for_timeout(300)
            total = page.evaluate("document.querySelectorAll('.question-feedback.incorrect:not([hidden])').length")
            page.click(".why-start")
            for i in range(total):
                page.wait_for_timeout(60)
                got = page.evaluate(seen)
                check(got and got["why"] and f"Mistake {i + 1} of {total}" in got["text"] and "Correct answer" in got["text"], f"mistake {i + 1}: no explanation ({got})")
                check(got and got["clear"] and got["inside"], f"mistake {i + 1}: the lit-up sentence is covered or off the screen ({got})")
                if i < total - 1: page.click(".evidence-chip .next")
            check(page.is_disabled(".evidence-chip .next"), "'Next mistake' does not stop at the last one")
            page.click(".evidence-chip .close")
            check(not page.query_selector("#passageText mark.evidence-mark, #passageText mark.evidence-line"), "closing leaves the passage lit up")
            number = page.query_selector(".question-card:visible .question-number")
            number.click(); page.wait_for_timeout(60)
            check((page.evaluate(seen) or {}).get("why"), "clicking a wrong answer does not explain it")
            page.click(".evidence-chip .back")
            no_problems(problems, slug)
            ctx.close()


def test_question_numbers(browser, pw):
    """Question labels show only the number, e.g. "13", never "13 QUESTION 13" or "Question 13" (owner, 20 Dec)."""
    import re as _re
    for vp in ({"width": 1440, "height": 900}, {"width": 390, "height": 844}):
        for slug, btn in (("full-test-05", "#examModeButton"), ("mock-01-reading", "#practiceModeButton"), ("five-senses", "#examModeButton"), ("life-on-mars", "#practiceModeButton"), ("seeing-in-the-sea", "#examModeButton")):
            ctx = browser.new_context(viewport=vp, is_mobile=vp["width"] < 600, service_workers="block")
            page, problems = open_page(ctx, f"pages/{slug}.html")
            page.click(btn)
            page.wait_for_timeout(900)
            labels = page.evaluate("() => [...document.querySelectorAll('.question-card .question-number')].map(el => { const b = getComputedStyle(el, '::before').content; return el.innerText.trim() + ((b !== 'none' && b !== 'normal') ? b : ''); })")
            bad = [x for x in labels if not _re.fullmatch(r"\d+(–\d+)?\.?", x)]
            check(labels and not bad, f"{slug} at {vp['width']}px: question labels are not plain numbers: {bad[:3]}")
            ctx.close()


def test_phone_passage_timer(browser, pw):
    """Phones: the reading timer stays on screen and uncovered in practice and exam mode, on older passages and full tests (17/20 Dec)."""
    phone = {k: v for k, v in pw.devices["iPhone 13"].items() if k != "default_browser_type"}
    # Older single passages (pill bottom-left) and the full-test engine (timer in the sticky top bar): on screen and not covered.
    for slug in ("life-on-mars", "redwoods", "keeping-healthy-at-work", "full-test-05", "five-senses", "mock-01-reading"):
        for mode in ("#practiceModeButton", "#examModeButton"):
            ctx = browser.new_context(**phone, service_workers="block")
            page, problems = open_page(ctx, f"pages/{slug}.html")
            page.click(mode)
            page.wait_for_timeout(900)
            for y in (0, 1800):
                page.evaluate(f"scrollTo(0, {y})")
                page.wait_for_timeout(150)
                on = page.evaluate("() => { const d = document.querySelector('#timerDisplay') || document.querySelector('#readingTimer'); const box = d.closest('#readingTimer, .timer') || d; const r = box.getBoundingClientRect(); const hit = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); return r.height > 10 && r.top >= 0 && r.bottom <= innerHeight && !!hit && box.contains(hit); }")
                check(on, f"{slug} {mode}: the timer is not on screen on a phone (scrolled to {y})")
            ctx.close()


def test_full_reading_test(browser, pw):
    """Full test: part tabs, 1-40 navigator, answers saved after reload, band score."""
    for device in (DESKTOP, {k: v for k, v in pw.devices["iPhone 13"].items() if k != "default_browser_type"}):
        ctx = browser.new_context(**device, service_workers="block")
        page, problems = open_page(ctx, "pages/full-test-01.html")
        choose_practice_mode(page)
        visible = lambda: page.evaluate("[...document.querySelectorAll('.ft-passage')].filter(p => !p.hidden).map(p => p.querySelector('h2').textContent)")
        check(visible() == ["Indoor Pollution"], f"Part 1 should show first, got {visible()}")
        page.click('.part-tab[data-go="2"]')
        check(visible() == ["Left or right?"], f"Part 3 tab shows {visible()}")
        if not page.is_visible('.qnav-btn[data-n="16"]'):
            page.click('.part-tab[data-go="1"]')  # computer-test layout: open Part 2 in the bottom bar first, like the real test
            page.wait_for_timeout(200)
        page.click('.qnav-btn[data-n="16"]')
        page.wait_for_timeout(300)
        check(visible() == ["Saving bugs to find new drugs"], f"navigator button 16 shows {visible()}")
        check(page.evaluate("document.getElementById('a16').offsetParent !== null"), "question 16 is not visible after using the navigator")
        page.select_option("#a16", "A")
        page.fill("#a23", "ecology")
        check("2 of 40" in page.inner_text("#answeredCount"), f"answered counter says {page.inner_text('#answeredCount')!r}")
        check(page.evaluate("document.querySelector('.qnav-btn[data-n=\"16\"]').classList.contains('done')"), "navigator does not mark answered questions")
        page.reload()
        page.wait_for_timeout(500)
        check(page.evaluate("document.getElementById('a16').value") == "A" and page.evaluate("document.getElementById('a23').value") == "ecology", "answers are not restored after reloading")
        check(page.is_visible("#restoreNote"), "no 'answers restored' note after reloading")
        choose_practice_mode(page)
        submit_answers(page)
        page.wait_for_timeout(300)
        check(page.is_visible("#submitWarning") and "38" in page.inner_text("#submitWarning"), "no warning about the 38 blank answers")
        page.click("#submitAnyway")
        page.wait_for_timeout(400)
        text = page.inner_text("#testResult")
        check("2 / 40" in text and "Estimated band" in text and "Passage 2" in text, f"result is missing score, band or breakdown: {text[:200]!r}")
        check(page.evaluate("document.querySelectorAll('.qnav-btn.right').length") == 2, "navigator does not colour correct answers")
        no_problems(problems, "full reading test")
        ctx.close()
    # Dark mode: tabs, counters and navigator colours must stay readable.
    ctx = browser.new_context(**DESKTOP, service_workers="block")
    ctx.add_init_script("try { localStorage.setItem('englisity-theme', 'dark'); } catch (e) {}")
    page, problems = open_page(ctx, "pages/full-test-01.html")
    choose_practice_mode(page)
    page.check('input[name="a1"][value="D"]')
    page.wait_for_timeout(600)
    info = page.evaluate("""() => { const st = (s, p) => getComputedStyle(document.querySelector(s), p || null);
      return {active: st('.qnav-part.active').backgroundColor, other: st('.qnav-part:not(.active)').backgroundColor,
              badgeBg: st('.part-tab:not(.active) em').backgroundColor, badgeFg: st('.part-tab:not(.active) em').color,
              done: st('.qnav-btn.done').backgroundColor + st('.qnav-btn.done', '::after').backgroundColor, plain: st('.qnav-btn:not(.done)').backgroundColor + st('.qnav-btn:not(.done)', '::after').backgroundColor}; }""")
    check(info["active"] != info["other"], f"dark mode: the active part tab looks the same as the others ({info})")
    check(info["badgeBg"] != info["badgeFg"] and "237, 245, 239" not in info["badgeBg"], f"dark mode: part counters are unreadable ({info})")
    check(info["done"] != info["plain"], f"dark mode: answered questions are not marked in the navigator ({info})")
    no_problems(problems, "full reading test dark")
    ctx.close()


def test_listening_tests_full_marks(browser, pw):
    """Each listening mock: audio file exists, the official answers score 40/40, answers survive a reload."""
    ctx = browser.new_context(**DESKTOP, service_workers="block")
    for slug in LISTENING_TESTS:
        R.current = "listening " + slug
        page, problems = open_page(ctx, f"pages/{slug}.html", 800)
        src = page.evaluate("(document.querySelector('audio source,audio')||{}).src || (document.querySelector('audio')||{}).currentSrc || ''")
        audio_files = [f for f in glob.glob("assets/audio/*.mp3") if src and os.path.basename(f) == src.rsplit("/", 1)[-1].split("?")[0]]
        check(bool(audio_files) and os.path.getsize(audio_files[0]) > 1_000_000, f"audio file missing for {slug}")
        check(src.endswith(".mp3"), f"audio player has no mp3 source ({src!r})")
        choose_practice_mode(page)
        html = open(f"pages/{slug}.html", encoding="utf-8").read()
        m_key = re.search(r"const KEY=(\{.*?\});", html)
        if m_key:
            KEY = json.loads(m_key.group(1))
            PAIRS = json.loads(re.sub(r"(\d+):", r'"\1":', re.search(r"const PAIRS=(\{.*?\});", html).group(1)))
            answers = {str(n): v[0] for n, v in KEY.items()}
            pairs = {str(s): letters for s, letters in PAIRS.items()}
        else:
            answers, pairs = None, {}
        filled = page.evaluate("""([answers, pairs]) => {
          const pairStarts = {};
          Object.entries(pairs).forEach(([s, letters]) => letters.forEach((l, i) => pairStarts[+s + i] = [s, l]));
          if (!answers) {
            answers = {};
            for (let n = 1; n <= 40; n++) { const k = key[Math.floor((n - 1) / 10)][(n - 1) % 10]; answers[n] = Array.isArray(k) ? k[0] : k; }
            const group = key[2][4]; if (Array.isArray(group)) group.forEach((l, i) => answers[25 + i] = l);
          }
          for (let n = 1; n <= 40; n++) {
            const v = answers[n];
            if (typeof setAnswerValue === 'function') { setAnswerValue(n, v); continue; }
            if (pairStarts[n]) { const [s, l] = pairStarts[n]; const box = document.querySelector(`.pair-choice-input[data-pair="${s}"][value="${l}"]`); if (box) box.checked = true; continue; }
            const el = document.getElementById('a' + n); if (!el) continue;
            if (el.type === 'radio') { const r = document.querySelector(`input[name="a${n}"][value="${v}"]`); if (r) r.checked = true; }
            else el.value = v;
          }
          document.querySelectorAll('input,select').forEach(el => el.dispatchEvent(new Event(el.tagName === 'SELECT' || el.type === 'radio' || el.type === 'checkbox' ? 'change' : 'input', {bubbles: true})));
          const m = (document.getElementById('answeredCount') || {}).textContent || '';
          return parseInt(m) || 0;
        }""", [answers, pairs])
        check(filled == 40, f"only {filled}/40 official answers could be entered in the form")
        page.wait_for_timeout(300)
        page.reload()
        page.wait_for_timeout(800)
        choose_practice_mode(page)
        kept = page.evaluate("parseInt((document.getElementById('answeredCount') || {}).textContent || '0')")
        check(kept == 40, f"after reloading the page only {kept}/40 answers were kept")
        page.evaluate("document.getElementById('submit').click()")
        page.wait_for_timeout(600)
        text = page.evaluate("[...document.querySelectorAll('#results, #resultModal')].map(e => e.innerText).join(' ')")
        mock = re.match(r"mock-(\d+)-listening$", slug)
        if mock:
            # Full mock: like the real exam, no score or answers until all four parts are finished.
            check("Listening finished" in page.inner_text("#mockAutoNext") and "saved" not in text and "Result:" not in text and "Correct answer" not in text, "a full mock shows the listening answers straight after Submit")
            saved = page.evaluate(f"(JSON.parse(localStorage.getItem('englisity-mock-results-v1')||'{{}}')['mock-{mock.group(1)}']||{{}}).listening||{{}}")
            check(saved.get("score") == 40 and len(saved.get("answers") or {}) == 40, f"the mock listening result was not saved with its answers ({saved.get('score')})")
            page.evaluate(f"""() => {{ const d = JSON.parse(localStorage.getItem('englisity-mock-results-v1')||'{{}}'); const t = d['mock-{mock.group(1)}']; ['reading','writing','speaking'].forEach(s => t[s] = t[s] || {{at: Date.now(), band: 6}}); localStorage.setItem('englisity-mock-results-v1', JSON.stringify(d)); }}""")
            page.goto(BASE + f"pages/{slug}.html?review=1"); page.wait_for_timeout(1200)
            text = page.evaluate("[...document.querySelectorAll('#results, #resultModal')].map(e => e.innerText).join(' ')")
            page.evaluate("localStorage.removeItem('englisity-mock-results-v1')")
        m = re.search(r"Result:\s*(\d+)\s*/\s*40", text)
        score = int(m.group(1)) if m else None
        check(score == 40, f"the official answers score {score}/40" + (" in review mode" if mock else ""))
        if slug == "listening-test-05":
            # Leaving the test and coming back starts it fresh (answers are kept only on a reload).
            page.goto(BASE + f"pages/{slug}.html"); page.wait_for_timeout(300)
            page.evaluate("[...document.querySelectorAll('#testArea input:not([type=radio]):not([type=checkbox])')].slice(0,3).forEach(i => { i.value = 'x'; i.dispatchEvent(new Event('input', {bubbles: true})); })")
            page.goto(BASE + "pages/listening.html"); page.wait_for_timeout(300)
            page.goto(BASE + f"pages/{slug}.html"); page.wait_for_timeout(600)
            left = page.evaluate("[...document.querySelectorAll('#testArea input:not([type=radio]):not([type=checkbox])')].filter(i => i.value).length")
            check(left == 0, f"answers came back after leaving the test ({left} still filled)")
        no_problems(problems, slug)
        page.close()
    ctx.close()


def test_listening_side_by_side(browser, pw):
    """Listening Test 6 (owner, 24 Dec): the answer box is next to Questions 16-20 and 25-30 on laptops, on top of them on phones."""
    for name, opts in (("laptop", DESKTOP), ("phone", dict(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True))):
        R.current = "listening side by side " + name
        ctx = browser.new_context(**opts, service_workers="block")
        page, problems = open_page(ctx, "pages/listening-test-06.html", 600)
        choose_practice_mode(page)
        for part, questions in ((1, range(16, 21)), (2, range(25, 31))):
            page.evaluate(f"document.querySelectorAll('.section-tab')[{part}].click()")
            page.wait_for_timeout(200)
            r = page.evaluate("""p => { const g = document.querySelector('#section-' + (p + 1) + ' .side-by-side');
              const m = g.querySelector('.sbs-main').getBoundingClientRect(), b = g.querySelector('.sbs-box').getBoundingClientRect();
              return {beside: b.left >= m.right && Math.abs(b.top - m.top) < 40, above: b.bottom <= m.top, wide: document.documentElement.scrollWidth - innerWidth,
                      ids: [...g.querySelectorAll('select')].map(s => +s.id.slice(1))}; }""", part)
            check(r["beside"] if name == "laptop" else r["above"], f"part {part + 1}: the answer box is in the wrong place {r}")
            check(r["ids"] == list(questions) and r["wide"] <= 0, f"part {part + 1}: questions or page width are wrong {r}")
        no_problems(problems, R.current)
        ctx.close()


def test_speaking(browser, pw):
    """Every topic opens, every Part 2 cue card has its points, and the timers run."""
    ctx = browser.new_context(**DESKTOP, service_workers="block")
    page, problems = open_page(ctx, "pages/speaking.html", 700)
    total_questions = 0
    seen = {}
    for part in ("1", "2", "3"):
        page.goto(BASE + "pages/speaking.html")
        page.wait_for_timeout(400)
        page.click(f'[data-part="{part}"]')
        page.wait_for_timeout(250)
        topics = page.evaluate("[...document.querySelectorAll('#topicList button, #topicGrid button, .topic-card')].filter(b => b.offsetParent).map(b => b.innerText.split('\\n')[0].trim())")
        check(len(topics) >= 3, f"Part {part} shows only {len(topics)} topics")
        for i, topic in enumerate(topics):
            page.evaluate("i => [...document.querySelectorAll('#topicList button, #topicGrid button, .topic-card')].filter(b => b.offsetParent)[i].click()", i)
            page.wait_for_timeout(120)
            items = page.evaluate("""() => [...document.querySelectorAll('#questionList .question-item')].map(it => ({
              text: (it.querySelector('.question-text') || it).innerText.trim(),
              date: /Last reported/.test(it.innerText)}))""")
            check(len(items) >= 1, f"Part {part} topic '{topic}' has no questions")
            texts = [x["text"] for x in items]
            check(len(texts) == len(set(texts)), f"Part {part} topic '{topic}' lists the same question twice")
            total_questions += len(items)
            for t in texts:
                key = part + "|" + re.sub(r"[^a-z]", "", t.lower())
                seen[key] = seen.get(key, 0) + 1
            if part == "2":
                for q in range(len(items)):
                    page.evaluate("q => document.querySelectorAll('#questionList .question-item')[q].querySelector('button').click()", q)
                    page.wait_for_timeout(80)
                    card = page.evaluate("({title: document.getElementById('cueCardTitle').textContent.trim(), prompts: [...document.querySelectorAll('#cueCardPrompts li')].map(l => l.textContent.trim())})")
                    check(card["title"].startswith("Describe"), f"cue card title looks wrong: {card['title']!r}")
                    check(len(card["prompts"]) >= 3, f"cue card '{card['title']}' has only {len(card['prompts'])} 'You should say' points")
                    page.click("#backToQuestions")
                    page.wait_for_timeout(60)
            page.click("#backToTopics")
            page.wait_for_timeout(80)
    check(total_questions >= 400, f"only {total_questions} speaking questions found")
    repeated = sorted({q.split("|")[0] + ": " + q.split("|")[1][:60] for q, n in seen.items() if n > 1})
    check(not repeated, f"the same question appears in two topics: {repeated[:5]}")
    # Timers.
    page.goto(BASE + "pages/speaking.html")
    page.wait_for_timeout(400)
    page.click('[data-part="2"]')
    page.wait_for_timeout(200)
    page.evaluate("[...document.querySelectorAll('#topicList button, #topicGrid button, .topic-card')].filter(b => b.offsetParent)[0].click()")
    page.wait_for_timeout(200)
    page.evaluate("document.querySelector('#questionList .question-item button').click()")
    page.wait_for_timeout(300)
    before = page.inner_text("#timerDisplay")
    page.click("#prepTimerButton")
    page.wait_for_timeout(2200)
    check(page.inner_text("#timerDisplay") != before, "Part 2 preparation timer does not run")
    page.click("#resetTimerButton")
    page.wait_for_timeout(200)
    check(page.inner_text("#timerDisplay") == before, "Reset does not reset the timer")
    no_problems(problems, "speaking")
    ctx.close()


def test_writing(browser, pw):
    """Every Task 1 and Task 2 question opens with its text (and chart), the timer runs and drafts are saved."""
    ctx = browser.new_context(**DESKTOP, service_workers="block")
    page, problems = open_page(ctx, "pages/writing.html", 700)
    ids = page.evaluate("""() => ({
      t1: [...document.querySelectorAll('[data-open-task-detail]')].map(b => b.dataset.openTaskDetail),
      t2: [...document.querySelectorAll('[data-open-task2-detail]')].map(b => b.dataset.openTask2Detail)})""")
    check(len(ids["t1"]) >= 5 and len(ids["t2"]) >= 20, f"writing library is smaller than expected: {len(ids['t1'])} Task 1, {len(ids['t2'])} Task 2")
    check(len(ids["t1"]) == len(set(ids["t1"])) and len(ids["t2"]) == len(set(ids["t2"])), "a writing card appears twice in the library")
    for tid in ids["t1"]:
        page.goto(BASE + f"pages/writing.html#task1/{tid}")
        page.wait_for_timeout(350)
        info = page.evaluate("""() => { const img = [...document.querySelectorAll('img')].find(i => i.offsetParent && /images\\/task1\\//.test(i.src));
          return {img: img ? img.naturalWidth : 0, text: document.body.innerText}; }""")
        check(info["img"] > 100, f"Task 1 '{tid}' chart image does not show")
        check("Summarise the information" in info["text"] or "Summarize the information" in info["text"] or "summarise" in info["text"].lower(), f"Task 1 '{tid}' is missing the standard instruction")
    questions = set()
    for tid in ids["t2"]:
        page.goto(BASE + f"pages/writing.html#task2/{tid}")
        page.wait_for_timeout(250)
        q = page.inner_text("#task2Prompt").strip()
        check(len(q) > 40 and q.endswith(("?", ".")), f"Task 2 '{tid}' question looks incomplete: {q[:60]!r}")
        questions.add(re.sub(r"[^a-z]", "", q.lower()))
    check(len(questions) == len(ids["t2"]), "two Task 2 cards show the same question")
    page.goto(BASE + "pages/writing.html#task2/international-cooperation")
    page.wait_for_timeout(300)
    check(page.is_visible("#task2AlsoReported") and "relationships between countries" in page.inner_text("#task2AlsoReported"), "the second wording of a repeated question is not shown")
    page.goto(BASE + "pages/writing.html#task2/climate")
    page.wait_for_timeout(300)
    check(not page.is_visible("#task2AlsoReported"), "'Also reported' box shows on a question without a second wording")
    # Laptop exam screen: word count, the draft is kept as the student types, the timer starts on its own.
    tid = ids["t2"][0]
    page.goto(BASE + f"pages/writing.html#task2/{tid}")
    page.wait_for_timeout(400)
    check(page.is_visible("#writingModeGate #wmPractice") and page.is_visible("#writingModeGate #wmExam"), "laptop: opening a writing task does not ask for Practice or Exam mode")
    page.click("#wmPractice")
    page.fill("#task2Draft", "Some people think technology helps students learn faster. " * 3)
    page.wait_for_timeout(900)
    check(page.inner_text("#task2Workspace .ie-pcount").startswith("24 words"), f"exam screen word count shows {page.inner_text('#task2Workspace .ie-pcount')!r} for 24 words")
    page.reload()
    page.wait_for_timeout(500)
    check("technology helps" in page.input_value("#task2Draft"), "Task 2 draft typed in the exam screen is lost after reloading the page")
    page.click("#wmPractice")
    before = page.inner_text("#task2Workspace .ie-wtime b")
    page.wait_for_timeout(2200)
    check(page.inner_text("#task2Workspace .ie-wtime b") != before, f"exam screen timer does not run (stays at {before})")
    # Phones keep the old page: word count, Save draft, optional timer, Clear draft.
    pctx = browser.new_context(**{k: v for k, v in pw.devices["iPhone 13"].items() if k != "default_browser_type"}, service_workers="block")
    pp, pproblems = open_page(pctx, f"pages/writing.html#task2/{tid}", 500)
    pp.click("#wmPractice")
    pp.fill("#task2Draft", "Some people think technology helps students learn faster. " * 3)
    pp.wait_for_timeout(300)
    check(pp.inner_text("#task2WordCount").strip() == "24", f"phone word count shows {pp.inner_text('#task2WordCount')!r} for 24 words")
    pp.get_by_role("button", name="Save draft").click()
    pp.reload()
    pp.wait_for_timeout(500)
    check("technology helps" in pp.input_value("#task2Draft"), "phone: Task 2 draft is lost after reloading the page")
    pp.click("#wmPractice")
    timer_text = lambda: pp.evaluate("document.querySelector('#task2Workspace .wm-clock')?.textContent || ''")
    before = timer_text()
    pp.wait_for_timeout(2200)
    check(before.startswith("Time left") and timer_text() != before, f"phone writing clock does not run ({before!r})")
    pp.get_by_role("button", name="Clear draft").click()
    pp.wait_for_timeout(200)
    check(pp.input_value("#task2Draft") == "", "Clear draft does not clear the essay")
    no_problems(pproblems, "writing phone")
    pctx.close()
    # Filters.
    page.goto(BASE + "pages/writing.html#task2")
    page.wait_for_timeout(400)
    page.select_option("#task2CategoryFilter", "agree-disagree")
    page.wait_for_timeout(200)
    shown = page.evaluate("[...document.querySelectorAll('[data-open-task2-detail]')].filter(b => b.offsetParent).map(b => b.dataset.task2Category)")
    check(shown and all(c == "agree-disagree" for c in shown), "Task 2 type filter shows other essay types")
    no_problems(problems, "writing")
    ctx.close()


def test_writing_modes(browser, pw):
    """Writing tasks start with Practice / Exam mode. Exam: no AI button while writing, Finish locks the answer and marks it.
    Leaving asks only when something is written (never on the task list after leaving another way)."""
    for name, dev in (("laptop", DESKTOP), ("phone", {k: v for k, v in pw.devices["iPhone 13"].items() if k != "default_browser_type"})):
        ctx = browser.new_context(**dev, service_workers="block")
        marked = []
        ctx.route("**/api/writing-check", lambda route: (marked.append(1), route.fulfill(status=200, content_type="application/json",
            body='{"bands":{"TR":6,"CC":6,"LR":6,"GRA":6},"overall":6,"summary":"ok","strengths":[],"improvements":[],"corrections":[]}')))
        page, problems = open_page(ctx, "pages/writing.html#task2", 500)
        dialogs = []
        page.on("dialog", lambda d: dialogs.append(d.message))  # open_page already accepts every dialog
        page.locator("[data-open-task2-detail]").first.click()
        page.wait_for_timeout(300)
        check(page.is_visible("#writingModeGate"), f"{name}: no start screen when a writing task opens")
        page.click("#wmExam")
        page.wait_for_timeout(300)
        visible = lambda sel: page.evaluate("s => [...document.querySelectorAll(s)].some(b => b.offsetParent && b.getBoundingClientRect().height > 0)", sel)
        check(not visible("#task2Workspace .ai-check-btn, #task2Workspace .ie-pcheck"), f"{name}: exam mode shows the AI check button while writing")
        check(visible("#task2Workspace .wm-finish"), f"{name}: exam mode has no Finish button")
        page.fill("#task2Draft", "Some people believe that children today have far more freedom than in the past. " * 20)
        page.locator("#task2Workspace .wm-finish").filter(visible=True).first.click()
        page.wait_for_timeout(1500)
        check(page.evaluate("document.getElementById('task2Draft').readOnly"), f"{name}: Finish does not lock the answer in exam mode")
        check(marked, f"{name}: Finish does not mark the answer")
        dialogs.clear()
        page.evaluate("document.querySelector('#task2Workspace .task-back').click()")
        page.wait_for_timeout(300)
        check(len(dialogs) == 1 and "deleted" in dialogs[0], f"{name}: leaving a task with writing in it should ask once: {dialogs}")
        # Leave with the browser's Back button, then use the task list: no question.
        page.locator("[data-open-task2-detail]").nth(1).click()
        page.wait_for_timeout(300)
        page.click("#wmPractice")
        check(visible("#task2Workspace .ai-check-btn, #task2Workspace .ie-pcheck") and not visible("#task2Workspace .wm-finish"), f"{name}: practice mode should show the AI button and no Finish button")
        page.go_back()
        page.wait_for_timeout(400)
        dialogs.clear()
        page.locator("[data-open-task2-detail]").nth(2).click()
        page.wait_for_timeout(300)
        check(not dialogs, f"{name}: a 'will be deleted' question appeared on the task list: {dialogs}")
        no_problems(problems, f"writing modes {name}")
        ctx.close()


def test_vocabulary(browser, pw):
    ctx = browser.new_context(**DESKTOP, service_workers="block")
    page, problems = open_page(ctx, "pages/vocabulary.html", 700)
    counts = lambda: page.evaluate("Object.fromEntries([...document.querySelectorAll('[data-status-count]')].map(e => [e.dataset.statusCount, +e.textContent]))")
    c = counts()
    check(c.get("all", 0) >= 40 and c["new"] == c["all"], f"new student should see every word as New: {c}")
    # Tabs: Today is first; old links still open the right tab.
    check(page.is_visible("#todayPlan") and not page.is_visible("#wordBank"), "Vocabulary should open on the Today tab")
    page.click('[data-tab="words"]')
    page.wait_for_timeout(200)
    check(page.is_visible("#wordBank") and page.evaluate("location.hash") == "#words", "My words tab does not open")
    # Organise words.
    page.click('[data-status="new"]')
    first = page.locator(".vocab-item").first
    word = first.locator("h3").inner_text().replace("🔊", "").strip()
    first.get_by_text("Start learning").click()
    page.locator(".vocab-item").first.get_by_text("I know it").click()
    c = counts()
    check(c["learning"] == 1 and c["memorized"] == 1 and c["new"] == c["all"] - 2, f"Start learning / I know it give wrong counts: {c}")
    page.reload()
    page.wait_for_timeout(500)
    check(counts() == c, "vocabulary progress is lost after reloading")
    check(page.is_visible("#wordBank"), "reloading does not stay on the same tab")
    # Search.
    page.click('[data-status="all"]')
    page.fill("#wordSearch", word)
    page.wait_for_timeout(200)
    check(page.locator(".vocab-item h3", has_text=word).count() >= 1, f"searching for '{word}' does not find it")
    page.fill("#wordSearch", "zzzzqqq")
    page.wait_for_timeout(200)
    check(page.locator(".vocab-item").count() == 0 and page.locator(".vocab-empty").count() == 1, "search with no results does not show a message")
    page.fill("#wordSearch", "")
    # Topic filter.
    page.select_option("#topicFilter", "Cause and effect")
    page.wait_for_timeout(200)
    metas = page.evaluate("[...document.querySelectorAll('#wordList .vocab-item .item-meta')].map(m => m.textContent)")
    check(metas and all("Cause and effect" in m for m in metas), "topic filter shows words from other topics")
    page.select_option("#topicFilter", "all")
    # Topics: every word belongs to one of the 12 topics; a topic page lists its words and starts its own flashcards and quiz.
    page.click('[data-tab="topics"]')
    page.wait_for_timeout(200)
    page.evaluate("window.scrollTo(0, 900)")
    page.wait_for_timeout(300)
    gap = page.evaluate("Math.round(document.getElementById('vocabTabs').getBoundingClientRect().top - Math.max(0, document.querySelector('.topbar').getBoundingClientRect().bottom))")
    check(gap >= 0, f"the vocabulary tab bar covers the site header when scrolling ({gap}px)")
    cards = page.locator(".topic-card")
    n_topics = len(re.findall(r'^ \["', open("js/vocabulary.js", encoding="utf-8").read().split("const TOPIC_INFO=[")[1].split("];")[0], re.M))
    check(cards.count() == n_topics, f"expected {n_topics} topic cards, found {cards.count()}")
    total = page.evaluate("[...document.querySelectorAll('.topic-card .topic-meta b:first-child')].reduce((a, b) => a + parseInt(b.textContent), 0)")
    check(total == c["all"], f"topic cards cover {total} words but there are {c['all']}")
    page.click(".topic-card >> nth=5")
    page.wait_for_timeout(200)
    title = page.inner_text("#topicTitle")
    n_words = page.locator("#topicWordList .vocab-item").count()
    check(title and n_words >= 5, f"topic page '{title}' shows {n_words} words")
    page.click("#topicQuiz")
    page.wait_for_timeout(200)
    check(page.is_visible("#dailyQuiz") and "Question 1 of" in page.inner_text("#quizProgress"), "'Quiz on this topic' does not start a quiz")
    check("streak" in page.inner_text("#quizNote") and title in page.evaluate("document.getElementById('quizDeck').selectedOptions[0].textContent"), "topic quiz is not set to the chosen topic")
    page.go_back()
    page.wait_for_timeout(200)
    check(page.is_visible("#topicDetail") and page.inner_text("#topicTitle") == title, "Back button does not return to the topic page")
    page.click("#topicFlashcards")
    page.wait_for_timeout(200)
    check(page.is_visible("#study") and page.inner_text("#studyCounter").startswith("Card 1 of"), "'Flashcards for this topic' does not start flashcards")
    page.goto(BASE + "pages/vocabulary.html#dailyQuiz")
    page.wait_for_timeout(400)
    check(page.is_visible("#dailyQuiz"), "old #dailyQuiz link does not open the Quiz tab")
    # Flashcards: two "Got it" answers memorise a word.
    page.click('[data-tab="flashcards"]')
    page.select_option("#studyDeck", "all")
    page.click("#revealStudy")
    page.click("#knowStudy")
    check("come back" in page.inner_text("#studyMessage"), "flashcards give no feedback after 'Got it'")
    page.click("#nextStudy")
    check(page.inner_text("#studyCounter").startswith("Card 2"), "'Next' does not move to the next flashcard")
    page.click("#revealStudy")
    page.click("#againStudy")
    check("again" in page.inner_text("#studyMessage"), "flashcards give no feedback after 'Again'")
    # Daily quiz.
    if page.query_selector("#dailyQuiz"):
        opts = page.locator("#dailyQuiz button, #dailyQuiz input[type=radio]")
        check(opts.count() >= 2, "daily vocabulary quiz has no options")
    words = re.findall(r'word:"([^"]+)"', open("js/vocabulary.js", encoding="utf-8").read().split("const QUESTIONS")[0])
    dupes = sorted({w for w in words if [x.lower() for x in words].count(w.lower()) > 1})
    check(not dupes, f"vocabulary has duplicate words: {dupes}")
    no_problems(problems, "vocabulary")
    ctx.close()


def test_articles(browser, pw):
    """Each article: quiz → vocabulary cards → vocabulary quiz → scores saved."""
    ctx = browser.new_context(**DESKTOP, service_workers="block")
    for path in sorted(glob.glob("articles/*.html")):
        R.current = path
        page, problems = open_page(ctx, path, 500)
        check(page.query_selector(".article-end #finishedReadingBtn") is not None, "no 'Start article quiz' button in the article end section")
        page.click("#finishedReadingBtn")
        page.wait_for_timeout(300)
        for step in range(80):
            if page.query_selector(".al-complete"):
                break
            if page.query_selector(".al-card") and not page.query_selector(".al-card.flipped"):
                page.click(".al-card")
            options = page.query_selector_all(".al-option")
            if options and not page.query_selector(".al-option.selected"):
                options[-1].click()
                page.wait_for_timeout(60)
            if page.query_selector(".al-option.al-correct"):
                check(len(page.query_selector_all(".al-option.al-correct")) == 1, "a quiz question marks more than one option as correct")
            buttons = [b for b in page.query_selector_all(".al-btn") if b.is_visible() and b.is_enabled() and "Previous" not in b.inner_text()]
            if not buttons:
                break
            buttons[-1].click() if "Continue" not in buttons[0].inner_text() else buttons[0].click()
            page.wait_for_timeout(60)
        check(page.query_selector(".al-complete") is not None, "could not finish the article quiz and vocabulary steps")
        saved = page.evaluate("JSON.parse(localStorage.getItem('englisityArticleProgress') || '{}')")
        slug = os.path.splitext(os.path.basename(path))[0]
        entry = next((v for k, v in saved.items() if slug in k or k in slug), None)
        check(entry and entry.get("completed") and "comprehension" in entry and "vocabulary" in entry, f"article scores were not saved ({saved})")
        no_problems(problems, path)
        page.close()
    R.current = "articles library"
    page, problems = open_page(ctx, "pages/articles.html", 600)
    n = page.evaluate("[...document.querySelectorAll('a[href*=\"articles/\"]')].filter(a => a.offsetParent).length")
    check(n >= len(glob.glob("articles/*.html")), f"articles page links to only {n} articles")
    page.fill("#resourceSearch", "sleep")
    page.wait_for_timeout(300)
    m = page.evaluate("[...document.querySelectorAll('a[href*=\"articles/\"]')].filter(a => a.offsetParent).length")
    check(0 < m < n, f"searching articles for 'sleep' shows {m} of {n}")
    no_problems(problems, "articles library")
    ctx.close()


def test_report_and_share_forms(browser, pw):
    """The Share and Report forms send the right data and show the result."""
    ctx = browser.new_context(**DESKTOP, service_workers="block")
    sent = []

    def fake_worker(route):
        sent.append(json.loads(route.request.post_data))
        route.fulfill(status=200, content_type="application/json", body='{"ok":true}')

    ctx.route("**/api/submit", fake_worker)
    page, problems = open_page(ctx, "pages/share.html", 400)
    page.fill("#qDate", "2026-11-16")
    page.fill("#qCity", "Tashkent")
    page.select_option("#qModule", index=1)
    page.select_option("#qSection", index=1)
    page.fill("#qText", "Describe a successful business owner. What kind of business do they run?")
    page.wait_for_timeout(3100)  # the form ignores messages sent faster than a person can type
    page.click("#formQuestions button[type=submit]")
    page.wait_for_timeout(500)
    check(sent and sent[-1]["type"] == "questions" and "business" in sent[-1]["text"] and sent[-1]["location"] == "Tashkent", f"shared questions were not sent correctly: {sent[-1:] }")
    check("Thank you" in page.inner_text("#formQuestions"), "no thank-you message after sharing questions")
    page.click("#tabReport")
    page.fill("#rPage", "Speaking")
    page.select_option("#rKind", index=1)
    page.fill("#rText", "Question 3 in this test has the wrong answer.")
    page.wait_for_timeout(3100)
    page.click("#formReport button[type=submit]")
    page.wait_for_timeout(500)
    check(sent and sent[-1]["type"] == "report" and sent[-1]["page"] == "Speaking", f"problem report was not sent correctly: {sent[-1:]}")
    check(not sent[-1].get("website"), "the hidden spam field was filled in")
    # When delivery fails, the student gets another way to send it.
    ctx.unroute("**/api/submit")
    ctx.route("**/api/submit", lambda r: r.fulfill(status=502, content_type="application/json", body='{"error":"delivery-failed","detail":"chat not found"}'))
    page.fill("#rText", "Question 4 in this test has the wrong answer too.")
    page.wait_for_timeout(3100)
    page.click("#formReport button[type=submit]")
    page.wait_for_timeout(500)
    text = page.inner_text("#formReport")
    check("Thank you" not in text and ("Telegram" in text or "copy" in text.lower() or "email" in text.lower()), "failed delivery does not offer another way to send the report")
    page.evaluate("1")
    problems[:] = [p for p in problems if "502" not in p]
    no_problems(problems, "share page")
    # "Report a problem" links on test pages open the form with the page filled in.
    page.goto(BASE + "pages/beatrix-potter.html")
    page.wait_for_timeout(500)
    choose_practice_mode(page)
    submit_answers(page)
    page.wait_for_timeout(600)
    link = page.evaluate("[...document.querySelectorAll('a[href*=\"share.html\"]')].map(a => a.getAttribute('href')).find(h => /report/.test(h)) || ''")
    check(bool(link), "test results have no 'Spot a mistake? Report it' link")
    if link:
        page.goto(BASE + "pages/" + link if not link.startswith("..") else BASE + "pages/" + link)
        page.wait_for_timeout(500)
        check(page.is_visible("#formReport") and page.input_value("#rPage") != "", "report link does not open the report form with the page filled in")
    ctx.close()


def test_progress_and_bookmarks(browser, pw):
    ctx = browser.new_context(**DESKTOP, service_workers="block")
    page, problems = open_page(ctx, "pages/podcasts.html", 600)
    save = page.locator(".eng-save").first
    if save.count():
        save.click()
        page.wait_for_timeout(200)
        saved = page.evaluate("JSON.parse(localStorage.getItem('englisity-bookmarks-v1') || '[]').length")
        check(saved == 1, f"'Save resource' stored {saved} bookmarks")
        page.goto(BASE + "index.html")
        page.wait_for_timeout(500)
    # Completing a quiz counts for today's streak.
    page.goto(BASE + "pages/beatrix-potter.html")
    page.wait_for_timeout(500)
    choose_practice_mode(page)
    submit_answers(page)
    page.wait_for_timeout(400)
    page.goto(BASE + "index.html")
    page.wait_for_timeout(500)
    pill = page.inner_text("#engStreakPill") if page.query_selector("#engStreakPill") else ""
    check("1-day" in pill, f"after finishing a test the streak shows {pill!r} instead of a 1-day streak")
    no_problems(problems, "progress")
    ctx.close()


def test_offline(browser, pw):
    """After one visit, the main pages still open without internet (installed app)."""
    ctx = browser.new_context(**DESKTOP)
    page, problems = open_page(ctx, "index.html", 500)
    # The site registers its service worker on https only; register it by hand for the local test server.
    state = page.evaluate("""async () => {
      const reg = await navigator.serviceWorker.register('sw.js', {scope: '/'});
      const sw = reg.installing || reg.waiting || reg.active;
      if (sw && sw.state !== 'activated') await new Promise((resolve, reject) => {
        const t = setTimeout(() => resolve(), 15000);
        sw.addEventListener('statechange', () => { if (sw.state === 'activated' || sw.state === 'redundant') { clearTimeout(t); resolve(); } });
      });
      return (reg.active && reg.active.state) || (sw && sw.state) || 'none';
    }""")
    check(state == "activated", f"offline support (service worker) failed to install: {state}")
    page.reload()
    page.wait_for_timeout(1500)
    ctx.set_offline(True)
    for path in ("index.html", "pages/speaking.html", "pages/vocabulary.html"):
        try:
            page.goto(BASE + path, wait_until="load", timeout=8000)
            ok = "Englisity" in page.title()
        except Exception:
            ok = False
        check(ok, f"{path} does not open offline")
    ctx.set_offline(False)
    ctx.close()


PHONE_LAYOUT_JS = r"""() => {
  const out = {tiny: [], smalltext: [], inputs: [], squeezed: []};
  const shown = el => { const r = el.getBoundingClientRect(); if (!r.width || !r.height) return false;
    for (let p = el; p; p = p.parentElement) { if (p.hidden) return false; const c = getComputedStyle(p); if (c.display === 'none' || c.visibility === 'hidden' || +c.opacity === 0) return false; }
    return true; };
  const label = el => (el.tagName.toLowerCase() + (el.id ? '#' + el.id : '') + (typeof el.className === 'string' && el.className.trim() ? '.' + el.className.trim().split(/\s+/)[0] : '') + ' "' + (el.innerText || el.value || el.getAttribute('aria-label') || '').trim().replace(/\s+/g, ' ').slice(0, 25) + '"');
  for (const el of document.querySelectorAll('a[href], button, input:not([type=hidden]), select, textarea, summary, [role=button]')) {
    if (!shown(el)) continue;
    const r = el.getBoundingClientRect(), c = getComputedStyle(el);
    if (r.right <= 0 || r.left >= innerWidth) continue;  // off-screen helpers such as "skip to content"
    if (el.tagName === 'A' && c.display === 'inline' && el.closest('p, li, td, blockquote, small, .helper, .note')) continue;  // a link inside a sentence
    const lab = el.closest('label');
    if ((el.type === 'checkbox' || el.type === 'radio') && lab && lab.getBoundingClientRect().height >= 24) continue;
    if (r.width < 24 || r.height < 24) out.tiny.push(label(el) + ' ' + Math.round(r.width) + 'x' + Math.round(r.height));
    if (/^(INPUT|SELECT|TEXTAREA)$/.test(el.tagName) && !/^(checkbox|radio|range|button|submit|file|color)$/.test(el.type) && parseFloat(c.fontSize) < 16) out.inputs.push(label(el) + ' ' + c.fontSize);
  }
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); const seen = new Set(); let n;
  while ((n = walker.nextNode())) {
    const el = n.parentElement; if (!el || seen.has(el) || !n.nodeValue.trim()) continue; seen.add(el);
    if (el.closest('script, style, noscript, svg') || !shown(el)) continue;
    const fs = parseFloat(getComputedStyle(el).fontSize);
    if (fs < 9) out.smalltext.push(label(el) + ' ' + fs + 'px');
  }
  // Sentences squeezed into a narrow column (words broken in the middle, e.g. "speakin g").
  for (const el of document.querySelectorAll('p, span, strong, b, em, h1, h2, h3, h4, a, button, li, label, small, div')) {
    const own = [...el.childNodes].filter(t => t.nodeType === 3).map(t => t.nodeValue).join('').trim();
    if (own.length < 16 || !/\s/.test(own) || !shown(el)) continue;
    const r = el.getBoundingClientRect(), c = getComputedStyle(el);
    if (r.width >= 100) continue;
    const lh = parseFloat(c.lineHeight) || parseFloat(c.fontSize) * 1.3;
    if (r.height / lh >= 3.5) out.squeezed.push(label(el) + ' ' + Math.round(r.width) + 'px wide');
  }
  for (const k in out) out[k] = [...new Set(out[k])].slice(0, 6);
  return out;
}"""


def test_phone_layout(browser, pw):
    """On phones every button and link is big enough to tap (24px or more), no text is smaller than 9px,
    form fields use 16px text so iPhones don't zoom in, and a phone turned sideways gets the short header."""
    for name in ("iPhone 13", "Galaxy S8"):
        dev = {k: v for k, v in pw.devices[name].items() if k != "default_browser_type"}
        ctx = browser.new_context(**dev, service_workers="block")
        page = ctx.new_page()
        problems = watch(page)
        for path in PAGES:
            page.goto(BASE + path, wait_until="load")
            page.wait_for_timeout(250)
            r = page.evaluate(PHONE_LAYOUT_JS)
            where = f"{name} {path}"
            check(not r["tiny"], f"{where}: too small to tap {r['tiny']}")
            check(not r["smalltext"], f"{where}: text smaller than 9px {r['smalltext']}")
            check(not r["inputs"], f"{where}: form fields under 16px make iPhones zoom in {r['inputs']}")
            check(not r["squeezed"], f"{where}: text squeezed into a narrow column {r['squeezed']}")
        # Listening mode buttons keep their full width (they were once squeezed into a narrow column).
        page.goto(BASE + "pages/listening-test-01.html", wait_until="load")
        page.wait_for_timeout(300)
        info = page.evaluate("""() => { const b = document.getElementById('practice'), s = b.querySelector('strong'), r = document.createRange();
          r.selectNodeContents(s); return {width: b.getBoundingClientRect().width, lines: new Set([...r.getClientRects()].map(x => Math.round(x.top))).size}; }""")
        check(info["width"] >= 200 and info["lines"] == 1, f"{name}: listening 'Practice mode' button is squeezed ({info})")
        no_problems(problems, f"phone layout {name}")
        ctx.close()
    ctx = browser.new_context(viewport={"width": 740, "height": 360}, is_mobile=True, has_touch=True, device_scale_factor=2, service_workers="block")
    page = ctx.new_page()
    for path in ("index.html", "pages/writing.html", "pages/vocabulary.html"):
        page.goto(BASE + path, wait_until="load")
        page.wait_for_timeout(300)
        h = page.evaluate("Math.round(document.querySelector('.topbar').getBoundingClientRect().height)")
        check(h <= 72, f"phone turned sideways, {path}: the header is {h}px tall instead of folding the menu away")
        if page.is_visible("#menuToggle"):
            page.click("#menuToggle")
            page.wait_for_timeout(250)
            links = page.evaluate("[...document.querySelectorAll('.sb-nav a')].filter(a => a.offsetParent).length")
            check(links >= 5, f"phone turned sideways, {path}: the menu shows {links} links")
        else:
            check(False, f"phone turned sideways, {path}: no menu button")
    ctx.close()


CONTRAST_JS = r"""(limit) => {
  const p = s => (s.match(/[\d.]+/g) || []).map(Number);
  const lum = ([r, g, b]) => { const f = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }; return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b); };
  const ratio = (a, b) => { const A = lum(a), B = lum(b); return (Math.max(A, B) + 0.05) / (Math.min(A, B) + 0.05); };
  const blend = (top, under) => { const a = top[3] === undefined ? 1 : top[3]; return [0, 1, 2].map(i => top[i] * a + under[i] * (1 - a)); };
  const bgOf = el => {
    const stack = [];
    for (let e = el; e; e = e.parentElement) {
      const c = getComputedStyle(e);
      if (c.backgroundImage && c.backgroundImage !== 'none' && !/url\(/.test(c.backgroundImage)) {
        const m = c.backgroundImage.match(/rgba?\([^)]+\)/);
        if (m) { const col = p(m[0]); stack.push(col.length === 3 ? [...col, 1] : col); if ((col[3] ?? 1) >= 0.95) break; }
      }
      const col = p(c.backgroundColor);
      if (col.length >= 3) { const a = col.length > 3 ? col[3] : 1; if (a > 0) { stack.push([col[0], col[1], col[2], a]); if (a >= 0.95) break; } }
    }
    let base = document.documentElement.dataset.theme === 'dark' ? [17, 27, 26] : [255, 255, 255];
    for (let i = stack.length - 1; i >= 0; i--) base = blend(stack[i], base);
    return base;
  };
  const out = [], seen = new Set();
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  let n;
  while ((n = walker.nextNode())) {
    const el = n.parentElement, text = n.nodeValue.trim();
    if (!el || seen.has(el) || !text || /^[·•|\/–—-]$/.test(text)) continue;  // separators are decoration
    seen.add(el);
    if (el.closest('script, style, noscript, svg, option, [aria-hidden=true], .sr-only, button:disabled, input:disabled, select:disabled, [aria-disabled=true]')) continue;
    const r = el.getBoundingClientRect(); if (!r.width || !r.height) continue;
    let hidden = false;
    for (let e = el; e; e = e.parentElement) { const c = getComputedStyle(e); if (e.hidden || c.display === 'none' || c.visibility === 'hidden' || +c.opacity < 0.15) { hidden = true; break; } }
    if (hidden) continue;
    const fg = p(getComputedStyle(el).color); if (fg.length < 3) continue;
    const bg = bgOf(el), col = fg.length > 3 ? blend(fg, bg) : fg, cr = ratio(col, bg);
    if (cr < limit) out.push(el.tagName.toLowerCase() + (el.className && typeof el.className === 'string' ? '.' + el.className.trim().split(/\s+/)[0] : '') + ' "' + text.replace(/\s+/g, ' ').slice(0, 25) + '" ' + cr.toFixed(2));
  }
  return [...new Set(out)].slice(0, 6);
}"""


def test_readable_text_light_and_dark(browser, pw):
    """Text is easy to read in light and dark mode (contrast 4:1 or better), on every page and after answers are checked;
    dark mode has no big white boxes."""
    white_box = """() => { const out = [], p = s => (s.match(/\\d+(\\.\\d+)?/g) || []).map(Number);
      for (const el of document.querySelectorAll('body *')) {
        const r = el.getBoundingClientRect(); if (r.width * r.height < 1200 || el.closest('img, svg, canvas, video, audio, picture, figure, .task-image, mark')) continue;
        let hid = false; for (let q = el; q; q = q.parentElement) { const c = getComputedStyle(q); if (q.hidden || c.display === 'none' || c.visibility === 'hidden') { hid = true; break; } }
        if (hid) continue;
        const [R, G, B, A = 1] = p(getComputedStyle(el).backgroundColor);
        if (A >= 0.6 && (R * 299 + G * 587 + B * 114) / 1000 > 200 && !el.querySelector('img')) out.push(el.tagName.toLowerCase() + '.' + [...el.classList].slice(0, 2).join('.') + ' "' + (el.innerText || '').trim().slice(0, 25) + '"');
      }
      return [...new Set(out)].slice(0, 5); }"""
    phone = {k: v for k, v in pw.devices["Galaxy S8"].items() if k != "default_browser_type"}
    for theme in ("light", "dark"):
        ctx = browser.new_context(**phone, service_workers="block")
        ctx.add_init_script(f"try {{ localStorage.setItem('englisity-theme', '{theme}'); }} catch (e) {{}}")
        page = ctx.new_page()
        problems = watch(page)
        def scan(where):
            bad = page.evaluate(CONTRAST_JS, 4.0)
            check(not bad, f"{theme} {where}: hard to read {bad}")
            if theme == "dark":
                boxes = page.evaluate(white_box)
                check(not boxes, f"dark {where}: white boxes {boxes}")
        for path in PAGES:
            page.goto(BASE + path, wait_until="load")
            page.wait_for_timeout(250)
            scan(path)
        for slug in ("redwoods", "full-test-02"):
            page.goto(BASE + f"pages/{slug}.html", wait_until="load")
            page.wait_for_timeout(300)
            choose_practice_mode(page)
            submit_answers(page)
            page.wait_for_timeout(300)
            if page.query_selector("#submitAnyway") and page.is_visible("#submitAnyway"):
                page.click("#submitAnyway")
                page.wait_for_timeout(300)
            scan(f"{slug} after checking")
        page.goto(BASE + "pages/listening-test-01.html", wait_until="load")
        page.wait_for_timeout(300)
        page.click("#practice")
        page.wait_for_timeout(300)
        page.evaluate("document.getElementById('submit').click()")
        page.wait_for_timeout(400)
        scan("listening after checking")
        page.goto(BASE + "pages/writing.html#task1/australia-reservoir-levels", wait_until="load")
        page.wait_for_timeout(400)
        scan("writing Task 1")
        no_problems(problems, f"readable text {theme}")
        ctx.close()



def test_every_test_follows_theme(browser, pw):
    """Owner, 21 Dec: every test follows the student's light/dark setting, on computers too. Reading, Listening and
    Writing exam screens stay dark in dark mode (no switch to light, no big white boxes, readable text), and light
    mode keeps the white test screen."""
    white_box = """() => { const out = [], p = s => (s.match(/\\d+(\\.\\d+)?/g) || []).map(Number);
      for (const el of document.querySelectorAll('body *')) {
        const r = el.getBoundingClientRect(); if (r.width * r.height < 1200 || el.closest('img, svg, canvas, video, audio, picture, figure, .task-image, mark')) continue;
        let hid = false; for (let q = el; q; q = q.parentElement) { const c = getComputedStyle(q); if (q.hidden || c.display === 'none' || c.visibility === 'hidden') { hid = true; break; } }
        if (hid) continue;
        const [R, G, B, A = 1] = p(getComputedStyle(el).backgroundColor);
        if (A >= 0.6 && (R * 299 + G * 587 + B * 114) / 1000 > 200 && !el.querySelector('img')) out.push(el.tagName.toLowerCase() + '.' + [...el.classList].slice(0, 2).join('.'));
      }
      return [...new Set(out)].slice(0, 5); }"""
    screens = [("full-test-05", "#practiceModeButton", "main#fullTest"), ("five-senses", "#examModeButton", "main#fullTest"),
               ("life-on-mars", "#practiceModeButton", "main.ie-screen"), ("redwoods", "#practiceModeButton", "main.ie-screen"),
               ("listening-test-01", "#practice", "body.ie-listen"), ("mock-02-listening", "#exam", "body.ie-listen"),
               ("mock-01-writing", None, "body.ie-write"), ("writing.html#task2/climate", "#wmPractice", "body.ie-pwrite")]
    for theme in ("dark", "light"):
        ctx = browser.new_context(**DESKTOP, service_workers="block")
        ctx.add_init_script(f"try {{ localStorage.setItem('englisity-theme', '{theme}'); }} catch (e) {{}}")
        page = ctx.new_page()
        problems = watch(page)
        for slug, start, screen in screens:
            page.goto(BASE + "pages/" + (slug if "." in slug else slug + ".html"), wait_until="load")
            page.wait_for_timeout(500)
            if start:
                page.click(start)
                page.wait_for_timeout(500)
            where = f"laptop {theme} {slug}"
            check(page.locator(screen).count() > 0, f"{where}: the exam screen ({screen}) did not open")
            check(page.evaluate("document.documentElement.dataset.theme") == theme, f"{where}: the test switched the page to {page.evaluate('document.documentElement.dataset.theme')} mode")
            bg = page.evaluate("(() => { const m = (getComputedStyle(document.body).backgroundColor.match(/\\d+/g) || []).map(Number); return (m[0] * 299 + m[1] * 587 + m[2] * 114) / 1000; })()")
            check(bg < 60 if theme == "dark" else bg > 200, f"{where}: page background does not match the {theme} setting (brightness {bg:.0f})")
            if theme == "dark":
                boxes = page.evaluate(white_box)
                check(not boxes, f"{where}: white boxes {boxes}")
            bad = page.evaluate(CONTRAST_JS, 4.0)
            check(not bad, f"{where}: hard to read {bad}")
        no_problems(problems, f"tests follow theme {theme}")
        ctx.close()

def test_new_visitors_and_latest(browser, pw):
    """A first visit shows no empty streak or dashboard; the home page lists the latest questions newest first;
    the writing page lists its four newest tasks; speaking says how recent its questions are; 'Save resource' on a
    writing task saves that task without opening it."""
    ctx = browser.new_context(**DESKTOP, service_workers="block")
    page, problems = open_page(ctx, "index.html", 600)
    check(not page.is_visible(".eng-progress"), "a first-time visitor sees the 0-day streak strip")
    check(not page.is_visible("#myDashboard"), "a first-time visitor sees an empty dashboard")
    dates = page.evaluate("[...document.querySelectorAll('#latest .latest-list time')].map(t => t.getAttribute('datetime'))")
    check(3 <= len(dates) <= 6, f"home 'Latest questions and tests' shows {len(dates)} items")
    check(dates == sorted(dates, reverse=True), f"home latest items are not newest first: {dates}")
    # Writing: the four newest tasks, newest first, and each opens its task.
    page.goto(BASE + "pages/writing.html")
    page.wait_for_timeout(500)
    info = page.evaluate("""() => ({
      shown: [...document.querySelectorAll('#writingLatestList a')].map(a => [a.getAttribute('href'), a.querySelector('time').getAttribute('datetime')]),
      newest: [...document.querySelectorAll('.task-library-card[data-sort-date]')].map(c => c.dataset.sortDate).sort().reverse().slice(0, 4)})""")
    check(page.is_visible("#writingLatest") and len(info["shown"]) == 4, f"writing page does not list 4 latest questions: {info['shown']}")
    check([d for _, d in info["shown"]] == info["newest"], f"writing latest list is not the newest tasks: {info}")
    href = info["shown"][0][0] if info["shown"] else ""
    page.click("#writingLatestList a >> nth=0")
    page.wait_for_timeout(400)
    check(page.evaluate("location.hash") == href and (page.is_visible("#task1Workspace") or page.is_visible("#task2Workspace")), f"latest question link {href} does not open its task")
    check(not page.is_visible("#writingLatest"), "the latest list still shows inside an open task")
    page.go_back()
    page.wait_for_timeout(400)
    check(page.is_visible("#writingLatest") and page.is_visible("#taskChooser"), "Back does not return to the writing start page with the latest list")
    # Save resource on a writing card: saved under the task's own address, and the task does not open.
    page.goto(BASE + "pages/writing.html#task2")
    page.wait_for_timeout(500)
    card = page.locator("#task2TaskGrid .task-library-card").first
    tid = card.get_attribute("data-open-task2-detail")
    card.locator(".eng-save").click()
    page.wait_for_timeout(300)
    saved = page.evaluate("JSON.parse(localStorage.getItem('englisity-bookmarks-v1') || '[]').map(b => b.url)")
    check(any(u.endswith("#task2/" + tid) for u in saved), f"'Save resource' on a writing task saved {saved}")
    check(page.is_visible("#task2Library") and not page.is_visible("#task2Workspace"), "'Save resource' on a writing card also opened the task")
    page.goto(BASE + "index.html")
    page.wait_for_timeout(500)
    check(page.is_visible(".eng-progress") or (page.is_visible(".sb") and page.is_visible(".sb-streak")), "after saving something, neither the progress strip nor the sidebar shows progress")
    # Speaking: "questions reported up to <newest date>".
    page.goto(BASE + "pages/speaking.html")
    page.wait_for_timeout(500)
    newest = page.evaluate("""() => { const b = window.EnglisitySpeakingBank, order = {October: 10, November: 11, December: 12, January: 13, February: 14, March: 15, April: 16, May: 17, June: 18, July: 19, August: 20, September: 21};
      const v = d => { const [m, n] = String(d || '').split(' '); return (order[m] || 0) * 100 + Number(n || 0); };
      return Object.values(b.sets).flatMap(set => set.flatMap(t => t.questions)).map(q => b.reported(q)).reduce((a, d) => v(d) > v(a) ? d : a, ''); }""")
    fresh = page.inner_text("#speakingFresh") if page.is_visible("#speakingFresh") else ""
    check(bool(newest) and newest in fresh, f"speaking page says {fresh!r}; newest reported date is {newest!r}")
    no_problems(problems, "new visitors and latest lists")
    ctx.close()


def test_speaking_reports(browser, pw):
    """New reports in js/speaking-reports.js reach the Speaking page: new questions join (or create) their topic,
    a question already on the site only gets the newer date, cue cards keep their own points, bad entries are skipped."""
    fake = """window.ENGLISITY_SPEAKING_REPORTS = [
      { date: "2027-01-05", part: 1, topic: "Hometown", q: "Where is your hometown?" },
      { date: "2027-01-06", part: 3, topic: "Zebra test topic", q: ["Is this a test question for Part 3?"] },
      { date: "2027-01-07", part: 2, topic: "Zebra test cards", q: "Describe a test cue card you answered.",
        says: ["what it was", "when you saw it", "who was there", "and explain how you felt."] },
      { part: 2, topic: "Broken", q: "Describe something without a date." }
    ];"""
    ctx = browser.new_context(**DESKTOP, service_workers="block")
    ctx.route("**/js/speaking-reports.js*", lambda route: route.fulfill(status=200, content_type="text/javascript", body=fake))
    page, problems = open_page(ctx, "pages/speaking.html", 700)
    info = page.evaluate("""() => { const b = window.EnglisitySpeakingBank, all = p => b.sets[p].flatMap(t => t.questions);
      const count = (p, q) => all(p).filter(x => x === q).length;
      return { home: b.reported("Where is your hometown?"), homeCount: count(1, "Where is your hometown?"),
        p3: b.sets[3].some(t => t.topic === "Zebra test topic" && t.questions.includes("Is this a test question for Part 3?")),
        p3date: b.reported("Is this a test question for Part 3?"),
        card: b.sets[2].some(t => t.topic === "Zebra test cards"), broken: all(2).includes("Describe something without a date.") }; }""")
    check(info["home"] == "January 5" and info["homeCount"] == 1, f"a repeated question should only get the newer date: {info}")
    check(info["p3"] and info["p3date"] == "January 6", f"a new Part 3 question was not added with its date: {info}")
    check(info["card"] and not info["broken"], f"new cue card missing or a bad entry was added: {info}")
    check("January 7" in page.inner_text("#speakingFresh"), "the 'reported up to' note did not move to the newest report")
    page.click('[data-part="2"]')
    page.wait_for_timeout(250)
    page.evaluate("[...document.querySelectorAll('#topicGrid button, .topic-card')].find(b => b.innerText.startsWith('Zebra test cards')).click()")
    page.wait_for_timeout(150)
    page.evaluate("document.querySelector('#questionList .question-item button').click()")
    page.wait_for_timeout(150)
    prompts = page.evaluate("[...document.querySelectorAll('#cueCardPrompts li')].map(l => l.textContent.trim())")
    check(prompts == ["what it was", "when you saw it", "who was there", "and explain how you felt."], f"new cue card shows the wrong points: {prompts}")
    check("January 7" in page.inner_text("#practiceReportedDate"), "new cue card does not show its reported date")
    no_problems([p for p in problems if "speaking-reports.js: entry 4 skipped" not in p], "speaking reports")
    ctx.close()


def test_ai_writing_check(browser, pw):
    """'Check my writing with AI' sends the open task (with Task 1 chart figures) and shows bands, advice and
    corrections; short answers get a warning first; the daily limit and errors show clear messages."""
    import json as _json
    sent = []
    reply = {"status": 200, "body": {"ok": True, "task": 2, "words": 260, "left": 4, "provider": "workers-ai", "bands": {"TR": 6, "CC": 6, "LR": 5, "GRA": 6}, "overall": 6.0,
             "summary": "A clear answer <b>not bold</b>.", "strengths": ["Clear position"], "improvements": [{"criterion": "LR", "advice": "Use more precise words."}],
             "corrections": [{"original": "more crimes", "better": "more crime", "why": "uncountable"}]}}
    def handle(route):
        sent.append(_json.loads(route.request.post_data))
        route.fulfill(status=reply["status"], content_type="application/json", body=_json.dumps(reply["body"]))
    for name, dev in (("laptop", DESKTOP), ("phone", {k: v for k, v in pw.devices["iPhone 13"].items() if k != "default_browser_type"})):
        ctx = browser.new_context(**dev, service_workers="block")
        ctx.route("**/api/writing-check", handle)
        page, problems = open_page(ctx, "pages/writing.html#task2/youth-crime", 600)
        page.click("#wmPractice")
        wrap = "#task2Workspace [data-ai-check]"
        # Laptops: the exam screen's bottom-bar button (what a student sees); phones: the button under the answer.
        btn = "#task2Workspace .ie-pcheck" if name == "laptop" else wrap + " .ai-check-btn"
        check(page.is_visible(btn), f"{name}: no AI check button on a Task 2 question")
        if name == "laptop":
            check(page.evaluate("document.body.classList.contains('ie-pwrite')") and page.is_visible("#task2Workspace .ie-ptop") and page.is_visible("#task2Workspace .ie-pbar"), "laptop: Writing practice does not use the IELTS exam screen")
            check(page.inner_text("#task2Workspace .ie-wtime b") in ("40:00", "39:59", "39:58"), "laptop: the 40-minute Task 2 timer does not start when Practice mode is chosen")
            check(not page.is_visible(wrap + " .ai-check-btn"), "laptop: the old AI button shows inside the exam screen")
        else:
            check(not page.is_visible("#task2Workspace .ie-ptop"), "phone: the exam screen top bar shows on a phone")
        page.fill("#task2Draft", "word " * 120)
        if name == "laptop":
            check("120 words" in page.inner_text("#task2Workspace .ie-pcount"), "laptop: the word count under the answer is wrong")
        before = len(sent)
        page.click(btn)
        page.wait_for_timeout(200)
        check("120 words" in page.inner_text(wrap + " .ai-result") and len(sent) == before, f"{name}: a short essay is sent without a warning")
        if name == "laptop":
            check(page.is_visible(wrap + " .ai-result") and not page.is_visible("#task2Prompt"), "laptop: AI feedback does not open on the left in place of the task")
        page.click(btn)
        page.wait_for_selector(wrap + " .ai-overall", timeout=5000)
        out = page.inner_text(wrap + " .ai-result")
        check(sent and sent[-1]["task"] == 2 and "committing more crimes" in sent[-1]["question"] and len(sent[-1]["essay"].split()) == 120, f"{name}: wrong data sent {sent[-1:]}")
        check("6.0" in out and "Task Response" in out and "Lexical Resource" in out and "more crime" in out and "Use more precise words." in out, f"{name}: result missing parts: {out[:300]}")
        check(page.locator(wrap + " .ai-result b").count() == 0, f"{name}: AI text is shown as HTML")
        if name == "laptop":
            page.click("#task2Workspace .ie-ptab[data-view=task]")
            check(page.is_visible("#task2Prompt") and not page.is_visible(wrap + " .ai-result"), "laptop: the Task tab does not bring the question back")
        reply["status"], reply["body"] = 200, {"error": "limit", "limit": 5}
        page.click(btn)
        page.wait_for_timeout(400)
        check("today's 5 free AI checks" in page.inner_text(wrap + " .ai-result"), f"{name}: daily limit message missing")
        reply["status"], reply["body"] = 200, {"error": "ai-failed"}
        page.click(btn)
        page.wait_for_timeout(400)
        check("try again" in page.inner_text(wrap + " .ai-result"), f"{name}: error message missing")
        reply["status"], reply["body"] = 200, dict(reply["body"])
        # Task 1 sends the chart figures.
        reply["body"] = {"ok": True, "task": 1, "words": 170, "left": 3, "bands": {"TA": 5, "CC": 6, "LR": 6, "GRA": 6}, "overall": 6.0, "summary": "", "strengths": [], "improvements": [], "corrections": []}
        page.goto(BASE + "pages/writing.html#task1/australia-reservoir-levels")
        page.wait_for_timeout(500)
        page.click("#wmPractice")
        page.fill("#task1Draft", "word " * 170)
        page.click("#task1Workspace .ie-pcheck" if name == "laptop" else "#task1Workspace [data-ai-check] .ai-check-btn")
        page.wait_for_selector("#task1Workspace .ai-overall", timeout=5000)
        check(sent[-1]["task"] == 1 and "Darwin 45 / 25" in sent[-1]["data"], f"{name}: Task 1 chart figures not sent {sent[-1]}")
        check("Task Achievement" in page.inner_text("#task1Workspace .ai-result"), f"{name}: Task 1 result is not on Task Achievement")
        reply["status"], reply["body"] = 200, {"ok": True, "task": 2, "words": 260, "left": 4, "bands": {"TR": 6, "CC": 6, "LR": 5, "GRA": 6}, "overall": 6.0, "summary": "A clear answer <b>not bold</b>.", "strengths": ["Clear position"], "improvements": [{"criterion": "LR", "advice": "Use more precise words."}], "corrections": [{"original": "more crimes", "better": "more crime", "why": "uncountable"}]}
        no_problems(problems, f"AI writing check {name}")
        ctx.close()


def test_ai_speaking_check(browser, pw):
    """'Check my answer with AI' (practice) and 'Get my estimated band' (end of a mock) send the recordings
    with their questions and show bands, transcript and corrections. Uses Chrome's fake microphone."""
    import json as _json
    fake = pw.chromium.launch(args=["--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream"])
    sent = []
    reply = {"ok": True, "mode": "answer", "left": 7, "cost": 1, "bands": {"FC": 6, "LR": 6, "GRA": 5, "P": 6}, "overall": 6.0,
             "summary": "Clear answer.", "strengths": ["Good ideas"], "improvements": [{"criterion": "GRA", "advice": "Use the past tense for past events."}],
             "corrections": [{"original": "I go there yesterday", "better": "I went there yesterday", "why": "past tense"}],
             "transcripts": [{"part": 2, "text": "I go there yesterday with my friends", "words": 7, "seconds": 4, "wpm": 105}]}
    def handle(route):
        body = route.request.post_data_buffer or b""
        sent.append({"size": len(body), "meta": _json.loads(re.search(rb'name="meta"\r\n\r\n(.*?)\r\n--', body, re.S).group(1)), "files": len(re.findall(rb'name="audio\d"', body))})
        route.fulfill(status=200, content_type="application/json", body=_json.dumps(reply))
    ctx = fake.new_context(**DESKTOP, service_workers="block", permissions=["microphone"])
    ctx.route("**/api/speaking-check", handle)
    page, problems = open_page(ctx, "pages/speaking.html#part2/0/0", 700)
    page.click("#startRecording")
    page.wait_for_timeout(9500)
    page.click("#stopRecording")
    page.wait_for_selector("#practiceAi .speak-ai-btn", state="visible", timeout=5000)
    page.click("#practiceAi .speak-ai-btn")
    page.wait_for_selector("#practiceAi .ai-overall", timeout=8000)
    out = page.inner_text("#practiceAi .ai-result")
    meta = sent[-1]["meta"] if sent else {}
    check(sent and meta.get("mode") == "answer" and sent[-1]["files"] == 1 and meta["parts"][0]["part"] == 2 and "You should say" in meta["parts"][0]["questions"][0] and meta["parts"][0]["seconds"] >= 9, f"practice answer sent wrongly: {meta}")
    check("6.0" in out and "Pronunciation" in out and "I went there yesterday" in out and "Fluency and Coherence" in out, f"practice result missing parts: {out[:300]}")
    page.click("#practiceAi .ai-transcript summary")
    check("about 105 words a minute" in page.inner_text("#practiceAi .ai-transcript"), "transcript is not shown")
    # Full mock with recording: one AI recording per part (Part 2 only while talking).
    reply["mode"] = "mock"
    page.goto(BASE + "pages/speaking.html#mock/1")
    page.wait_for_timeout(500)
    page.check("#mockRecord")
    page.click("#mockBegin")
    page.wait_for_timeout(600)
    for _ in range(40):
        if page.query_selector(".mock-end"):
            break
        if page.query_selector("#mockNotes"):
            page.fill("#mockNotes", "notes")
        page.click("#mockNext")
        page.wait_for_timeout(700)
    page.wait_for_selector("#mockAi .speak-ai-btn", timeout=8000)
    page.click("#mockAi .speak-ai-btn")
    page.wait_for_selector("#mockAi .ai-overall", timeout=8000)
    meta = sent[-1]["meta"]
    parts = [p["part"] for p in meta["parts"]]
    check(meta["mode"] == "mock" and parts == [1, 2, 3] and sent[-1]["files"] == 3, f"mock sent {parts} with {sent[-1]['files']} recordings")
    check(len(meta["parts"][0]["questions"]) >= 8 and "You should say" in meta["parts"][1]["questions"][0] and len(meta["parts"][2]["questions"]) == 5, "mock questions not sent with each part")
    check(sent[-1]["size"] < 2_000_000, f"mock upload is {sent[-1]['size']} bytes")
    no_problems(problems, "AI speaking check")
    ctx.close()
    fake.close()


def test_home_first_screen(browser, pw):
    """Home page: on a phone the headline and the main button are on the first screen, the skill tiles
    lead to every skill, and every number on the page matches the real content (so it never goes stale)."""
    phone = {k: v for k, v in pw.devices["iPhone 13"].items() if k != "default_browser_type"}
    ctx = browser.new_context(**phone, service_workers="block")
    page, problems = open_page(ctx, "index.html", 500)
    vh = page.evaluate("innerHeight")
    # New visitors (25 Dec): the first question of the level test, with all its answers, is on the first screen.
    box = page.locator(".dq-opts").bounding_box()
    check(box and box["y"] + box["height"] <= vh, f"phone: the first question is below the first screen ({box}, screen {vh})")
    check("IELTS" in page.inner_text(".dash-banner") and "band" in page.inner_text(".dash-banner"), "new visitor: the home banner does not say what the site gives")
    page.evaluate("localStorage.setItem('englisity-level-v1', '{}')")
    page.reload()
    page.wait_for_timeout(400)
    box = page.locator(".dash-banner .dash-act-pri").bounding_box()
    check(box and box["y"] + box["height"] <= vh, f"phone: the main button is below the first screen ({box}, screen {vh})")
    # Since Today's plan (23 Dec) the plan comes first and the skills follow it.
    plan_top = page.evaluate("document.getElementById('plan').getBoundingClientRect().top")
    check(plan_top < vh, f"phone: Today's plan starts below the first screen ({plan_top}px, screen {vh})")
    check(not page.is_visible("#dashNext"), "phone: a new visitor sees the 'continue' card")
    check(not page.is_visible(".dash-calgrid") and page.is_visible(".dash-cal-invite"), "phone: a new visitor sees an empty calendar instead of the invitation")
    page.evaluate("localStorage.setItem('englisity-mock-results-v1', JSON.stringify({'mock-03': {listening: {at: Date.now(), band: 6.5}}}))")
    page.reload()
    page.wait_for_timeout(400)
    pri = page.locator(".dash-banner .dash-act-pri")
    check("Continue Mock Test 3" in pri.inner_text() and pri.get_attribute("href").endswith("mock-03-reading.html") and page.is_visible("#dashNext"),
          "phone: a returning student's main button does not continue the unfinished mock")
    page.evaluate("localStorage.removeItem('englisity-mock-results-v1')")
    page.reload()
    page.wait_for_timeout(400)
    check("IELTS" in page.inner_text(".dash-banner") and "band" in page.inner_text(".dash-banner"), "the home banner does not say what the site gives")
    page.click("#qodOpts button[data-v='NOT GIVEN']")
    page.wait_for_timeout(200)
    check(page.is_visible("#qodWhy") and page.locator("#qodOpts button.right").count() == 1, "question of the day does not show the answer")
    links = page.evaluate("[...document.querySelectorAll('.hm-skills a')].map(a => a.getAttribute('href'))")
    links += [page.get_attribute("#dashNextBtn", "href")]
    for want in ("pages/mock-tests.html", "pages/listening.html", "pages/reading.html", "pages/writing.html", "pages/speaking.html"):
        check(want in links, f"home skill tiles miss {want}")
    shown = page.evaluate("Object.fromEntries([...document.querySelectorAll('[data-count]')].map(b => [b.dataset.count, +b.textContent]))")
    # The real numbers
    real = {}
    real["mock-tests"] = len(re.findall(r'\{id:"mock-\d+"', open("pages/mock-tests.html", encoding="utf-8").read()))
    real["listening-tests"] = len(glob.glob("pages/listening-test-*.html"))
    real["reading-full"] = len(glob.glob("pages/full-test-*.html"))
    passages = set()
    for f in ("pages/passage-1.html", "pages/passage-2.html", "pages/passage-3.html"):
        passages |= {h for h in re.findall(r'href="([\w-]+\.html)"', open(f, encoding="utf-8").read())
                     if os.path.exists("pages/" + h) and h.replace(".html", "") in READING_TESTS and not h.startswith(("full-test", "mock-"))}
    real["reading-passages"] = len(passages)
    w = open("pages/writing.html", encoding="utf-8").read()
    real["writing-tasks"] = len(re.findall(r'data-open-task-detail="', w)) + len(re.findall(r'data-open-task2-detail="', w))
    real["speaking-mocks"] = open("js/speaking-mock.js", encoding="utf-8").read().count("{ p1:")
    real["articles"] = len(glob.glob("articles/*.html"))
    page.goto(BASE + "pages/speaking.html"); page.wait_for_timeout(500)
    real["speaking-cue"] = page.evaluate("window.EnglisitySpeakingBank.sets[2].reduce((a, c) => a + c.questions.length, 0)")
    page.goto(BASE + "pages/vocabulary.html"); page.wait_for_timeout(500)
    m = re.search(r"(\d+) words in (\d+) topics", page.inner_text("body"))
    real["vocab-words"], real["vocab-topics"] = (int(m.group(1)), int(m.group(2))) if m else (None, None)
    page.goto(BASE + "pages/podcasts.html"); page.wait_for_timeout(600)
    real["podcasts"] = page.evaluate("document.querySelectorAll('.resource-card, .library-card, article').length")
    for k, v in real.items():
        check(shown.get(k) == v, f"home page says {k} = {shown.get(k)}, but the site has {v}: update the number in index.html")
    no_problems(problems, "home first screen")
    ctx.close()
    # Returning student with an unfinished mock test sees a Continue card that opens the next section.
    ctx = browser.new_context(**DESKTOP, service_workers="block")
    ctx.add_init_script("try { localStorage.setItem('englisity-mock-results-v1', JSON.stringify({'mock-02': {listening: {at: Date.now(), score: 30, total: 40, band: 7}}})); } catch (e) {}")
    page, problems = open_page(ctx, "index.html", 500)
    check("Continue Full Mock Test 2" in page.inner_text("#dashNext") and "Reading is next" in page.inner_text("#dashNext"), "returning student: no 'Continue Full Mock Test' card on the home page")
    check(page.get_attribute("#dashNextBtn", "href") == "pages/mock-02-reading.html", "the Continue button does not open the next section")
    no_problems(problems, "home resume")
    ctx.close()


def test_my_progress(browser, pw):
    """My progress shows real results: finished tests and AI checks are kept on the device and turned into
    an estimated band per skill, an overall band when all four skills have one, and a list of recent results."""
    ctx = browser.new_context(**DESKTOP, service_workers="block")
    page, problems = open_page(ctx, "pages/progress.html", 400)
    check(page.is_visible("#pgEmpty") and "Page visits" not in page.inner_text("main"), "a new student does not see the empty state on My progress")
    check(page.locator('.sb-nav a.on').inner_text().strip() == "My progress", "sidebar does not highlight My progress")
    # Finish a 40-question listening test and get Writing and Speaking marked (the same calls the site makes).
    page.goto(BASE + "pages/listening-test-01.html")
    page.wait_for_timeout(300)
    page.evaluate("EnglisityTrack.finish(30, 40); EnglisityTrack.finish(30, 40)")
    page.goto(BASE + "pages/passage-1.html")
    page.wait_for_timeout(300)
    page.evaluate("document.body.classList.add('exam-mode'); EnglisityTrack.finish(27, 40, 'Reading: Full test')")
    page.evaluate("EnglisityTrack.finish(12, 18, 'AI writing check: Task 2 youth-crime'); EnglisityTrack.finish(13, 18, 'AI speaking check: answer')")
    page.goto(BASE + "pages/progress.html")
    page.wait_for_timeout(400)
    skills = page.evaluate("Object.fromEntries([...document.querySelectorAll('.pg-skill[data-skill]')].map(a => [a.dataset.skill, a.querySelector('b').textContent]))")
    check(skills == {"listening": "7.0", "reading": "6.5", "writing": "6.0", "speaking": "6.5"}, f"bands per skill: {skills}")
    check(page.is_visible("#pgOverall") and page.inner_text("#pgOverall b") == "6.5", "no overall band when all four skills have one")
    items = page.locator("#pgRecent li").count()
    check(items == 4, f"recent results should list 4 (the duplicate listening result once), got {items}")
    check("Exam mode" in page.inner_text("#pgRecent") and "30 / 40" in page.inner_text("#pgRecent"), "recent results miss scores or the exam-mode tag")
    # Old home dashboard link goes to the new page; the home page no longer shows page visits.
    page.goto(BASE + "index.html#myDashboard")
    page.wait_for_timeout(600)
    check(page.url.endswith("pages/progress.html"), f"old dashboard link opens {page.url}")
    no_problems(problems, "my progress")
    ctx.close()
    phone = {k: v for k, v in pw.devices["iPhone 13"].items() if k != "default_browser_type"}
    ctx = browser.new_context(**phone, service_workers="block")
    page, problems = open_page(ctx, "pages/progress.html", 400)
    check(page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"), "My progress is wider than a phone screen")
    no_problems(problems, "my progress phone")
    ctx.close()


def test_full_mock_test(browser, pw):
    """Full Mock Test 1: Writing and Speaking sections save their results, the hub shows progress, a resume
    banner and the estimated band; the sidebar menu shows on laptops (not on phones or exam screens)."""
    import json as _json
    ctx = browser.new_context(**DESKTOP, service_workers="block")
    marked = []
    def fake_mark(route):
        t = _json.loads(route.request.post_data)["task"]
        marked.append(t)
        route.fulfill(status=200, content_type="application/json", body=_json.dumps({"ok": True, "task": t, "words": 200, "left": 3, "bands": {"TR": 6, "CC": 6, "LR": 6, "GRA": 6},
            "overall": 6.0 if t == 1 else 7.0, "summary": "Fine.", "strengths": [], "improvements": [], "corrections": []}))
    ctx.route("**/api/writing-check", fake_mark)
    page, problems = open_page(ctx, "pages/mock-tests.html", 500)
    check(page.is_hidden("#mkScore") and page.is_hidden("#mkResume"), "a new student already sees a band card or a resume banner")
    check(page.is_visible(".sb") and not page.is_visible(".topbar"), "laptop: the sidebar menu is not shown")
    links = page.evaluate("[...document.querySelectorAll('.sb-nav a')].map(a => a.textContent.trim())")
    check(links[:2] == ["Home", "Full mock tests"] and "Vocabulary" in links and "My progress" in links, f"sidebar links: {links}")
    check(page.locator(".sb-nav a.on").inner_text().strip() == "Full mock tests", "sidebar does not highlight the current page")
    page.click(".mk-card .mk-btn.pri")
    page.wait_for_timeout(400)
    check(page.url.endswith("mock-04-listening.html"), f"Start test on the newest mock opens {page.url}")
    page.go_back()
    page.wait_for_timeout(300)
    titles = page.evaluate("[...document.querySelectorAll('.mk-card h3')].map(h => h.textContent)")
    check(titles == ["Full Mock Test 4", "Full Mock Test 3", "Full Mock Test 2", "Full Mock Test 1"] and "Coming soon" not in page.inner_text("main"), f"hub cards: {titles}")
    page.click(".mk-card:nth-child(4) .mk-btn.pri")
    page.wait_for_timeout(400)
    check(page.url.endswith("mock-01-listening.html"), f"Start Full Mock Test 1 opens {page.url}")
    check(not page.is_visible(".sb") or page.evaluate("document.querySelector('.sb').getBoundingClientRect().right <= Math.min(...[...document.querySelectorAll('main, .wrap, #testArea, .test-main')].filter(e => e.offsetParent).map(e => e.getBoundingClientRect().left)) + 1"), "the sidebar covers part of an exam screen")
    page.click("#exam")
    page.wait_for_timeout(900)
    check(not page.is_visible(".sb"), "the sidebar still shows while the Listening exam is running")
    # Computer-delivered IELTS Listening screen: part bar, Review box, arrows move across parts, white even in dark mode
    check(page.is_visible(".ie-lpart") and "Part 1" in page.inner_text(".ie-lpart") and page.is_visible("#ieLReview"), "Listening test: the IELTS part bar or Review box is missing")
    for _ in range(10):
        page.click(".ie-next")
    page.wait_for_timeout(400)
    check("Part 2" in page.inner_text(".ie-lpart") and "11–20" in page.inner_text(".ie-lpart"), "Listening test: › does not move on to Part 2")
    check(page.evaluate("getComputedStyle(document.querySelector('.audio-panel')).position") == "fixed", "Listening test: the top bar is not fixed")
    for n in (1, 2, 3, 4):
        page.goto(BASE + f"pages/mock-0{n}-speaking.html")
        page.wait_for_timeout(400)
        check(f"MOCK {n}" in page.inner_text("main").upper() and page.is_visible("#mockSection .mock-start, #mockSection button, #mockSection .mock-primary"), f"Full Mock Test {n} Speaking does not open its own speaking test")
    page.goto(BASE + "pages/mock-02-speaking.html")
    page.wait_for_timeout(400)
    t = page.inner_text("#mockSection")
    check(page.is_visible(".mock-start") and "MOCK 2" in t and "work or studies and street markets" in t and not page.is_visible(".card-link"), "Full Mock Test 2 Speaking does not open its own test")
    page.goto(BASE + "pages/mock-02-writing.html")
    page.wait_for_timeout(300)
    check("mobile phones" in page.inner_text("#mwTask1") and page.evaluate("document.querySelector('.mw-chart').naturalWidth") > 0, "Full Mock Test 2 Writing Task 1 or its chart is missing")
    check(page.is_visible(".ie-wtop") and page.is_visible(".ie-wpart") and not page.is_visible(".sb") and not page.is_visible(".eng-timer")
          and page.evaluate("document.querySelector('#task1Draft').getBoundingClientRect().left > innerWidth/2 - 5"), "Writing mock: the IELTS screen (top bar, task left, answer right, no practice timer) is missing")
    # Writing: answers are kept, finishing saves the section.
    page.goto(BASE + "pages/mock-01-writing.html")
    page.wait_for_timeout(400)
    page.fill("#task1Draft", "word " * 160)
    page.reload()
    page.wait_for_timeout(400)
    check(len(page.input_value("#task1Draft").split()) == 160, "writing is not saved after a reload")
    check("Darwin" not in page.content() and "Quality of air in cities" in page.get_attribute(".mw-chart", "alt"), "Task 1 chart missing")
    page.click('.mw-tab[data-task="2"]')
    check(page.is_visible("#task2Draft") and not page.is_visible("#task1Draft"), "Task 2 tab does not switch tasks")
    page.fill("#task2Draft", "word " * 260)
    check(page.query_selector_all(".ai-check-btn:visible") == [] and "Check my writing" not in page.inner_text("main"), "an AI check is offered in the middle of the mock exam")
    page.click("#mwFinish")
    page.wait_for_timeout(1200)
    check(page.is_visible("#mwSummary") and "mock-01-speaking.html" in page.inner_html("#mwSummary"), "finishing writing does not lead to Speaking")
    check(sorted(marked) == [1, 2] and "6.5" in page.inner_text("#mwBand"), f"after finishing, both tasks are not marked by AI: {marked}, {page.inner_text('#mwBand')!r}")
    check(page.is_hidden("#task1Draft") and page.is_hidden("#mwFinish"), "the exam is still editable after finishing")
    check(page.evaluate("EnglisityMock.get('mock-01').writing.band") == 6.5, "the Writing band is not saved for the hub")
    # Speaking: the fixed mock runs to the end and is saved.
    page.goto(BASE + "pages/mock-01-speaking.html")
    page.wait_for_timeout(500)
    page.uncheck("#mockRecord")
    page.click("#mockBegin")
    page.wait_for_timeout(300)
    asked = set()
    for _ in range(40):
        if page.query_selector(".mock-end"):
            break
        q = page.query_selector(".mock-q")
        if q:
            asked.add(q.inner_text().strip())
        if page.query_selector("#mockNotes"):
            page.fill("#mockNotes", "notes")
        page.click("#mockNext")
        page.wait_for_timeout(100)
    page.wait_for_timeout(400)
    check(page.query_selector(".mock-end") is not None, "the speaking section does not reach its end screen")
    check(any("expensive watches" in a for a in asked) and any("traditional products" in a for a in asked), f"speaking questions missing: {sorted(asked)[:5]}")
    check("Describe a traditional product that is made in your country." in page.text_content(".mock-review"), "the cue card is not on the end screen")
    page.goto(BASE + "pages/mock-tests.html")
    page.wait_for_timeout(400)
    check(page.is_visible("#mkResume") and "Listening next" in page.inner_text("#mkResume"), "the hub does not offer to resume with Listening")
    page.evaluate("EnglisityMock.save('mock-01', 'listening', {score: 30, total: 40, band: EnglisityMock.listeningBand(30)}); EnglisityMock.save('mock-01', 'reading', {score: 27, total: 40, band: EnglisityMock.readingBand(27)}); EnglisityMock.save('mock-01', 'writing', {band: 6}); EnglisityMock.save('mock-01', 'speaking', {band: 6})")
    page.reload()
    page.wait_for_timeout(400)
    check(page.inner_text("#mkBig").strip() == "6.5" and "ALL 4 PARTS DONE" in page.inner_text("#mkConf"), f"overall band for 7/6.5/6/6 should be 6.5, got {page.inner_text('#mkBig')}")
    # Exam-day flow: each section leads into the next by itself; a 10-minute break before Speaking.
    # The recording ending straight after the click still starts the checking time, and the time follows the clock
    # (a slowed-down background tab must not get extra minutes).
    page.goto(BASE + "pages/mock-01-listening.html")
    page.wait_for_timeout(300)
    page.evaluate("document.getElementById('exam').click(); document.getElementById('audio').dispatchEvent(new Event('ended'))")
    page.wait_for_timeout(600)
    check("Time to check your answers" in page.inner_text(".ie-xplayer"), "the checking time is missed when the recording ends right after the start")
    page.evaluate("const real = Date.now; Date.now = () => real() + 100000")
    page.wait_for_timeout(600)
    left = re.search(r"(\d):(\d\d)", page.inner_text(".ie-xplayer"))
    check(left and int(left[1]) == 0 and int(left[2]) <= 20, "the checking time does not follow the clock")
    page.goto(BASE + "pages/mock-01-listening.html")
    page.wait_for_timeout(300)
    page.click("#exam")
    page.evaluate("document.getElementById('audio').dispatchEvent(new Event('ended'))")
    try:  # wait for the countdown itself, so a slow computer does not fail the check
        page.wait_for_function("/Time to check your answers[\\s\\S]*1:5\\d/.test(document.querySelector('.ie-xplayer')?.innerText || '')", timeout=8000)
    except Exception:
        pass
    xp = page.inner_text(".ie-xplayer")
    check("Time to check your answers" in xp and "1:5" in xp, "after the recording ends there is no 2-minute checking time")
    check(not page.is_visible("#status") and not page.is_visible(".ie-lstatus") and page.query_selector_all(".ie-xcheck").__len__() == 0, "the checking time is shown more than once, or as a button")
    page.evaluate("document.getElementById('submit').click()")
    page.wait_for_timeout(300)
    check(page.is_visible("#mockAutoNext") and "Reading starts in" in page.inner_text("#mockAutoNext"), "no countdown to Reading after Listening")
    page.click("#mockAutoNext .mock-next-skip")
    page.wait_for_timeout(700)
    check("mock-01-reading.html?start=exam" in page.url and page.is_hidden("#modeGate") and page.evaluate("document.body.classList.contains('exam-mode')"), "Reading does not start in exam mode after Listening")
    submit_answers(page)
    page.wait_for_timeout(300)
    if page.is_visible("#submitAnyway"):
        page.click("#submitAnyway")
        page.wait_for_timeout(300)
    check("Writing starts in" in page.inner_text("#mockAutoNext"), "no countdown to Writing after Reading")
    check(page.is_hidden("#resetTest") and page.is_hidden("#ieRetry"), "'Try again' is offered in the middle of a full mock")
    check(page.get_attribute("#mockAutoNext .mock-next-skip", "href").startswith("mock-01-writing.html"), "Skip does not lead to Writing")
    page.goto(BASE + "pages/mock-01-writing.html")
    page.wait_for_timeout(300)
    page.evaluate("const k='englisity-mock-01-writing'; const s=JSON.parse(localStorage.getItem(k)||'{}'); s.t1='word '.repeat(160); s.t2='word '.repeat(260); s.started=Date.now()-3601000; s.finished=false; localStorage.setItem(k, JSON.stringify(s))")
    page.reload()
    page.wait_for_timeout(1500)
    check(page.is_visible("#mwSummary") and "break starts in" in page.inner_text("#mockAutoNext"), "Writing does not finish by itself when time is up")
    page.click("#mockAutoNext .mock-next-skip")
    page.wait_for_timeout(1300)
    check(page.is_visible("#mkBreak") and page.is_hidden("#mockSection") and page.inner_text("#mkBreakTime").startswith("09:"), "no 10-minute break before Speaking")
    page.click("#mkBreakSkip")
    page.wait_for_timeout(300)
    check(page.is_visible("#mockBegin"), "skipping the break does not show the Speaking test")
    no_problems(problems, "full mock test")
    ctx.close()
    phone = {k: v for k, v in pw.devices["iPhone 13"].items() if k != "default_browser_type"}
    ctx = browser.new_context(**phone, service_workers="block")
    page, problems = open_page(ctx, "pages/mock-tests.html", 400)
    check(not page.is_visible(".sb") and page.is_visible(".topbar"), "phone: the sidebar shows instead of the top bar")
    page.click("#menuToggle")
    page.wait_for_timeout(250)
    check(page.is_visible('.sb-nav a[href$="mock-tests.html"]'), "phone menu has no Full mock tests link")
    no_problems(problems, "full mock test phone")
    ctx.close()


# ------------------------------------------------------------------- main ---

def test_demo_look_pages(browser, pw):
    """Pages moved to the demo look on 29 Nov: the vocabulary library (word tiles coloured by status), My progress
    band rings, and the IELTS exam screen on the two older reading passages (redwoods, keeping-healthy-at-work)."""
    ctx = browser.new_context(**DESKTOP, service_workers="block")
    # No flash of the old design: pages stay hidden until the scripts have built the new look, then show.
    for f in sorted(glob.glob(os.path.join(ROOT, "*.html")) + glob.glob(os.path.join(ROOT, "pages", "*.html")) + glob.glob(os.path.join(ROOT, "articles", "*.html"))):
        src = open(f, encoding="utf-8").read()
        check('classList.add("pre-paint")' in src and "setTimeout(done,1500)" in src, f"{os.path.relpath(f, ROOT)}: the no-flash script is missing from <head>")
    page, problems = open_page(ctx, "pages/dolls.html", 400)
    check(page.evaluate("!document.documentElement.classList.contains('pre-paint') && getComputedStyle(document.body).visibility === 'visible'"), "the page is still hidden after loading")
    check(page.evaluate("getComputedStyle(document.querySelector('.mode-gate')).position") == "fixed", "passage start screen is not the full-screen gate straight away")
    page.goto(BASE + "pages/vocabulary.html#library")
    page.wait_for_timeout(500)
    tiles = page.locator(".vlib-tile").count()
    check(page.is_visible("#libGrid") and tiles == page.evaluate("document.querySelectorAll('.vlib-tile').length") and tiles >= 200, f"vocabulary library shows {tiles} words")
    page.locator(".vlib-tile").first.click()
    page.locator("#libPopActs button.pri").click()
    page.click("#libPopClose")
    check("st-learning" in page.locator(".vlib-tile").first.get_attribute("class"), "Start learning in the library does not mark the word as learning")
    page.locator(".k-new input").uncheck()
    check(page.locator(".vlib-tile").count() == 1, "the New filter does not hide new words")
    page.goto(BASE + "pages/progress.html")
    page.wait_for_timeout(400)
    check(page.locator(".pg-step").count() == 4 and page.is_visible("#pgEmpty"), "My progress: the Start here steps for a new student are missing")
    page.goto(BASE + "pages/seeing-in-the-sea.html")
    page.wait_for_timeout(400)
    page.click("#practiceModeButton")
    page.wait_for_timeout(400)
    nums = page.evaluate("[...document.querySelectorAll('.ie-q')].map(b => +b.textContent)")
    check(nums == list(range(14, 27)), f"Seeing in the Sea: bottom bar should show 14–26, shows {nums}")
    for _ in range(12):
        page.click(".ie-next")
    page.wait_for_timeout(300)
    check(page.inner_text(".ie-q.current") == "26", "Seeing in the Sea: › gets stuck on a Choose TWO question")
    check(not page.is_visible("#checkAnswers") and not page.is_visible("#resetTest") and page.is_visible(".ie-finish") and not page.is_visible(".ie-retry"), "exam screen still shows Submit / Try again next to Finish")
    page.click(".ie-finish")
    page.wait_for_timeout(400)
    check(page.is_visible(".ie-retry") and not page.is_visible(".ie-finish"), "after Finish the bottom bar should offer Try again")
    page.click(".ie-retry")
    page.wait_for_timeout(400)
    check(not page.is_visible("#testResult") and (page.is_visible(".ie-finish") or page.is_visible("#modeGate")), "Try again does not reset the test")
    for f in ("passage-1", "passage-2", "passage-3"):
        page.goto(BASE + f"pages/{f}.html")
        tags = page.evaluate("[...document.querySelectorAll('.library-card')].map(c => !!c.querySelector('.tag'))")
        check(tags and all(tags), f"{f}: every passage card needs its 'QUESTIONS · MIN' label")
    for slug, first in (("redwoods", 14), ("keeping-healthy-at-work", 1)):
        page.goto(BASE + f"pages/{slug}.html")
        page.wait_for_timeout(500)
        page.click("#examModeButton")
        page.wait_for_timeout(500)
        nums = page.evaluate("[...document.querySelectorAll('.ie-q')].map(b => +b.textContent)")
        check(page.is_visible(".ie-top") and page.is_visible(".ie-nav") and nums[:1] == [first] and len(nums) == 13, f"{slug}: IELTS screen numbers {nums}")
        page.click(".ie-next")
        page.wait_for_timeout(300)
        check(page.inner_text(".ie-q.current") == str(first + 1), f"{slug}: › does not move to the next question")
    ctx.close()


def test_feedback_card(browser, pw):
    """"How was this test?" card after a result: Bad asks what was bad, Amazing asks what was especially good,
    the answer is posted to /api/feedback, each test is asked once; the stats page shows the feedback."""
    for dev in (DESKTOP, {k: v for k, v in pw.devices["iPhone 13"].items() if k != "default_browser_type"}):
        ctx = browser.new_context(**dev, service_workers="block")
        ctx.add_init_script("try{localStorage.setItem('englisity-feedback-force','1')}catch(e){}")
        posted = []
        ctx.route("**/api/feedback", lambda r: (posted.append(json.loads(r.request.post_data)), r.fulfill(status=200, body='{"ok":true}', content_type="application/json")))
        page, problems = open_page(ctx, "pages/dolls.html", 400)
        page.evaluate("EnglisityTrack.finish(9, 13)")
        page.wait_for_selector(".fb-card.in", timeout=6000)
        check(page.locator(".fb-face img").count() == 3 and page.evaluate("[...document.querySelectorAll('.fb-face img')].every(i => i.complete && i.naturalWidth > 0)"), "feedback card: emoji images missing")
        page.click('.fb-face[data-v="bad"]')
        check("What exactly was bad?" in page.inner_text(".fb-card") and page.locator(".fb-chip").count() >= 4, "feedback card: Bad does not ask what was bad")
        page.locator(".fb-chip", has_text="Answer key was wrong").click()
        page.fill(".fb-text", "Question 7")
        page.click(".fb-send")
        page.wait_for_timeout(500)
        check(len(posted) == 1 and posted[0]["rating"] == "bad" and posted[0]["reasons"] == ["Answer key was wrong"] and posted[0]["comment"] == "Question 7" and posted[0]["total"] == 13, f"feedback card: wrong data sent {posted}")
        check("Thank you" in page.inner_text(".fb-card"), "feedback card: no thank-you message")
        page.wait_for_timeout(3200)
        page.evaluate("EnglisityTrack.finish(10, 13)")
        page.wait_for_timeout(2200)
        check(page.locator(".fb-card").count() == 0, "feedback card: asked twice for the same test")
        page.goto(BASE + "pages/listening-test-02.html")
        page.evaluate("(()=>{const s=JSON.parse(localStorage.getItem('englisity-feedback-v1'));s.last=0;localStorage.setItem('englisity-feedback-v1',JSON.stringify(s))})()")
        page.evaluate("EnglisityTrack.finish(35, 40)")
        page.wait_for_selector(".fb-card.in", timeout=6000)
        page.click('.fb-face[data-v="great"]')
        check("What was especially good?" in page.inner_text(".fb-card") and page.locator(".fb-chip", has_text="Clear audio").count() == 1, "feedback card: Amazing does not ask what was especially good")
        page.click(".fb-x")
        page.wait_for_timeout(500)
        check(len(posted) == 2 and posted[1]["rating"] == "great", "feedback card: closing after a rating does not keep the rating")
        # Full mock: no card between parts (like exam day), one card after the last part.
        page.goto(BASE + "pages/mock-01-listening.html")
        page.evaluate("localStorage.removeItem('englisity-mock-results-v1');(()=>{const s=JSON.parse(localStorage.getItem('englisity-feedback-v1'));s.last=0;s.closed=0;localStorage.setItem('englisity-feedback-v1',JSON.stringify(s))})()")
        page.evaluate("EnglisityMock.save('mock-01','listening',{score:30,total:40})")
        page.wait_for_timeout(2300)
        check(page.locator(".fb-card").count() == 0, "feedback card: shown between full mock parts")
        page.goto(BASE + "pages/mock-01-speaking.html")
        page.evaluate("EnglisityMock.save('mock-01','reading',{score:30,total:40});EnglisityMock.save('mock-01','writing',{score:12,total:18});EnglisityMock.save('mock-01','speaking',{score:12,total:18})")
        page.wait_for_selector(".fb-card.in", timeout=6000)
        check("How was this test?" in page.inner_text(".fb-card"), "feedback card: not asked after the whole full mock")
        page.evaluate("localStorage.removeItem('englisity-mock-results-v1')")
        ctx.close()
    ctx = browser.new_context(**DESKTOP, service_workers="block")
    fake = {"days": 30, "from": "2026-11-01", "today": "2026-11-30", "totals": {}, "feedback": {"totals": {"n": 2, "bad": 1, "ok": 0, "great": 1},
            "per_test": [{"item": "Reading: Dolls", "n": 2, "bad": 1, "ok": 0, "great": 1}], "bad_reasons": [{"reason": "Answer key was wrong", "n": 1}],
            "good_reasons": [{"reason": "Clear audio", "n": 1}], "latest": [{"ts": 1764500000000, "item": "Reading: Dolls", "rating": "bad", "reasons": "Answer key was wrong", "comment": "Question 7 <b>", "score": 9, "total": 13, "device": "phone"}]}}
    ctx.route("**/api/stats*", lambda r: r.fulfill(status=200, body=json.dumps(fake), content_type="application/json"))
    page, problems = open_page(ctx, "pages/stats.html", 300)
    page.evaluate("sessionStorage.setItem('englisity-stats-pw','x');localStorage.setItem('englisity-track-ignore','1')")
    page.reload()
    page.wait_for_timeout(800)
    txt = page.inner_text("#fbPanel") if page.locator("#fbPanel").count() else ""
    check("Answer key was wrong" in txt and "Question 7 <b>" in txt and "Clear audio" in txt, "stats page: feedback section missing: " + txt[:150])
    asked = []
    ctx.route("**/api/stats*", lambda r: (asked.append(r.request.url), r.fulfill(status=200, body=json.dumps({**fake, "all": True, "days": 40}), content_type="application/json")))
    page.click('[data-days="all"]')
    page.wait_for_timeout(600)
    check(any("days=all" in u for u in asked) and "All time" in page.inner_text("#rangeText"), f"stats page: All time button does not ask for all time {asked}")
    # Summary on top, in plain sentences, and each number compared with the period before.
    week = {**fake, "days": 7, "from": "2026-11-24", "totals": {"visitors": 12, "sessions": 15, "views": 40, "seconds": 1800}, "new_visitors": 9, "returning": 3,
            "tests_total": {"started": 6, "finished": 3, "near_empty": 1}, "tests": [{"item": "Reading: Full Mock Test 1 · Reading — 40 questions, 60 minutes", "started": 4, "people": 3, "finished": 0},
            {"item": "Full mock mock-01 reading", "started": 0, "people": 0, "finished": 2, "avg_score": 20, "total": 40}],
            "sections": [{"section": "reading", "seconds": 1200, "visitors": 8, "views": 20}], "devices": [{"device": "phone", "visitors": 9}, {"device": "computer", "visitors": 3}],
            "prev": {"from": "2026-11-17", "totals": {"visitors": 8, "sessions": 9, "views": 40, "seconds": 600}, "new_visitors": 9, "returning": 1, "tests_total": {"started": 2, "finished": 1}}}
    ctx.route("**/api/stats*", lambda r: r.fulfill(status=200, body=json.dumps(week), content_type="application/json"))
    page.click('[data-days="7"]')
    page.wait_for_timeout(600)
    summ = page.inner_text("#summary")
    check("12 people visited in the last 7 days, 4 more than the 7 days before" in summ and "75% used a phone" in summ and "Most time went to Reading" in summ
          and "1 test was submitted almost empty" in summ and "Full Mock Test 1 · Reading (4)" in summ, "stats page: summary is wrong: " + summ[:400])
    check("never finished" not in summ, "stats page: a mock test started and finished under two names is reported as never finished")
    cards = page.inner_text("#cards")
    check("↑ 4 (50%) vs before" in cards and "same as before" in cards and "↑ 20 min" in cards, "stats page: comparison arrows missing: " + cards[:300])
    # Tabs: Overview first; each tab shows its own panels and is remembered in the address.
    check(page.is_visible("#summary") and not page.is_visible("#tests"), "stats page: the Overview tab does not show only the overview")
    page.click('[data-tab="tests"]')
    page.wait_for_timeout(200)
    check(page.is_visible("#tests") and not page.is_visible("#summary") and page.url.endswith("#tests") and "Full Mock Test 1 · Reading" in page.inner_text("#tests"), "stats page: the Tests tab does not open")
    page.reload(); page.wait_for_timeout(800)
    check(page.is_visible("#tests"), "stats page: the open tab is not remembered after a reload")
    page.click('[data-tab="overview"]')
    ctx.close()


def test_winter_touches(browser, pw):
    """Winter touches on the home page: snow, ❄ date and New Year greeting from 15 December to 10 January; the
    New Year challenge under the calendar all December; nothing in the rest of the year."""
    import datetime
    def state(when):
        ctx = browser.new_context(**DESKTOP, service_workers="block")
        ctx.add_init_script("localStorage.setItem('englisity-level-v1', '{}')")  # the greeting is for students who have done a test
        page = ctx.new_page()
        page.clock.set_fixed_time(when)
        page.goto(BASE + "index.html")
        page.wait_for_timeout(500)
        out = (page.evaluate("!!document.querySelector('.dash-snow')"), page.is_visible("#winterGoal"), page.inner_text("#dashHello"), page.inner_text("#winterGoal") if page.is_visible("#winterGoal") else "")
        ctx.close()
        return out
    snow, goal, hello, text = state(datetime.datetime(2026, 12, 7, 10))
    check(not snow and goal and "New Year challenge" in text and "Next badge" in text, f"7 December: expected the challenge without snow, got snow={snow} goal={text!r}")
    snow, goal, hello, text = state(datetime.datetime(2026, 12, 28, 10))
    check(snow and goal and "2027 is almost here" in hello, f"28 December: expected snow, challenge and '2027 is almost here', got snow={snow} hello={hello!r}")
    snow, goal, hello, text = state(datetime.datetime(2027, 1, 1, 10))
    check(snow and "Happy New Year" in hello and "Start 2027" in text, f"1 January: expected the New Year greeting, got {hello!r} / {text!r}")
    ctx = browser.new_context(**DESKTOP, service_workers="block")
    ctx.add_init_script("localStorage.setItem('englisity-level-v1', '{}')")
    page = ctx.new_page()
    page.clock.set_fixed_time(datetime.datetime(2026, 12, 20, 10))
    page.goto(BASE + "index.html")
    page.wait_for_timeout(500)
    cnt = page.inner_text("#dashCount")
    check("11 days" in cnt and "14 h" in cnt and "until 2027" in cnt, f"20 December 10:00: countdown says {cnt!r}")
    check(page.is_visible("#dashNY") and "0 of 10 tests before 2027" in page.inner_text("#dashNY"), "20 December: no New Year challenge bar in the banner")
    check(page.locator(".dash-hills").count() == 1, "20 December: no snowy hills in the banner")
    check(page.evaluate("[...document.querySelectorAll('img')].filter(i=>i.src.includes('englisity-mark-winter.svg')).length >= 1"), "20 December: the logo has no snow cap")
    page.reload()
    page.wait_for_timeout(400)
    check(page.evaluate("!!document.querySelector('.dash-snow')"), "The banner snow stops after the first visit of the day")
    page.wait_for_timeout(600)
    check(page.evaluate("!!document.querySelector('canvas.winter-snow')"), "20 December: no snow over the home page")
    page.locator(".sb-snow").first.click()
    check(not page.evaluate("!!document.querySelector('canvas.winter-snow')") and page.evaluate("localStorage.getItem('englisity-snow')") == "off", "Snow off switch does not stop the snow")
    page.reload(); page.wait_for_timeout(600)
    check(not page.evaluate("!!document.querySelector('canvas.winter-snow')"), "Snow comes back after turning it off")
    page.locator(".sb-snow").first.click()
    page.goto(BASE + "pages/full-test-01.html"); page.wait_for_timeout(600)
    check(not page.evaluate("!!document.querySelector('canvas.winter-snow')"), "Snow falls on a test page")
    page.goto(BASE + "pages/progress.html")
    page.wait_for_timeout(500)
    check(page.is_visible("#winter") and page.locator("#winter .pg-badge").count() == 5, "20 December: My progress has no New Year challenge badges")
    ctx.close()
    snow, goal, hello, text = state(datetime.datetime(2027, 3, 1, 10))
    check(not snow and not goal and "New Year" not in hello, f"1 March: winter touches still showing (snow={snow}, goal={goal})")


def test_vocab_game(browser, pw):
    """Matching game (23 Dec): right and wrong matches, the clock, missed words come back in the next game."""
    match = """(only) => { const t = [...document.querySelectorAll('#vgBoard .vg-word:not(.is-matched)')]; const w = only ? t.slice(0, only) : t;
        w.forEach(b => { b.click(); document.querySelector(`#vgBoard .vg-meaning[data-id="${CSS.escape(b.dataset.id)}"]`).click(); }); return w.length; }"""
    learned = "JSON.parse(localStorage.getItem('englisity-vocab-learning-v2') || '{}')"
    phone = {k: v for k, v in pw.devices["iPhone 13"].items() if k != "default_browser_type"}
    for name, kind in (("laptop", DESKTOP), ("phone", phone)):
        ctx = browser.new_context(**kind, service_workers="block")
        ctx.add_init_script("localStorage.setItem('englisity-snow', 'off')")  # snow frames slow the test clock down
        page = ctx.new_page()
        problems = watch(page)
        page.clock.install(time="2026-12-23T10:00:00")
        page.goto(BASE + "pages/vocabulary.html#games")
        page.clock.run_for(600)
        check(page.is_visible("#vgStart") and page.locator("#vgDeck option").count() > 10, f"{name}: the Games tab does not open on its start screen")
        page.click("#vgGo")
        check(page.locator(".vg-word").count() == 5 and page.locator(".vg-meaning").count() == 5, f"{name}: a board should have 5 words and 5 meanings")
        wide = page.evaluate("document.documentElement.scrollWidth - innerWidth")
        check(wide <= 1, f"{name}: the game is {wide}px wider than the screen")
        # One wrong match, then everything right.
        word = page.locator(".vg-word").first
        missed = word.get_attribute("data-id")
        word.click()
        page.locator(f'.vg-meaning:not([data-id="{missed}"])').first.click()
        check(page.locator(".vg-tile.is-wrong").count() == 2 and page.locator(".is-matched").count() == 0, f"{name}: a wrong match is not shown")
        page.evaluate(match, 0)
        page.clock.run_for(1000)
        check(page.inner_text("#vgCount") == "5 of 10 matched" and page.locator(".is-matched").count() == 0, f"{name}: the second board does not open")
        page.evaluate(match, 0)
        page.clock.run_for(1000)
        check(page.is_visible("#vgDone") and page.inner_text("#vgScore").startswith("9 of 10"), f"{name}: result is '{page.inner_text('#vgScore')}', expected 9 of 10")
        covered = page.evaluate("(() => { const r = document.getElementById('vgScore').getBoundingClientRect(); const e = document.elementFromPoint(r.left + 5, r.top + r.height / 2); return !e || e.id !== 'vgScore'; })()")
        check(not covered, f"{name}: the result is hidden behind the header or the tabs")
        saved = page.evaluate(learned)
        check(saved.get("saved") == [missed] and page.locator("#vgMissedList li").count() == 1, f"{name}: only the missed word should go to Learning: {saved.get('saved')}")
        # The missed word comes back in the next game; matched first time, it moves on in the review schedule.
        page.click("#vgAgain")
        check(page.locator(f'.vg-word[data-id="{missed}"]').count() == 1, f"{name}: the missed word does not come back in the next game")
        page.evaluate(match, 0)
        page.clock.run_for(1000)
        page.evaluate(match, 2)
        page.clock.run_for(95000)
        check("Time’s up" in page.inner_text("#vgScore") and "7 of 10" in page.inner_text("#vgScore"), f"{name}: the clock does not end the game ({page.inner_text('#vgScore')})")
        saved = page.evaluate(learned)
        check(saved["reviews"][missed]["due"] == "2026-12-24" and len(saved["saved"]) == 4, f"{name}: review dates after the game are wrong: {saved}")
        check("9 of 10" in page.inner_text("#vgResult"), f"{name}: the best result is not kept")
        # The clock waits while another tab is open; no clock when switched off.
        page.click("#vgAgain")
        page.click('[data-tab="topics"]')
        before = page.inner_text("#vgLeft") or page.evaluate("document.getElementById('vgLeft').textContent")
        page.clock.run_for(30000)
        page.click('[data-tab="games"]')
        page.clock.run_for(300)
        after = page.inner_text("#vgLeft")
        lost = [int(t[0]) * 60 + int(t[2:]) for t in (before, after)]
        check(page.is_visible("#vgPlay") and lost[0] - lost[1] <= 3, f"{name}: the clock runs while another tab is open ({before} to {after})")
        page.click("#vgStop")
        page.select_option("#vgClock", "free")
        page.click("#vgGo")
        page.clock.run_for(100000)
        check(page.is_visible("#vgPlay") and not page.is_visible("#vgLeft"), f"{name}: the game without a clock ends by itself or shows a clock")
        # From a topic.
        page.goto(BASE + "pages/vocabulary.html#topic/trends-and-change")
        page.clock.run_for(300)
        page.click("#topicGame")
        page.clock.run_for(300)
        check(page.is_visible("#vgStart") and page.input_value("#vgDeck") == "topic:trends-and-change", f"{name}: the topic's game button does not choose the topic")
        no_problems(problems, name + " matching game")
        ctx.close()
    # Every word named in the "too close" list exists, so a renamed word is noticed.
    src = open("js/vocab-games.js", encoding="utf-8").read().split("const TOO_CLOSE = [")[1].split("].map")[0]
    ids = {i for line in re.findall(r'"([^"]+)"', src) for i in (line.split("|") if "|" in line else line.split(" "))}
    known = set(re.findall(r'\{id:"([^"]+)"', open("js/vocabulary.js", encoding="utf-8").read()))
    check(ids <= known, f"js/vocab-games.js names words that do not exist: {sorted(ids - known)}")


def test_daily_vocab_quiz(browser, pw):
    """The vocabulary daily quiz is really daily: the same ten questions all day, a different set the next day."""
    import datetime
    def questions(day):
        ctx = browser.new_context(**DESKTOP, service_workers="block")
        page = ctx.new_page()
        page.clock.set_fixed_time(datetime.datetime(2026, 12, day, 10, 0, 0))
        page.goto(BASE + "pages/vocabulary.html#quiz")
        page.wait_for_timeout(500)
        out = []
        for _ in range(10):
            out.append(page.inner_text(".quiz-question"))
            page.locator(".vocab-option").first.click()
            page.locator("#quizArea .vocab-btn.primary").click()
            page.locator("#quizArea .vocab-btn.primary").click()
        note = page.inner_text("#quizNote")
        ctx.close()
        return out, note
    a, note = questions(1)
    a2, _ = questions(1)
    b, _ = questions(2)
    check(len(set(a)) == 10, f"daily quiz repeats a question: {a}")
    check(a == a2, "daily quiz changes when opened again on the same day")
    check(not set(a) & set(b), "daily quiz repeats questions from yesterday")
    check("Today’s quiz" in note and "every day" in note, "daily quiz does not say it is today's quiz")

def test_todays_plan(browser, pw):
    """Today's plan on the home page: three tasks tick off when they are really finished, lead to the next one,
    feed the streak and the calendar, and start again the next day. Speaking and a short article take turns."""
    import datetime
    fake = pw.chromium.launch(args=["--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream"])
    phone = {k: v for k, v in pw.devices["iPhone 13"].items() if k != "default_browser_type"}
    at = lambda day, s=0: datetime.datetime(2026, 12, day, 10, 0, 0) + datetime.timedelta(seconds=s)
    state = lambda page: page.inner_text("#planCount b")
    for name, opts in (("laptop", DESKTOP), ("phone", phone)):
        ctx = fake.new_context(**opts, service_workers="block", permissions=["microphone"])
        page = ctx.new_page()
        problems = watch(page)
        page.clock.set_fixed_time(at(24))
        page.goto(BASE + "index.html")
        page.wait_for_timeout(500)
        check(page.locator(".plan-task").count() == 3 and state(page) == "0 of 3 done", f"{name}: a new day does not start with three open tasks")
        for href in page.evaluate("[...document.querySelectorAll('#plan a')].map(a => a.getAttribute('href')).filter(h => h[0] !== '#')"):
            check(os.path.isfile(href.split("#")[0]), f"{name}: Today's plan links to a missing page: {href}")
        # 1. Question of the day, on the same page; the answer is still there after a reload.
        page.click("#qodOpts button[data-v='NOT GIVEN']")
        check(state(page) == "1 of 3 done" and "1-day streak" in page.inner_text("#planCount"), f"{name}: the question of the day does not tick off: {page.inner_text('#planCount')}")
        check(page.is_visible(".dash-calgrid") and page.inner_text("#calDays") == "1", f"{name}: the calendar does not count today")
        check("Vocabulary quiz" in page.inner_text("#qod .plan-strip"), f"{name}: no link to the next task after the question")
        page.reload()
        page.wait_for_timeout(400)
        check(state(page) == "1 of 3 done" and page.locator("#qodOpts .right").count() == 1 and page.is_visible("#qodWhy"), f"{name}: the answered question is lost after a reload")
        # 2. The daily vocabulary quiz counts when it is finished, whatever the score.
        page.click(".plan-task.is-next")
        page.wait_for_timeout(500)
        check("already passed" not in page.inner_text("#quizNote"), f"{name}: the quiz says it is passed before it was taken")
        for _ in range(10):
            page.locator(".vocab-option").first.click()
            page.locator("#quizArea .vocab-btn.primary").click()
            page.locator("#quizArea .vocab-btn.primary").click()
        check("2 of 3" in page.inner_text(".vocab-result .plan-strip"), f"{name}: the finished quiz does not tick off")
        # 3. The third task: speaking on one day, a short article on the next.
        page.click(".vocab-result .plan-strip a")
        page.wait_for_timeout(500)
        def article():
            page.click("#finishedReadingBtn")
            for _ in range(5):
                page.locator(".al-option").first.click()
                page.click("#articleLearning .al-btn")
                page.click("#articleLearning .al-btn")
        def speaking(day, seconds):
            page.click("#startRecording")
            page.wait_for_selector("#recordDot.recording")
            page.wait_for_timeout(500)
            page.clock.set_fixed_time(at(day, seconds))
            page.click("#stopRecording")
            page.wait_for_selector("#playbackArea .plan-strip")
        check("/articles/" in page.url, f"{name}: 24 December should have an article, got {page.url}")
        article()
        check("complete" in page.inner_text("#articleLearning .plan-strip"), f"{name}: the third task does not complete the plan")
        page.goto(BASE + "index.html")
        page.wait_for_timeout(400)
        check(state(page) == "3 of 3 done" and page.is_visible("#plan.is-complete") and not page.is_visible("#planSwap"), f"{name}: the finished plan is not shown as finished")
        check(page.evaluate("document.documentElement.scrollWidth <= innerWidth"), f"{name}: the home page is wider than the screen")
        # The next day: three open tasks again, and the streak goes on.
        page.clock.set_fixed_time(at(25))
        page.reload()
        page.wait_for_timeout(400)
        check(state(page) == "0 of 3 done" and page.locator("#qodOpts button:disabled").count() == 0, f"{name}: yesterday's ticks are still there the next day")
        check("1-day streak" in page.inner_text("#planCount"), f"{name}: the streak is lost the next morning")
        page.locator(".plan-task").nth(2).click()
        page.wait_for_selector("#startRecording")
        check(page.url.endswith("speaking.html#today") and page.is_visible("#cueCardPrompts"), f"{name}: 25 December does not open a Speaking card: {page.url}")
        speaking(25, 5)
        check("20 seconds" in page.inner_text("#playbackArea .plan-strip"), f"{name}: a 5-second recording counts as an answer")
        speaking(25, 65)
        check("1 of 3" in page.inner_text("#playbackArea .plan-strip"), f"{name}: a finished answer does not tick off")
        page.goto(BASE + "index.html")
        page.wait_for_timeout(400)
        check("2-day streak" in page.inner_text("#planCount") and page.inner_text("#calDays") == "2", f"{name}: two days of tasks do not make a 2-day streak")
        no_problems(problems, f"today's plan {name}")
        ctx.close()
    fake.close()


def test_level_test(browser, pw):
    """Quick start: a new student answers the first question of the level test on the home page and goes on with
    question 2; the answers give the right level; Back, "I'm not sure" and a reload keep the answers; the home page then shows its usual banner.
    Its reading questions are the same as in the Reading tests they come from."""
    phone = {k: v for k, v in pw.devices["iPhone 13"].items() if k != "default_browser_type"}
    src = open("js/level-test.js", encoding="utf-8").read()
    key = [int(a) for a in re.findall(r"\ba: (\d), why:", src)]
    check(len(key) == 12, f"the level test has {len(key)} questions, not 12")
    quotes = lambda t: t.replace("’", "'")
    def play(page, answers):
        for a in answers:
            page.wait_for_timeout(300)
            page.click(f"#levelTest [data-i='{a}']")
        page.wait_for_selector(".lv-level")
    for name, opts in (("laptop", DESKTOP), ("phone", phone)):
        ctx = browser.new_context(**opts, service_workers="block")
        page, problems = open_page(ctx, "index.html")
        pri = page.locator(".dash-banner .dash-act-pri")
        check(page.is_visible("#dashQuick") and not pri.is_visible(), f"{name}: a new student does not see the first question")
        check(not page.locator("canvas.winter-snow").count(), f"{name}: snow falls over the first question")
        words = page.locator(".dq-opts a").all_inner_texts()
        check('o: ' + json.dumps(words) in src and 'q: "' + re.sub(r"\s+", " ", page.inner_text(".dq-q")).replace("is for", "is ______ for") + '"' in src, f"{name}: the question on the home page differs from the level test: {words}")
        page.locator(".dq-opts a").nth(key[0]).click()
        page.wait_for_selector(".lv-opt")
        check("Question 2 of 12" in page.inner_text(".lv-top") and "#" not in page.url, f"{name}: the answer on the home page does not lead to question 2")
        page.click("[data-back]")
        check(page.get_attribute(f"#levelTest [data-i='{key[0]}']", "aria-pressed") == "true", f"{name}: the answer from the home page is not kept")
        # Six right, then not sure; Back and a reload in the middle.
        for a in key[:3]:
            page.click(f"#levelTest [data-i='{a}']")
            page.wait_for_timeout(300)
        page.click("[data-back]")
        check(page.locator(".lv-opt[aria-pressed='true']").count() == 1, f"{name}: Back does not show the chosen answer")
        page.click(f"#levelTest [data-i='{key[2]}']")
        page.wait_for_timeout(300)
        page.reload()
        check("Question 4 of 12" in page.inner_text(".lv-top"), f"{name}: a reload loses the answers: {page.inner_text('.lv-top')}")
        play(page, key[3:6] + [-1] * 6)
        check("B1" in page.inner_text(".lv-level") and "6 of 6" in page.inner_text(".lv-parts") and "0 of 6" in page.inner_text(".lv-parts"), f"{name}: 6 right is not B1: {page.inner_text('.lv-level')}")
        check(os.path.isfile("pages/" + page.get_attribute(".lv-go", "href").split("#")[0]), f"{name}: the next step leads to a missing page")
        page.click(".lv-review summary")
        check(page.locator(".lv-review .is-right").count() == 6 and page.locator(".lv-review .is-wrong").count() == 6, f"{name}: the answers are not marked")
        for right, level in ((12, "C1"), (8, "B2"), (4, "A2")):
            page.click("[data-again]")
            play(page, [a if i < right else -1 for i, a in enumerate(key)])
            check(level in page.inner_text(".lv-level"), f"{name}: {right} right is not {level}")
        check(page.evaluate("document.documentElement.scrollWidth <= innerWidth"), f"{name}: the level test is wider than the screen")
        page.goto(BASE + "pages/progress.html")
        page.wait_for_timeout(300)
        check("Quick start" in page.inner_text("#pgRecent") and page.is_visible(".pg-start"), f"{name}: My progress does not list the level test, or counts it as a Reading result")
        page.goto(BASE + "index.html")
        page.wait_for_timeout(300)
        check(not page.locator("#dashQuick").count() and "full mock test" in pri.inner_text() and page.inner_text("#calDays") == "1", f"{name}: after the level test the home page does not show its usual banner or count the day")
        if name == "laptop":
            page.goto(BASE + "pages/level-test.html")
            items = re.findall(r'src: "([\w-]+)", n: (\d+),.*?text: "(.*?)", q: "(.*?)", o: TF, a: (\d)', src)
            check(len(items) == 6, f"{len(items)} reading questions found")
            for test, n, text, q, a in items:
                page.evaluate("ENGLISITY_FULL_TEST = null")
                page.add_script_tag(url=BASE + f"js/{test}-data.js")
                real = page.evaluate("""n => { for (const p of ENGLISITY_FULL_TEST.parts) for (const g of p.groups) for (const q of g.questions)
                    if (q.n === n) return {p: q.p, a: q.a, text: p.paras.map(x => x[1]).join("\\n")}; }""", int(n))
                check(quotes(real["p"]) == quotes(q) and real["a"] == ["TRUE", "FALSE", "NOT GIVEN"][int(a)] and quotes(text) in quotes(real["text"]), f"{test} question {n} differs from the level test")
        no_problems(problems, f"level test {name}")
        ctx.close()


def test_design_polish(browser, pw):
    """Design polish (21 Dec): short banners on phones, one banner colour, Reading and Listening start screens
    with Exam first and the same labels, Vocabulary tabs inside a phone screen, Start here on an empty My progress."""
    phone = {k: v for k, v in pw.devices["iPhone 13"].items() if k != "default_browser_type"}
    ctx = browser.new_context(**phone, service_workers="block")
    for path in ("pages/writing.html", "pages/reading.html", "pages/listening.html"):
        page, problems = open_page(ctx, path, 400)
        h = page.evaluate("document.querySelector('.page-hero.sec-banner').getBoundingClientRect().height")
        check(h <= 330, f"phone {path}: the banner is {h:.0f}px tall")
        check(not page.is_visible(".sec-pill"), f"phone {path}: the small pill repeats the title")
        no_problems(problems, path)
        page.close()
    page, problems = open_page(ctx, "pages/vocabulary.html", 400)
    overflow = page.evaluate("[...document.querySelectorAll('.vocab-tabs a')].filter(a => a.getBoundingClientRect().right > innerWidth + 1).map(a => a.textContent.trim())")
    check(not overflow, f"phone: Vocabulary tabs run off the screen: {overflow}")
    page.close()
    for path, ex, pr in (("pages/full-test-05.html", "#examModeButton", "#practiceModeButton"), ("pages/listening-test-05.html", "#exam", "#practice")):
        page, problems = open_page(ctx, path, 400)
        first = page.evaluate(f"document.querySelector('{ex}').compareDocumentPosition(document.querySelector('{pr}')) & 4")
        check(first, f"{path}: Exam mode is not the first choice")
        labels = [page.locator(sel + " strong").first.inner_text().split("\n")[0].strip() for sel in (ex, pr)]
        check(labels[0].startswith("Exam mode") and labels[1] == "Practice mode", f"{path}: start screen labels {labels}")
        check(page.locator(ex + " .mode-icon").count() == 1 and page.locator(pr + " .mode-feature").count() == 1, f"{path}: start screen cards have no icon or tag")
        no_problems(problems, path)
        page.close()
    page, problems = open_page(ctx, "pages/progress.html", 400)
    check(page.is_visible("#pgEmpty") and page.locator(".pg-step").count() == 4 and page.locator(".pg-ring").count() == 0, "new student: My progress shows empty rings instead of Start here")
    check("Habits" not in page.inner_text("main"), "new student: My progress shows a row of zeros")
    no_problems(problems, "progress")
    ctx.close()
    ctx = browser.new_context(**DESKTOP, service_workers="block")
    page, problems = open_page(ctx, "index.html?winter=0", 400)
    home = page.evaluate("getComputedStyle(document.querySelector('.dash-banner')).backgroundImage")
    page.goto(BASE + "pages/writing.html?winter=0")
    page.wait_for_timeout(400)
    sec = page.evaluate("getComputedStyle(document.querySelector('.page-hero.sec-banner')).backgroundImage")
    check(home == sec and "gradient" in home, f"home and section banners differ: {home[:60]} / {sec[:60]}")
    page.goto(BASE + "index.html")
    page.wait_for_timeout(400)
    gap = page.evaluate("document.querySelector('.dash-row').getBoundingClientRect().top - document.querySelector('#latest').getBoundingClientRect().bottom")
    check(gap <= 60, f"laptop home: {gap:.0f}px gap above Question of the day")
    no_problems(problems, "home laptop")
    ctx.close()


def main():
    global BASE
    server, BASE = start_server()
    wanted = sys.argv[1:]
    tests = [(n, f) for n, f in globals().items() if n.startswith("test_") and callable(f) and (not wanted or any(w in n for w in wanted))]
    started = time.time()
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for name, fn in tests:
            R.current = name[5:].replace("_", " ")
            before = len(R.failures)
            t = time.time()
            try:
                fn(browser, pw)
            except Exception as e:
                R.failures.append(f"[{R.current}] crashed: {str(e).splitlines()[0][:300]}")
                if os.environ.get("DEBUG"):
                    traceback.print_exc()
            status = "ok" if len(R.failures) == before else f"{len(R.failures) - before} problem(s)"
            print(f"{'✓' if status == 'ok' else '✗'} {name[5:].replace('_', ' ')} ({time.time() - t:.0f}s) {'' if status == 'ok' else status}", flush=True)
        browser.close()
    server.shutdown()
    print()
    if R.failures:
        print(f"{len(R.failures)} problem(s) found in {R.checks} checks ({time.time() - started:.0f}s):")
        for f in R.failures:
            print("  - " + f)
        sys.exit(1)
    print(f"All {R.checks} checks passed in {time.time() - started:.0f}s.")


if __name__ == "__main__":
    main()
