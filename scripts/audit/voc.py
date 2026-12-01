import subprocess,time,sys
from playwright.sync_api import sync_playwright
R="/home/claude/work/ielts-atlas";O="/home/claude/audit/pass/"
srv=subprocess.Popen([sys.executable,"-m","http.server","8791"],cwd=R,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
with sync_playwright() as pw:
    b=pw.chromium.launch()
    for mode,theme in [("desktop","light"),("desktop","dark"),("phone","light")]:
        if mode=="desktop": c=b.new_context(viewport={"width":1440,"height":900},service_workers="block")
        else:
            ph={k:v for k,v in pw.devices["iPhone 13"].items() if k!="default_browser_type"};ph["device_scale_factor"]=1;c=b.new_context(**ph,service_workers="block")
        c.add_init_script(f"try{{localStorage.setItem('englisity-theme','{theme}')}}catch(e){{}}")
        p=c.new_page();errs=[];p.on("pageerror",lambda e:errs.append(str(e)[:200]))
        p.goto("http://localhost:8791/pages/vocabulary.html#library");p.wait_for_timeout(700)
        p.locator(".vlib-tile").nth(1).click();p.wait_for_timeout(200);p.locator("#libPopActs button.pri").click();p.wait_for_timeout(200);p.click("#libPopClose")
        p.locator(".vlib-tile").nth(3).click();p.locator("#libPopActs button:has-text('already')").click();p.click("#libPopClose")
        p.evaluate("document.getElementById('vocabTabs').scrollIntoView()");p.wait_for_timeout(300)
        p.screenshot(path=O+f"voc_{mode}_{theme}.png")
        p.locator(".vlib-tile").nth(5).click();p.wait_for_timeout(200);p.screenshot(path=O+f"voc_pop_{mode}_{theme}.png")
        print(mode,theme,p.inner_text("#libCount"),errs)
        c.close()
srv.terminate()
