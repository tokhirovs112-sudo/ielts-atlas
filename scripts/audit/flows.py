import subprocess,time,sys
from playwright.sync_api import sync_playwright
from PIL import Image
srv=subprocess.Popen([sys.executable,"-m","http.server","8787"],cwd="/home/claude/work/ielts-atlas",stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
O="/home/claude/audit/"
with sync_playwright() as pw:
    b=pw.chromium.launch();ph={k:v for k,v in pw.devices["iPhone 13"].items() if k!="default_browser_type"};ph["device_scale_factor"]=1
    c=b.new_context(**ph,service_workers="block");p=c.new_page()
    p.goto("http://localhost:8787/pages/speaking.html");p.wait_for_timeout(600)
    p.click('.part-card[data-part="1"]');p.wait_for_timeout(600);p.screenshot(path=O+"fl1.png")
    p.goto("http://localhost:8787/pages/speaking.html");p.wait_for_timeout(600)
    p.click('.part-card[data-part="2"]');p.wait_for_timeout(600);p.screenshot(path=O+"fl2.png")
    p.goto("http://localhost:8787/pages/writing.html#task2");p.wait_for_timeout(800);p.screenshot(path=O+"fl3.png")
    p.goto("http://localhost:8787/pages/writing.html#task2/responsible-tourists");p.wait_for_timeout(900);p.screenshot(path=O+"fl4.png")
srv.terminate()
ims=[Image.open(O+f"fl{i}.png") for i in range(1,5)]
s=Image.new("RGB",(sum(i.size[0] for i in ims)+60,ims[0].size[1]),"#888");x=0
for i in ims: s.paste(i,(x,0));x+=i.size[0]+20
s.save(O+"flows.png")
