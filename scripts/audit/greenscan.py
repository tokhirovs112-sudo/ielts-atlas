# Lists every element that still has a dark-green surface, border or gradient in dark mode.
import subprocess,time,sys,glob,json,os
from playwright.sync_api import sync_playwright
R="/home/claude/work/ielts-atlas"
pages=["index.html"]+sorted(glob.glob("pages/*.html",root_dir=R))+sorted(glob.glob("articles/*.html",root_dir=R))
srv=subprocess.Popen([sys.executable,"-m","http.server","8780"],cwd=R,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
JS=r"""() => {
 const out={};
 const parse=c=>{const m=c&&c.match(/rgba?\(([\d.]+),\s*([\d.]+),\s*([\d.]+)(?:,\s*([\d.]+))?/);return m?[+m[1],+m[2],+m[3],m[4]===undefined?1:+m[4]]:null};
 const green=p=>p&&p[3]>0.05&&p[1]>p[0]+6&&p[1]>p[2]-2&&(0.2126*p[0]+0.7152*p[1]+0.0722*p[2])/255<0.32;
 const name=e=>e.tagName.toLowerCase()+(e.id?'#'+e.id:'')+(typeof e.className==='string'&&e.className.trim()?'.'+e.className.trim().split(/\s+/).slice(0,3).join('.'):'');
 const add=(k,v)=>{out[k]=out[k]||v};
 for(const e of document.querySelectorAll('body, body *')){
   if(!e.getClientRects().length)continue;
   const cs=getComputedStyle(e);
   const bg=parse(cs.backgroundColor);
   if(green(bg))add('bg '+name(e),cs.backgroundColor);
   if(cs.backgroundImage&&cs.backgroundImage!=='none'){const cols=(cs.backgroundImage.match(/rgba?\([^)]*\)/g)||[]).map(parse);if(cols.some(green))add('grad '+name(e),cs.backgroundImage.slice(0,90));}
   for(const s of ['Top','Bottom','Left','Right']){const w=parseFloat(cs['border'+s+'Width']);if(w>0&&green(parse(cs['border'+s+'Color']))){add('border '+name(e),cs['border'+s+'Color']);break}}
   for(const pse of ['::before','::after']){const ps=getComputedStyle(e,pse);if(ps.content&&ps.content!=='none'){const b=parse(ps.backgroundColor);if(green(b))add('bg '+name(e)+pse,ps.backgroundColor);if(ps.backgroundImage!=='none'&&(ps.backgroundImage.match(/rgba?\([^)]*\)/g)||[]).map(parse).some(green))add('grad '+name(e)+pse,ps.backgroundImage.slice(0,90));}}
 }
 return out;
}"""
res={}
with sync_playwright() as pw:
    b=pw.chromium.launch()
    for vp in [{"width":1440,"height":900},{"width":390,"height":844}]:
        c=b.new_context(viewport=vp,service_workers="block");c.add_init_script("try{localStorage.setItem('englisity-theme','dark')}catch(e){}")
        p=c.new_page()
        for u in pages:
            p.goto("http://localhost:8780/"+u);p.wait_for_timeout(350)
            for k,v in p.evaluate(JS).items():
                res.setdefault(k,{"v":v,"pages":set()})["pages"].add(u)
        c.close()
srv.terminate()
items=sorted(res.items(),key=lambda kv:-len(kv[1]["pages"]))
for k,v in items:
    ps=sorted(v["pages"]); print(f"{len(ps):3d}  {k}  {v['v'][:70]}  e.g. {ps[0]}")
print(len(items),"kinds")
