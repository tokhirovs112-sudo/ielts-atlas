import subprocess,time,sys
from playwright.sync_api import sync_playwright
R="/home/claude/work/ielts-atlas"
srv=subprocess.Popen([sys.executable,"-m","http.server","8781"],cwd=R,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
with sync_playwright() as pw:
    b=pw.chromium.launch()
    ph={k:v for k,v in pw.devices["iPhone 13"].items() if k!="default_browser_type"}
    for u in ["index.html","pages/speaking.html","pages/writing.html","pages/reading.html","pages/vocabulary.html","pages/mock-tests.html"]:
        c=b.new_context(**ph,service_workers="block");p=c.new_page()
        sizes=[]
        p.on("response",lambda r: sizes.append((r.url.replace("http://localhost:8781/",""),len(r.body()) if r.status==200 else 0, r.request.resource_type)) if r.status in (200,) else None)
        # throttle like a slow 4G phone network
        cdp=c.new_cdp_session(p);cdp.send("Network.enable");cdp.send("Network.emulateNetworkConditions",{"offline":False,"latency":150,"downloadThroughput":1.6*1024*1024/8,"uploadThroughput":750*1024/8})
        cdp.send("Emulation.setCPUThrottlingRate",{"rate":4})
        t=time.time();p.goto("http://localhost:8781/"+u,wait_until="load");load=time.time()-t
        fcp=p.evaluate("(performance.getEntriesByName('first-contentful-paint')[0]||{}).startTime||0")
        lcp=p.evaluate("""new Promise(r=>{new PerformanceObserver(l=>{const e=l.getEntries();r(e[e.length-1].startTime)}).observe({type:'largest-contentful-paint',buffered:true});setTimeout(()=>r(-1),3000)})""")
        tot=sum(s[1] for s in sizes)
        big=sorted(sizes,key=lambda s:-s[1])[:6]
        print(f"{u}: {tot/1024:.0f} KB, {len(sizes)} files, first paint {fcp/1000:.1f}s, main content {lcp/1000:.1f}s, load {load:.1f}s")
        for s in big: print(f"     {s[1]/1024:7.0f} KB  {s[0][:80]}")
        c.close()
srv.terminate()
