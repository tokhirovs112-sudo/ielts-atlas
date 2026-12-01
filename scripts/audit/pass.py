import subprocess,time,sys,json
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw
R="/home/claude/work/ielts-atlas";O="/home/claude/audit/pass/"
pages=sys.argv[1].split(",")
srv=subprocess.Popen([sys.executable,"-m","http.server","8786"],cwd=R,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
CHECK="""()=>{const out=[];const W=innerWidth;
if(document.documentElement.scrollWidth>W+2)out.push('horizontal scroll '+document.documentElement.scrollWidth);
document.querySelectorAll('img').forEach(i=>{if(i.complete&&i.naturalWidth===0&&i.offsetParent)out.push('broken img '+i.getAttribute('src'))});
document.querySelectorAll('body *').forEach(e=>{if(!e.offsetParent||e.children.length)return;const r=e.getBoundingClientRect();if(r.width&&r.right>W+2&&getComputedStyle(e).position!=='fixed')out.push('off-screen '+e.tagName+'.'+e.className+' '+(e.textContent||'').trim().slice(0,30))});
return out.slice(0,6)}"""
res={}
with sync_playwright() as pw:
    b=pw.chromium.launch()
    for mode in ["desktop","phone"]:
        for theme in ["light","dark"]:
            if mode=="desktop": c=b.new_context(viewport={"width":1440,"height":900},service_workers="block")
            else:
                ph={k:v for k,v in pw.devices["iPhone 13"].items() if k!="default_browser_type"};ph["device_scale_factor"]=1
                c=b.new_context(**ph,service_workers="block")
            c.add_init_script(f"try{{localStorage.setItem('englisity-theme','{theme}')}}catch(e){{}}")
            p=c.new_page();errs=[]
            p.on("pageerror",lambda e:errs.append("JS: "+str(e)[:120]))
            p.on("console",lambda m:errs.append("console: "+m.text[:120]) if m.type=="error" and "cloudflareinsights" not in m.text and "Failed to load resource" not in m.text else None)
            shots=[]
            for u in pages:
                errs.clear()
                p.goto("http://localhost:8786/"+u);p.wait_for_timeout(700)
                pr=p.evaluate(CHECK)+list(errs)
                if pr: res[f"{mode}-{theme} {u}"]=pr
                f=O+f"{mode}_{theme}_"+u.replace("/","_")+".png";p.screenshot(path=f);shots.append((u,f))
            c.close()
            ims=[Image.open(f) for _,f in shots];w,h=ims[0].size
            cols=5 if mode=="phone" else 3;sc=0.6 if mode=="phone" else 0.42
            Wd,Ht=int(w*sc),int(h*sc);rows=(len(ims)+cols-1)//cols
            s=Image.new("RGB",(cols*(Wd+10)+10,rows*(Ht+26)+10),"#777");d=ImageDraw.Draw(s)
            for i,(im,(u,_)) in enumerate(zip(ims,shots)):
                x=10+(i%cols)*(Wd+10);y=10+(i//cols)*(Ht+26);d.text((x,y),u,fill="#000");s.paste(im.resize((Wd,Ht)),(x,y+14))
            s.save(O+f"sheet_{mode}_{theme}_{sys.argv[2]}.png")
srv.terminate()
print(json.dumps(res,indent=1))
