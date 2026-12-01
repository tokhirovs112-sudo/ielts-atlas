import subprocess,time,sys
from playwright.sync_api import sync_playwright
R="/home/claude/work/ielts-atlas";O="/home/claude/audit/pass/"
srv=subprocess.Popen([sys.executable,"-m","http.server","8787"],cwd=R,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
B="http://localhost:8787/"
log=[]
def shot(p,n): p.screenshot(path=O+"fl_"+n+".png")
with sync_playwright() as pw:
    b=pw.chromium.launch()
    for mode in ["desktop","phone"]:
        if mode=="desktop": c=b.new_context(viewport={"width":1440,"height":900},service_workers="block")
        else:
            ph={k:v for k,v in pw.devices["iPhone 13"].items() if k!="default_browser_type"};ph["device_scale_factor"]=1
            c=b.new_context(**ph,service_workers="block")
        p=c.new_page();errs=[];p.on("pageerror",lambda e:errs.append(str(e)[:150]))
        p.on("dialog",lambda d:d.accept())
        def step(name,fn):
            try: fn(); log.append(f"{mode} OK  {name}")
            except Exception as e: log.append(f"{mode} ERR {name}: {str(e)[:160]}")
            shot(p,mode+"_"+name)
        # 1 full reading test
        def fr():
            p.goto(B+"pages/full-test-01.html");p.wait_for_timeout(600)
            p.click("#examModeButton, .mode-choice:has-text('Exam'), button:has-text('Exam mode')",timeout=4000);p.wait_for_timeout(600)
        step("reading_exam",fr)
        def fr2():
            p.locator(".answer-options label").first.click();p.wait_for_timeout(200)
            nx=p.locator("#ieNext")
            if nx.is_visible(): nx.click();p.wait_for_timeout(300)
        step("reading_answer",fr2)
        # passage
        def ps():
            p.goto(B+"pages/dolls.html");p.wait_for_timeout(600)
            p.click("#examModeButton",timeout=4000);p.wait_for_timeout(600)
        step("passage_exam",ps)
        # listening
        def ls():
            p.goto(B+"pages/listening-test-02.html");p.wait_for_timeout(600);p.click("#practice");p.wait_for_timeout(500)
        step("listening",ls)
        # writing
        def wr():
            p.goto(B+"pages/writing.html");p.wait_for_timeout(600)
            p.locator("[data-task], .task-card a, .task-card button, .task-card").first.click();p.wait_for_timeout(700)
        step("writing_task",wr)
        # speaking mock
        def sp():
            p.goto(B+"pages/speaking.html");p.wait_for_timeout(600);p.click(".sec-cta");p.wait_for_timeout(800)
        step("speaking_mock",sp)
        # vocab quiz
        def vq():
            p.goto(B+"pages/vocabulary.html");p.wait_for_timeout(600);p.click(".sec-cta");p.wait_for_timeout(700)
        step("vocab_quiz",vq)
        def vf():
            p.click('.vocab-tabs a[data-tab="flashcards"]');p.wait_for_timeout(500)
        step("vocab_flash",vf)
        # article quiz
        def aq():
            p.goto(B+"articles/sleep.html");p.wait_for_timeout(600)
            p.locator("text=Start article quiz").first.click();p.wait_for_timeout(600)
        step("article_quiz",aq)
        # mock writing
        def mw():
            p.goto(B+"pages/mock-02-writing.html");p.wait_for_timeout(700)
        step("mock_writing",mw)
        def mr():
            p.goto(B+"pages/mock-02-reading.html");p.wait_for_timeout(700)
        step("mock_reading_gate",mr)
        def hm():
            p.goto(B+"index.html");p.wait_for_timeout(600);p.locator("#qodOpts button").first.click();p.wait_for_timeout(300)
        step("home_qod",hm)
        log.append(f"{mode} JS errors: {errs}")
        c.close()
srv.terminate()
print("\n".join(log))
