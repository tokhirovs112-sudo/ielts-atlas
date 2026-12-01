import subprocess,time,sys
from playwright.sync_api import sync_playwright
srv=subprocess.Popen([sys.executable,"-m","http.server","8794"],cwd="/home/claude/work/ielts-atlas",stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
with sync_playwright() as pw:
    b=pw.chromium.launch();c=b.new_context(viewport={"width":1440,"height":900},service_workers="block");c.add_init_script("try{localStorage.setItem('englisity-theme','dark')}catch(e){}");p=c.new_page()
    cdp=c.new_cdp_session(p)
    def rules(url,sel,prep=None):
        p.goto(url);p.wait_for_timeout(500)
        if prep: prep()
        cdp.send("DOM.enable");cdp.send("CSS.enable")
        root=cdp.send("DOM.getDocument",{"depth":-1})
        nid=cdp.send("DOM.querySelector",{"nodeId":root["root"]["nodeId"],"selector":sel})["nodeId"]
        m=cdp.send("CSS.getMatchedStylesForNode",{"nodeId":nid})
        il=m.get("inlineStyle",{}).get("cssProperties",[])
        print(sel,"inline:",[(x["name"],x["value"]) for x in il if 'background' in x["name"]][:2])
        for r in m["matchedCSSRules"][-5:]:
            props=[(x["name"],x["value"][:40],x.get("important")) for x in r["rule"]["style"]["cssProperties"] if x["name"].startswith("background") and x.get("value")]
            if props: print("   ",r["rule"]["selectorList"]["text"][:150],props[:2])
    rules("http://localhost:8794/pages/full-test-01.html","#fullTest .part-tab.active",lambda:(p.click("#examModeButton"),p.wait_for_timeout(500)))
    rules("http://localhost:8794/pages/mock-01-speaking.html","#mockBegin")
    rules("http://localhost:8794/pages/progress.html",".pg-btn.pri")
    p.goto("http://localhost:8794/pages/mock-01-listening.html");p.wait_for_timeout(400);p.click("#practice");p.wait_for_timeout(400)
    print(p.evaluate("""[...document.querySelectorAll('body *')].filter(e=>{const cs=getComputedStyle(e);const r=e.getBoundingClientRect();return (cs.position==='fixed'||cs.position==='sticky')&&r.height>0&&innerHeight-r.bottom<10}).map(e=>e.tagName+'.'+e.className+' '+getComputedStyle(e).position+' '+Math.round(e.getBoundingClientRect().height)+' w'+Math.round(e.getBoundingClientRect().width))"""))
srv.terminate()
