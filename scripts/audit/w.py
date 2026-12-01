import subprocess,time,sys
from playwright.sync_api import sync_playwright
R="/home/claude/work/ielts-atlas";O="/home/claude/audit/pass/"
srv=subprocess.Popen([sys.executable,"-m","http.server","8788"],cwd=R,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
with sync_playwright() as pw:
    b=pw.chromium.launch()
    c=b.new_context(viewport={"width":1440,"height":900},service_workers="block")
    c.add_init_script("try{localStorage.setItem('englisity-theme','dark')}catch(e){}")
    p=c.new_page();errs=[];p.on("pageerror",lambda e:errs.append(str(e)))
    p.goto("http://localhost:8788/pages/mock-02-writing.html");p.wait_for_timeout(1500)
    p.fill("#task1Draft","The chart shows the cost of four phones. "*5)
    p.screenshot(path=O+"w1.png")
    p.click('.mw-tab[data-task="2"]');p.wait_for_timeout(400);p.screenshot(path=O+"w2.png")
    print(errs,p.evaluate("document.body.className"))
    ph={k:v for k,v in pw.devices["iPhone 13"].items() if k!="default_browser_type"};ph["device_scale_factor"]=1
    c2=b.new_context(**ph,service_workers="block");q=c2.new_page()
    q.goto("http://localhost:8788/pages/listening-test-02.html");q.wait_for_timeout(600);q.click("#practice");q.wait_for_timeout(500);q.screenshot(path=O+"lphone.png")
    q.goto("http://localhost:8788/pages/mock-02-writing.html");q.wait_for_timeout(800);q.screenshot(path=O+"wphone.png")
srv.terminate()
