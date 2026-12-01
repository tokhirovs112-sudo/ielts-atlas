# Dark mode: elements with a filled green background (buttons, badges) on every page and in key states.
import subprocess,time,sys,glob
from playwright.sync_api import sync_playwright
R="/home/claude/work/ielts-atlas"
pages=["index.html"]+sorted(glob.glob("pages/*.html",root_dir=R))+sorted(glob.glob("articles/*.html",root_dir=R))[:2]
srv=subprocess.Popen([sys.executable,"-m","http.server","8791"],cwd=R,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
JS=r"""() => {const out={};const parse=c=>{const m=c&&c.match(/rgba?\(([\d.]+),\s*([\d.]+),\s*([\d.]+)(?:,\s*([\d.]+))?/);return m?[+m[1],+m[2],+m[3],m[4]===undefined?1:+m[4]]:null};
 const isG=p=>{if(!p||p[3]<0.5)return false;const [r,g,b]=p;const mx=Math.max(r,g,b),mn=Math.min(r,g,b);const l=(mx+mn)/510;const s=mx===mn?0:(mx-mn)/(255-Math.abs(mx+mn-255));return g===mx&&g>r+20&&l>0.15&&l<0.5&&s>0.3};
 const name=e=>e.tagName.toLowerCase()+(e.id?'#'+e.id:'')+(typeof e.className==='string'&&e.className.trim()?'.'+e.className.trim().split(/\s+/).slice(0,3).join('.'):'');
 for(const e of document.querySelectorAll('body *')){if(!e.getClientRects().length)continue;const cs=getComputedStyle(e);let p=parse(cs.backgroundColor);let g=isG(p);
   if(!g&&cs.backgroundImage.includes('gradient')){g=(cs.backgroundImage.match(/rgba?\([^)]*\)/g)||[]).map(parse).some(isG)}
   if(g){const k=name(e);out[k]=out[k]||(cs.backgroundColor+' '+cs.color)}}
 return out}"""
res={}
with sync_playwright() as pw:
    b=pw.chromium.launch();c=b.new_context(viewport={"width":1440,"height":900},service_workers="block");c.add_init_script("try{localStorage.setItem('englisity-theme','dark')}catch(e){}");p=c.new_page()
    for u in pages:
        p.goto("http://localhost:8791/"+u);p.wait_for_timeout(300)
        for k,v in p.evaluate(JS).items(): res.setdefault(k,[v,set()])[1].add(u)
    # states: listening results, reading results
    p.goto("http://localhost:8791/pages/mock-01-listening.html");p.wait_for_timeout(300);p.click("#practice");p.wait_for_timeout(300)
    p.evaluate("document.getElementById('submit').click()");p.wait_for_timeout(600)
    for k,v in p.evaluate(JS).items(): res.setdefault(k,[v,set()])[1].add("mock-01-listening RESULTS")
    p.goto("http://localhost:8791/pages/mock-01-reading.html");p.wait_for_timeout(300);p.click("#practiceModeButton");p.wait_for_timeout(300)
    p.evaluate("[...document.querySelectorAll('button')].find(b=>/submit|check answers|finish/i.test(b.textContent))?.click()");p.wait_for_timeout(500)
    p.evaluate("[...document.querySelectorAll('.modal button, dialog button, button')].find(b=>/submit|yes/i.test(b.textContent)&&b.offsetParent)?.click()");p.wait_for_timeout(600)
    for k,v in p.evaluate(JS).items(): res.setdefault(k,[v,set()])[1].add("mock-01-reading RESULTS")
srv.terminate()
for k,(v,ps) in sorted(res.items(),key=lambda kv:-len(kv[1][1])): print(f"{len(ps):3d} {k[:70]:70s} {v[:44]} e.g. {sorted(ps)[0]}")
