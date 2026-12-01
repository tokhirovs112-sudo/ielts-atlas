import subprocess,time,sys,json
from playwright.sync_api import sync_playwright
R="/home/claude/work/ielts-atlas";O="/home/claude/audit/promo/"
srv=subprocess.Popen([sys.executable,"-m","http.server","8799"],cwd=R,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
B="http://localhost:8799/"
with sync_playwright() as pw:
    b=pw.chromium.launch()
    c=b.new_context(viewport={"width":1440,"height":900},device_scale_factor=2,service_workers="block")
    c.add_init_script("try{localStorage.setItem('englisity-theme','light')}catch(e){}")
    p=c.new_page();p.on("dialog",lambda d:d.accept())
    # some practice history so dashboard / progress show real-looking results from finished tests on this device
    p.goto(B+"pages/listening-test-01.html");p.wait_for_timeout(400)
    p.evaluate("EnglisityTrack.finish(31,40)")
    p.goto(B+"pages/full-test-01.html");p.wait_for_timeout(400)
    p.evaluate("EnglisityTrack.finish(29,40,'Reading: Full Reading Test 1')")
    p.evaluate("EnglisityTrack.finish(13,18,'AI writing check: Task 2 youth crime'); EnglisityTrack.finish(14,18,'AI speaking check: Part 2 answer')")
    p.goto(B+"pages/vocabulary.html#library");p.wait_for_timeout(500)
    for i in [0,2,5,9,14]:
        p.locator(".vlib-tile").nth(i).click();p.locator("#libPopActs button.pri").click();p.click("#libPopClose")
    for i in [3,7,11]:
        p.locator(".vlib-tile").nth(i).click();p.locator("#libPopActs button:has-text('already')").click();p.click("#libPopClose")
    # 1 dashboard
    p.goto(B+"index.html");p.wait_for_timeout(900);p.screenshot(path=O+"s1.png")
    # 2 reading exam screen
    p.goto(B+"pages/full-test-02.html");p.wait_for_timeout(600);p.click("#practiceModeButton");p.wait_for_timeout(600)
    p.locator(".answer-options label").nth(1).click() if p.locator(".answer-options label").count() else None
    p.wait_for_timeout(300);p.screenshot(path=O+"s2.png")
    # 3 writing mock
    p.goto(B+"pages/mock-02-writing.html");p.wait_for_timeout(1200)
    p.fill("#task1Draft","The line graph shows the average monthly cost of contracts for four mobile phones in a European country between January and September 2002.\n\nOverall, the Sin TX became much more expensive by September, while the Alpha ended the period as the cheapest phone. ")
    p.wait_for_timeout(300);p.screenshot(path=O+"s3.png")
    # 4 vocabulary library
    p.goto(B+"pages/vocabulary.html#library");p.wait_for_timeout(600)
    p.wait_for_timeout(800);p.evaluate("(()=>{const y=document.querySelector('.vocab-tabs').getBoundingClientRect().top+scrollY-20;document.documentElement.style.scrollBehavior='auto';window.scrollTo(0,y)})()");p.wait_for_timeout(500);print('scrollY',p.evaluate('scrollY'));p.screenshot(path=O+"s4.png")
    # 5 progress
    p.goto(B+"pages/progress.html");p.wait_for_timeout(700);p.screenshot(path=O+"s5.png")
    # 6 feedback card
    c.add_init_script("localStorage.setItem('englisity-feedback-force','1')")
    p2=c.new_page();p2.goto(B+"pages/dolls.html");p2.wait_for_timeout(500);p2.click("#practiceModeButton");p2.wait_for_timeout(300)
    p2.evaluate("EnglisityTrack.finish(11,13)");p2.wait_for_selector(".fb-card.in");p2.click('.fb-face[data-v="great"]');p2.wait_for_timeout(300)
    p2.locator(".fb-chip").nth(0).click();p2.locator(".fb-chip").nth(1).click();p2.wait_for_timeout(300);p2.screenshot(path=O+"s6.png")
srv.terminate()
