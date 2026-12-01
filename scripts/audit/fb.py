import subprocess,time,sys,json
from playwright.sync_api import sync_playwright
R="/home/claude/work/ielts-atlas";O="/home/claude/audit/fb/"
srv=subprocess.Popen([sys.executable,"-m","http.server","8793"],cwd=R,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
with sync_playwright() as pw:
    b=pw.chromium.launch()
    for mode,theme in [("desktop","light"),("desktop","dark"),("phone","light")]:
        if mode=="desktop": c=b.new_context(viewport={"width":1440,"height":900},service_workers="block")
        else:
            ph={k:v for k,v in pw.devices["iPhone 13"].items() if k!="default_browser_type"};ph["device_scale_factor"]=2;c=b.new_context(**ph,service_workers="block")
        c.add_init_script(f"try{{localStorage.setItem('englisity-theme','{theme}');localStorage.setItem('englisity-feedback-force','1')}}catch(e){{}}")
        posted=[]
        c.route("**/api/feedback",lambda r:(posted.append(r.request.post_data),r.fulfill(status=200,body='{"ok":true}',content_type="application/json")))
        p=c.new_page();errs=[];p.on("pageerror",lambda e:errs.append(str(e)[:200]))
        p.goto("http://localhost:8793/pages/dolls.html");p.wait_for_timeout(600)
        p.click("#practiceModeButton");p.wait_for_timeout(300)
        p.evaluate("EnglisityTrack.finish(9,13)")
        p.wait_for_selector(".fb-card.in",timeout=5000);p.wait_for_timeout(400)
        p.screenshot(path=O+f"{mode}_{theme}_1.png")
        p.click('.fb-face[data-v="bad"]');p.wait_for_timeout(400)
        p.locator(".fb-chip").nth(1).click();p.locator(".fb-chip").nth(2).click()
        p.fill(".fb-text","Question 7 answer should be FALSE, the passage says the opposite.")
        p.screenshot(path=O+f"{mode}_{theme}_2.png")
        p.click(".fb-send");p.wait_for_timeout(500);p.screenshot(path=O+f"{mode}_{theme}_3.png")
        # amazing path on another page
        p.goto("http://localhost:8793/pages/listening-test-02.html");p.wait_for_timeout(500)
        p.evaluate("(()=>{const s=JSON.parse(localStorage.getItem('englisity-feedback-v1'));s.last=0;localStorage.setItem('englisity-feedback-v1',JSON.stringify(s))})()")
        p.evaluate("EnglisityTrack.finish(35,40)");p.wait_for_selector(".fb-card.in",timeout=5000)
        p.click('.fb-face[data-v="great"]');p.wait_for_timeout(400);p.screenshot(path=O+f"{mode}_{theme}_4.png")
        print(mode,theme,errs,posted)
        c.close()
srv.terminate()
