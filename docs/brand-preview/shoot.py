from playwright.sync_api import sync_playwright
SK=open('/home/claude/ielts-atlas/docs/brand-preview/skin.css').read()
def shot(b, w, h, dark, out, brand=True, full=False):
    c=b.new_context(viewport={'width':w,'height':h},device_scale_factor=1 if w>600 else 2,color_scheme='dark' if dark else 'light',service_workers='block')
    if brand:
        c.route('**/englisity-mark.svg*', lambda r: r.fulfill(path='/home/claude/ielts-atlas/docs/brand-preview/logo-mark.svg', content_type='image/svg+xml'))
        c.route('**/englisity-mark-dark.svg*', lambda r: r.fulfill(path='/home/claude/ielts-atlas/docs/brand-preview/logo-mark-dark.svg', content_type='image/svg+xml'))
    pg=c.new_page()
    if brand:
        pg.add_init_script("document.addEventListener('DOMContentLoaded',()=>{document.documentElement.dataset.brand='indigo';const s=document.createElement('style');s.textContent="+repr(SK)+";document.head.appendChild(s)})")
    pg.goto('http://localhost:8765/index.html'); pg.wait_for_timeout(900)
    pg.screenshot(path=out, full_page=full)
    if w<600:
        pg.click('#menuToggle'); pg.wait_for_timeout(500); pg.screenshot(path=out.replace('.png','-menu.png'))
    c.close()
with sync_playwright() as p:
    b=p.chromium.launch()
    for dark in (0,1):
        t='dark' if dark else 'light'
        shot(b,1440,900,dark,f'/tmp/indigo/new-1440-{t}.png')
        shot(b,390,844,dark,f'/tmp/indigo/new-390-{t}.png',full=True)
        shot(b,1440,900,dark,f'/tmp/indigo/old-1440-{t}.png',brand=False)
    b.close()
