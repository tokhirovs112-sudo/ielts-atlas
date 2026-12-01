import subprocess,time,sys
from playwright.sync_api import sync_playwright
srv=subprocess.Popen([sys.executable,"-m","http.server","8785"],cwd="/home/claude/work/ielts-atlas",stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
with sync_playwright() as pw:
    b=pw.chromium.launch();ph={k:v for k,v in pw.devices["iPhone 13"].items() if k!="default_browser_type"};ph["device_scale_factor"]=1
    c=b.new_context(**ph,service_workers="block")
    c.add_init_script("""try{const d=new Date();const k=d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0');localStorage.setItem('englisity-quiz-streak-v1',JSON.stringify({current:2,longest:3,lastActive:k}));localStorage.setItem('englisity-history-v1',JSON.stringify([{at:Date.now()-3600e3,item:'Listening: Listening Mock 02',score:27,total:40,path:'/pages/listening-test-02.html'}]));}catch(e){}""")
    p=c.new_page()
    for u,n in [("index.html","r1"),("pages/speaking.html","r2")]:
        p.goto("http://localhost:8785/"+u);p.wait_for_timeout(700);p.screenshot(path=f"/home/claude/audit/{n}.png")
    p.goto("http://localhost:8785/index.html");p.wait_for_timeout(500);p.click("#menuToggle");p.wait_for_timeout(400);p.screenshot(path="/home/claude/audit/r3.png")
srv.terminate()
from PIL import Image
ims=[Image.open(f"/home/claude/audit/{n}.png") for n in ("r1","r2","r3")]
s=Image.new("RGB",(sum(i.size[0] for i in ims)+40,ims[0].size[1]),"#888");x=0
for i in ims: s.paste(i,(x,0));x+=i.size[0]+20
s.save("/home/claude/audit/returning.png")
