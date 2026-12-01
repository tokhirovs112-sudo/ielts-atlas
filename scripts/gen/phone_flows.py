"""Walk through key flows at phone size, screenshot each step and run the layout audit after interactions."""
import importlib.util, json, sys, os
spec = importlib.util.spec_from_file_location('ts', 'tests/test-site.py'); ts = importlib.util.module_from_spec(spec); spec.loader.exec_module(ts)
spec2 = importlib.util.spec_from_file_location('pa', '/home/claude/gen/phone_audit.py'); pa = importlib.util.module_from_spec(spec2); spec2.loader.exec_module(pa)
from playwright.sync_api import sync_playwright
OUT = '/tmp/flows'; os.makedirs(OUT, exist_ok=True)
DEV = sys.argv[1] if len(sys.argv) > 1 else 'Galaxy S8'
DARK = len(sys.argv) > 2 and sys.argv[2] == 'dark'
only = sys.argv[3].split(',') if len(sys.argv) > 3 else None
findings = {}

def shot(page, name, full=False):
    page.wait_for_timeout(250)
    page.screenshot(path=f'{OUT}/{name}.png', full_page=full)
    r = page.evaluate(pa.AUDIT_JS)
    bad = {k: r[k] for k in ('overflow', 'tiny', 'inputs', 'fixed') if r[k]}
    if r['docWidth'] > r['W'] + 1: bad['WIDER'] = [r['docWidth']]
    if bad: findings[name] = bad

