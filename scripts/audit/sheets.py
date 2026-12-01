import subprocess,time,sys,os
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw, ImageFont
R="/home/claude/work/ielts-atlas";O="/home/claude/audit/"
mode=sys.argv[1] if len(sys.argv)>1 else "phone"
theme=sys.argv[2] if len(sys.argv)>2 else "light"
pages=sys.argv[3].split(",")
srv=subprocess.Popen([sys.executable,"-m","http.server","8782"],cwd=R,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
shots=[]
with sync_playwright() as pw:
    b=pw.chromium.launch()
    if mode=="phone":
        ph={k:v for k,v in pw.devices["iPhone 13"].items() if k!="default_browser_type"}; ph["device_scale_factor"]=1
        c=b.new_context(**ph,service_workers="block")
    else:
        c=b.new_context(viewport={"width":1440,"height":900},device_scale_factor=1,service_workers="block")
    c.add_init_script(f"try{{localStorage.setItem('englisity-theme','{theme}')}}catch(e){{}}")
    p=c.new_page()
    for u in pages:
        p.goto("http://localhost:8782/"+u);p.wait_for_timeout(600)
        f=O+"s_"+u.replace("/","_")+".png";p.screenshot(path=f);shots.append((u,f))
srv.terminate()
ims=[Image.open(f) for _,f in shots]
w,h=ims[0].size; cols=4 if mode=="phone" else 2
scale=1 if mode=="phone" else 0.6
W=int(w*scale);H=int(h*scale)
rows=(len(ims)+cols-1)//cols
sheet=Image.new("RGB",(cols*W+(cols+1)*12,rows*(H+30)+12),"#888")
d=ImageDraw.Draw(sheet)
for i,(im,(u,_)) in enumerate(zip(ims,shots)):
    x=12+(i%cols)*(W+12);y=12+(i//cols)*(H+30)
    d.text((x,y),u,fill="#000")
    sheet.paste(im.resize((W,H)),(x,y+16))
out=O+f"sheet_{mode}_{theme}_{sys.argv[4] if len(sys.argv)>4 else 'a'}.png";sheet.save(out);print(out,sheet.size)
