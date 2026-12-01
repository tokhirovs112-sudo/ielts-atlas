import subprocess,time,sys
from playwright.sync_api import sync_playwright
R="/home/claude/work/ielts-atlas";O="/home/claude/audit/pass/"
srv=subprocess.Popen([sys.executable,"-m","http.server","8796"],cwd=R,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
with sync_playwright() as pw:
    b=pw.chromium.launch();c=b.new_context(viewport={"width":1900,"height":960},service_workers="block");p=c.new_page()
    p.on("dialog",lambda d:d.accept())
    p.goto("http://localhost:8796/pages/seeing-in-the-sea.html");p.wait_for_timeout(500);p.click("#practiceModeButton");p.wait_for_timeout(400)
    for i in range(12): p.click(".ie-next")
    p.wait_for_timeout(600);p.screenshot(path=O+"sea_before.png")
    p.click(".ie-finish");p.wait_for_timeout(700);p.screenshot(path=O+"sea_after.png")
    p.goto("http://localhost:8796/pages/passage-2.html");p.wait_for_timeout(500);p.locator(".library-card").first.scroll_into_view_if_needed();p.screenshot(path=O+"p2.png")
srv.terminate()
