import subprocess,time,sys
from playwright.sync_api import sync_playwright
R="/home/claude/work/ielts-atlas";O="/home/claude/audit/pass/"
srv=subprocess.Popen([sys.executable,"-m","http.server","8789"],cwd=R,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
with sync_playwright() as pw:
    b=pw.chromium.launch()
    for theme in ["light","dark"]:
        c=b.new_context(viewport={"width":1440,"height":900},service_workers="block")
        c.add_init_script(f"try{{localStorage.setItem('englisity-theme','{theme}')}}catch(e){{}}")
        p=c.new_page();errs=[];p.on("pageerror",lambda e:errs.append(str(e)[:200]))
        for pg in ["redwoods","keeping-healthy-at-work"]:
            p.goto(f"http://localhost:8789/pages/{pg}.html");p.wait_for_timeout(700)
            p.screenshot(path=O+f"{pg}_{theme}_gate.png")
            p.click("#examModeButton");p.wait_for_timeout(700)
            n=p.evaluate("document.querySelectorAll('.ie-q').length")
            p.click(".ie-next");p.click(".ie-next");p.wait_for_timeout(500)
            p.screenshot(path=O+f"{pg}_{theme}.png")
            print(theme,pg,"nums",n,p.evaluate("document.querySelector('.ie-q.current')?.textContent"),errs)
        c.close()
srv.terminate()
