import subprocess,time,sys
from playwright.sync_api import sync_playwright
R="/home/claude/work/ielts-atlas";O="/home/claude/audit/ls/"
srv=subprocess.Popen([sys.executable,"-m","http.server","8784"],cwd=R,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
with sync_playwright() as pw:
    b=pw.chromium.launch()
    c=b.new_context(viewport={"width":1440,"height":900},service_workers="block")
    c.add_init_script("try{localStorage.setItem('englisity-theme','dark')}catch(e){}")
    p=c.new_page();errs=[];p.on("pageerror",lambda e:errs.append(str(e)))
    for pg in ["pages/mock-02-listening.html","pages/listening-test-04.html"]:
        p.goto("http://localhost:8784/"+pg);p.wait_for_timeout(600)
        p.click("#practice");p.wait_for_timeout(400)
        p.screenshot(path=O+pg.split("/")[1]+".png")
    p.click("#submit");p.wait_for_timeout(600);p.screenshot(path=O+"result.png")
    p.click("#closeResultModal");p.wait_for_timeout(300)
    p.click("#quitTest");p.wait_for_timeout(600)
    print(p.evaluate("[document.documentElement.dataset.theme,document.body.className]"),errs)
    p.screenshot(path=O+"after_exit.png")
srv.terminate()
