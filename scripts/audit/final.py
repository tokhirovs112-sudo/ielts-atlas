import subprocess,time,sys
from playwright.sync_api import sync_playwright
R="/home/claude/work/ielts-atlas";O="/home/claude/audit/ls/"
srv=subprocess.Popen([sys.executable,"-m","http.server","8785"],cwd=R,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
with sync_playwright() as pw:
    b=pw.chromium.launch()
    c=b.new_context(viewport={"width":1440,"height":900},service_workers="block")
    p=c.new_page()
    for pg in ["pages/vocabulary.html","pages/writing.html"]:
        p.goto("http://localhost:8785/"+pg);p.wait_for_timeout(800);p.screenshot(path=O+"f_"+pg[6:-5]+".png")
    p.click(".sb-collapse");p.wait_for_timeout(400);p.screenshot(path=O+"f_collapsed.png")
srv.terminate()
