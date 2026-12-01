import subprocess,time,sys
from playwright.sync_api import sync_playwright
R="/home/claude/work/ielts-atlas";O="/home/claude/audit/ls/"
srv=subprocess.Popen([sys.executable,"-m","http.server","8783"],cwd=R,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
page=sys.argv[1] if len(sys.argv)>1 else "pages/listening-test-01.html"
with sync_playwright() as pw:
    b=pw.chromium.launch()
    for theme in ["light","dark"]:
        c=b.new_context(viewport={"width":1440,"height":900},service_workers="block")
        c.add_init_script(f"try{{localStorage.setItem('englisity-theme','{theme}')}}catch(e){{}}")
        p=c.new_page();errs=[];p.on("pageerror",lambda e:errs.append(str(e)))
        p.goto("http://localhost:8783/"+page);p.wait_for_timeout(700)
        p.screenshot(path=O+theme+"_gate.png")
        p.click("#exam");p.wait_for_timeout(500)
        p.screenshot(path=O+theme+"_test.png")
        p.click(".ie-next");p.click(".ie-next");p.wait_for_timeout(300)
        p.check("#ieLReview")
        for i in range(10): p.click(".ie-next")
        p.wait_for_timeout(700)
        p.screenshot(path=O+theme+"_part2.png")
        print(theme,p.evaluate("document.documentElement.dataset.theme"),p.inner_text(".ie-lpart"),errs)
        p.click("#quitTest") if theme=="x" else None
        c.close()
srv.terminate()
