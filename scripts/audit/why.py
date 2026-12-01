import subprocess,time,sys,json
from playwright.sync_api import sync_playwright
srv=subprocess.Popen([sys.executable,"-m","http.server","8786"],cwd="/home/claude/work/ielts-atlas",stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
with sync_playwright() as pw:
    b=pw.chromium.launch();c=b.new_context(viewport={"width":390,"height":800},service_workers="block");p=c.new_page()
    cdp=c.new_cdp_session(p)
    def rules(url,sel,prop,theme="light"):
        p.goto(url);p.evaluate(f"localStorage.setItem('englisity-theme','{theme}')");p.reload();p.wait_for_timeout(500)
        cdp.send("DOM.enable");cdp.send("CSS.enable")
        root=cdp.send("DOM.getDocument",{"depth":-1})
        nid=cdp.send("DOM.querySelector",{"nodeId":root["root"]["nodeId"],"selector":sel})["nodeId"]
        m=cdp.send("CSS.getMatchedStylesForNode",{"nodeId":nid})
        out=[]
        for r in m["matchedCSSRules"]:
            props=[x for x in r["rule"]["style"]["cssProperties"] if x["name"].startswith(prop) and x.get("value")]
            if props: out.append((r["rule"]["selectorList"]["text"][:110], r["rule"].get("origin"), [(x["name"],x["value"][:60],x.get("important")) for x in props][:3], r["rule"]["style"].get("styleSheetId","")[:8]))
        return out[-4:]
    for x in rules("http://localhost:8786/pages/writing.html",".page-hero","background"): print("W",x)
    for x in rules("http://localhost:8786/pages/mock-tests.html",".mk-card","background","dark"): print("M",x)
srv.terminate()
