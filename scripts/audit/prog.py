import subprocess,time,sys
from playwright.sync_api import sync_playwright
R="/home/claude/work/ielts-atlas";O="/home/claude/audit/pass/"
srv=subprocess.Popen([sys.executable,"-m","http.server","8790"],cwd=R,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
B="http://localhost:8790/"
with sync_playwright() as pw:
    b=pw.chromium.launch()
    for mode in ["desktop","phone"]:
      for theme in ["light","dark"]:
        if mode=="desktop": c=b.new_context(viewport={"width":1440,"height":900},service_workers="block")
        else:
            ph={k:v for k,v in pw.devices["iPhone 13"].items() if k!="default_browser_type"};ph["device_scale_factor"]=1;c=b.new_context(**ph,service_workers="block")
        c.add_init_script(f"try{{localStorage.setItem('englisity-theme','{theme}')}}catch(e){{}}")
        p=c.new_page();errs=[];p.on("pageerror",lambda e:errs.append(str(e)[:200]))
        p.goto(B+"pages/progress.html");p.wait_for_timeout(500);p.screenshot(path=O+f"prog_empty_{mode}_{theme}.png")
        p.goto(B+"pages/listening-test-01.html");p.wait_for_timeout(300);p.evaluate("EnglisityTrack.finish(30, 40)")
        p.goto(B+"pages/passage-1.html");p.wait_for_timeout(300)
        p.evaluate("document.body.classList.add('exam-mode'); EnglisityTrack.finish(27, 40, 'Reading: Full test')")
        p.evaluate("EnglisityTrack.finish(12, 18, 'AI writing check: Task 2 youth-crime'); EnglisityTrack.finish(13, 18, 'AI speaking check: answer')")
        p.goto(B+"pages/progress.html");p.wait_for_timeout(500);p.screenshot(path=O+f"prog_full_{mode}_{theme}.png",full_page=(mode=="phone"))
        print(mode,theme,errs)
        c.close()
srv.terminate()
