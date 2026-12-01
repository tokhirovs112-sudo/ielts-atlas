import subprocess,time,sys
from playwright.sync_api import sync_playwright
R="/home/claude/work/ielts-atlas";O="/home/claude/audit/pass/"
srv=subprocess.Popen([sys.executable,"-m","http.server","8798"],cwd=R,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
with sync_playwright() as pw:
    b=pw.chromium.launch()
    for mode,theme in [("desktop","light"),("desktop","dark"),("phone","light")]:
        if mode=="desktop": c=b.new_context(viewport={"width":1440,"height":900},service_workers="block")
        else:
            ph={k:v for k,v in pw.devices["iPhone 13"].items() if k!="default_browser_type"};ph["device_scale_factor"]=1;c=b.new_context(**ph,service_workers="block")
        c.add_init_script(f"try{{localStorage.setItem('englisity-theme','{theme}')}}catch(e){{}}")
        p=c.new_page();errs=[];p.on("pageerror",lambda e:errs.append(str(e)[:200]))
        p.goto("http://localhost:8798/articles/us-dollar.html");p.wait_for_timeout(700);p.screenshot(path=O+f"art_{mode}_{theme}.png")
        p.click("#finishedReadingBtn");p.wait_for_timeout(600);p.screenshot(path=O+f"artq_{mode}_{theme}.png")
        p.goto("http://localhost:8798/pages/articles.html");p.wait_for_timeout(700);p.click('[data-level="C1–C2"]');p.wait_for_timeout(300);p.screenshot(path=O+f"arthub_{mode}_{theme}.png")
        print(mode,theme,errs)
        c.close()
srv.terminate()
