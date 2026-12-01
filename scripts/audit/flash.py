import subprocess,time,sys
from playwright.sync_api import sync_playwright
R="/home/claude/work/ielts-atlas";O="/home/claude/audit/pass/"
srv=subprocess.Popen([sys.executable,"-m","http.server","8795"],cwd=R,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
with sync_playwright() as pw:
    b=pw.chromium.launch();c=b.new_context(viewport={"width":1440,"height":900},service_workers="block")
    def slow(r):
        time.sleep(0.6);r.continue_()
    c.route("**/features.js*",slow)
    p=c.new_page()
    for pg in ["pages/dolls.html","pages/reading.html"]:
        p.goto("http://localhost:8795/"+pg,wait_until="commit");p.wait_for_timeout(300)
        p.screenshot(path=O+"flash_early_"+pg[6:-5]+".png")
        v=p.evaluate("[document.documentElement.className, getComputedStyle(document.body).visibility]")
        p.wait_for_load_state("load");p.wait_for_timeout(300)
        print(pg,v,p.evaluate("[document.documentElement.className, getComputedStyle(document.body).visibility]"))
srv.terminate()
