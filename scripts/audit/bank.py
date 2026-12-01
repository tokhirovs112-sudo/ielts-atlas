import subprocess,time,sys,json
from playwright.sync_api import sync_playwright
srv=subprocess.Popen([sys.executable,"-m","http.server","8784"],cwd="/home/claude/work/ielts-atlas",stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
with sync_playwright() as pw:
    b=pw.chromium.launch();p=b.new_page();p.goto("http://localhost:8784/pages/speaking.html");p.wait_for_timeout(800)
    print(p.evaluate("""(()=>{const S=window.EnglisitySpeakingBank.sets;const o={};for(const k of Object.keys(S)){const v=S[k];o[k]={items:v.length,qs:v.reduce((a,x)=>a+((x&&x.questions&&x.questions.length)||1),0)}}return o})()"""))
    p.goto("http://localhost:8784/pages/vocabulary.html");p.wait_for_timeout(800)
    print(p.evaluate("document.body.innerText.match(/\\d+ words in \\d+ topics/)?.[0]"))
    p.goto("http://localhost:8784/pages/podcasts.html");p.wait_for_timeout(800)
    print("podcast cards",p.evaluate("document.querySelectorAll('.resource-card, .library-card, article').length"))
    p.goto("http://localhost:8784/pages/articles.html");p.wait_for_timeout(800)
    print("article cards",p.evaluate("document.querySelectorAll('.resource-card, .library-card, article').length"))
srv.terminate()
