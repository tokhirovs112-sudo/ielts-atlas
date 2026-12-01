import subprocess,time,sys
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw
R="/home/claude/work/ielts-atlas";O="/home/claude/audit/"
pages=sys.argv[1].split(",");tag=sys.argv[2];theme=sys.argv[3] if len(sys.argv)>3 else "light"
srv=subprocess.Popen([sys.executable,"-m","http.server","8783"],cwd=R,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
ims=[]
with sync_playwright() as pw:
    b=pw.chromium.launch();ph={k:v for k,v in pw.devices["iPhone 13"].items() if k!="default_browser_type"};ph["device_scale_factor"]=1
    c=b.new_context(**ph,service_workers="block");c.add_init_script(f"try{{localStorage.setItem('englisity-theme','{theme}')}}catch(e){{}}");p=c.new_page()
    for u in pages:
        p.goto("http://localhost:8783/"+u);p.wait_for_timeout(700)
        f=O+"f_"+u.replace("/","_")+".png";p.screenshot(path=f,full_page=True);im=Image.open(f);ims.append((u,im))
        print(u,"page height",im.size[1],"px =",round(im.size[1]/664,1),"phone screens")
srv.terminate()
H=1900
cols=[]
for u,im in ims:
    s=H/im.size[1]; w=int(im.size[0]*s)
    if w<120: # very long page: split into 2 strips
        half=im.size[1]//2; a=im.crop((0,0,im.size[0],half));bb=im.crop((0,half,im.size[0],im.size[1]))
        s=H/half; w=int(im.size[0]*s); strip=Image.new("RGB",(2*w+6,H),"#888"); strip.paste(a.resize((w,H)),(0,0)); strip.paste(bb.resize((w,int(bb.size[1]*s))),(w+6,0)); cols.append((u,strip))
    else: cols.append((u,im.resize((w,H))))
W=sum(c.size[0] for _,c in cols)+12*(len(cols)+1)
sheet=Image.new("RGB",(W,H+40),"#888");d=ImageDraw.Draw(sheet);x=12
for u,c in cols:
    d.text((x,4),u,fill="#000");sheet.paste(c,(x,24));x+=c.size[0]+12
sheet.save(O+f"full_{tag}.png");print(sheet.size)
