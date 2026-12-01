import subprocess,time,sys,datetime
from playwright.sync_api import sync_playwright
R="/home/claude/work/ielts-atlas"
srv=subprocess.Popen([sys.executable,"-m","http.server","8800"],cwd=R,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
def qs(pw,b,day):
    c=b.new_context(viewport={"width":1300,"height":900},service_workers="block");p=c.new_page()
    p.clock.set_fixed_time(datetime.datetime(2026,12,day,10,0,0))
    errs=[];p.on("pageerror",lambda e:errs.append(str(e)))
    p.goto("http://localhost:8800/pages/vocabulary.html#quiz");p.wait_for_timeout(600)
    out=[]
    for i in range(10):
        out.append(p.inner_text(".quiz-question"))
        p.locator(".vocab-option").first.click();p.locator("#quizArea .vocab-btn.primary").click();p.locator("#quizArea .vocab-btn.primary").click()
    note=p.inner_text("#quizNote");c.close();return out,note,errs
with sync_playwright() as pw:
    b=pw.chromium.launch()
    a,n,e=qs(pw,b,1);a2,_,_=qs(pw,b,1);bq,_,_=qs(pw,b,2)
    print(n);print(e)
    print("same day same:",a==a2,"next day overlap:",len(set(a)&set(bq)))
    for q in a: print(" -",q[:110])
srv.terminate()