def flows(page, ctx):
    B = ts.BASE
    def go(path, w=700):
        page.goto(B + path, wait_until='load'); page.wait_for_timeout(w)
    steps = {}
    def home():
        go('index.html'); shot(page, 'home-1')
        page.evaluate('scrollTo(0, innerHeight)'); shot(page, 'home-2')
        page.evaluate('scrollTo(0, 2*innerHeight)'); shot(page, 'home-3')
        page.evaluate('scrollTo(0, 3*innerHeight)'); shot(page, 'home-4')
        page.click('#menuToggle'); shot(page, 'home-menu')
    def writing():
        go('pages/writing.html'); shot(page, 'writing-1')
        page.evaluate('scrollTo(0, innerHeight)'); shot(page, 'writing-2')
        page.evaluate('scrollTo(0, 2*innerHeight)'); shot(page, 'writing-3')
        page.get_by_text('Practise Task 1').first.click(); page.wait_for_timeout(500); shot(page, 'writing-lib1')
        page.evaluate('scrollTo(0, innerHeight)'); shot(page, 'writing-lib1-b')
        page.locator('[data-open-task-detail]:visible').first.click(); page.wait_for_timeout(500); shot(page, 'writing-task1')
        page.evaluate('scrollTo(0, innerHeight)'); shot(page, 'writing-task1-b')
        go('pages/writing.html'); page.get_by_text('Practise Task 2').first.click(); page.wait_for_timeout(500); shot(page, 'writing-lib2')
        go('pages/writing.html#task2/climate'); shot(page, 'writing-task2')
        page.evaluate('scrollTo(0, innerHeight)'); shot(page, 'writing-task2-b')
    def reading():
        go('pages/reading.html'); shot(page, 'reading-1')
        page.evaluate('scrollTo(0, innerHeight)'); shot(page, 'reading-2')
        go('pages/passage-1.html'); shot(page, 'passage1-list')
        go('pages/dolls.html'); shot(page, 'dolls-gate')
        page.click('#practiceModeButton'); shot(page, 'dolls-practice')
        page.evaluate('scrollTo(0, 2*innerHeight)'); shot(page, 'dolls-scroll')
        go('pages/seeing-in-the-sea.html'); page.click('#practiceModeButton'); shot(page, 'sea-practice')
        go('pages/full-test-02.html'); shot(page, 'ft2-gate')
        page.click('#practiceModeButton'); shot(page, 'ft2-practice')
        page.evaluate('document.getElementById("questionPanel").scrollIntoView()'); shot(page, 'ft2-questions')
        page.click('.qnav-btn[data-n="14"]'); page.wait_for_timeout(500); shot(page, 'ft2-nav14')
    def listening():
        go('pages/listening.html'); shot(page, 'listening-1')
        page.evaluate('scrollTo(0, innerHeight)'); shot(page, 'listening-2')
        go('pages/listening-test-04.html'); shot(page, 'l4-1')
        page.evaluate('scrollTo(0, innerHeight)'); shot(page, 'l4-2')
        page.evaluate('scrollTo(0, 2*innerHeight)'); shot(page, 'l4-3')
    def speaking():
        go('pages/speaking.html'); shot(page, 'speaking-1')
        page.evaluate('scrollTo(0, innerHeight)'); shot(page, 'speaking-2')
        go('pages/speaking.html#part1'); shot(page, 'speaking-part1')
        page.locator('.topic-button').first.click(); page.wait_for_timeout(400); shot(page, 'speaking-topic')
        page.locator('.practise-question').first.click(); page.wait_for_timeout(400); shot(page, 'speaking-practice')
        page.evaluate('scrollTo(0, innerHeight)'); shot(page, 'speaking-practice-b')
        go('pages/speaking.html#part2'); page.locator('.topic-button').first.click(); page.wait_for_timeout(400); shot(page, 'speaking-part2-topic')
        page.locator('.practise-question').first.click(); page.wait_for_timeout(400); shot(page, 'speaking-part2-practice')
        go('pages/speaking.html#mock'); shot(page, 'mock-list')
        go('pages/speaking.html#mock/1'); shot(page, 'mock-start')
    def vocab():
        go('pages/vocabulary.html'); shot(page, 'vocab-today')
        page.click('[data-tab="topics"]'); shot(page, 'vocab-topics')
        page.locator('.topic-card').nth(2).click(); shot(page, 'vocab-topic')
        page.click('[data-tab="flashcards"]'); shot(page, 'vocab-flash')
        page.click('[data-tab="quiz"]'); shot(page, 'vocab-quiz')
        page.click('[data-tab="words"]'); shot(page, 'vocab-words')
    def other():
        go('pages/articles.html'); shot(page, 'articles-1')
        go('articles/sleep.html'); shot(page, 'article-1')
        page.evaluate('scrollTo(0, document.body.scrollHeight)'); shot(page, 'article-end')
        go('pages/podcasts.html'); shot(page, 'podcasts-1')
        page.evaluate('scrollTo(0, innerHeight)'); shot(page, 'podcasts-2')
        go('pages/share.html'); shot(page, 'share-1')
        page.evaluate('scrollTo(0, innerHeight)'); shot(page, 'share-2')
        go('pages/about.html'); shot(page, 'about-1')
        go('pages/stats.html'); shot(page, 'stats-1')
    for f in (home, writing, reading, listening, speaking, vocab, other):
        if only and f.__name__ not in only: continue
        try: f()
        except Exception as e: findings['ERROR ' + f.__name__] = str(e)[:300]

srv, ts.BASE = ts.start_server()
with sync_playwright() as pw:
    b = pw.chromium.launch()
    dev = {k: v for k, v in pw.devices[DEV].items() if k != 'default_browser_type'}
    ctx = b.new_context(**dev, service_workers='block')
    if DARK: ctx.add_init_script("try{localStorage.setItem('englisity-theme','dark')}catch(e){}")
    page = ctx.new_page(); probs = ts.watch(page)
    flows(page, ctx)
    findings['console'] = probs
    b.close()
srv.shutdown()
json.dump(findings, open(OUT + "/findings-" + DEV.replace(" ", "") + ("-dark" if DARK else "") + ".json", "w"), indent=1)
for k, v in findings.items():
    if k == "console": print("console:", v); continue
    if isinstance(v, str): print(k, v[:200]); continue
    print(k, {kk: [x for x in vv if "qnav-btn" not in x and "sf-brand" not in x and "\"Home\"" not in x][:6] for kk, vv in v.items()})
