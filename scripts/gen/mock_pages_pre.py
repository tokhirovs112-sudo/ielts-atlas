import re
R='/home/claude/work/ielts-atlas/'
src=open(R+'pages/full-tests.html').read()
head=src[:src.index('<style>')]
links=src[src.index('</style>')+8:src.index('</head>')]
topbar=src[src.index('<body>')+6:src.index('<main class="container">')].replace('<a class="active" href="reading.html">','<a href="reading.html">')
SCRIPTS='<script src="../js/features.js?v=20261212-counts"></script><script src="../js/app.js?v=20261211-brand"></script><!-- Cloudflare Web Analytics: counts visits, no cookies --><script type="module" src="https://static.cloudflareinsights.com/beacon.min.js" data-cf-beacon=\'{"token": "ac91466da98a415b93a1320d7a491246"}\'></script>'
REN=[]
def page(path,title,desc,css,body,scripts):
    for x,y in REN: path=path.replace(x,y);title=title.replace(x,y);desc=desc.replace(x,y);body=body.replace(x,y);scripts=scripts.replace(x,y)
    h=head.replace('Full IELTS Reading Test — Englisity',title).replace('pages/full-tests.html',path)
    h=re.sub(r'(<meta name="description" content=")[^"]*',r'\g<1>'+desc,h)
    h=re.sub(r'(<meta property="og:description" content=")[^"]*',r'\g<1>'+desc,h)
    h=re.sub(r'(<meta property="og:title" content=")[^"]*',r'\g<1>'+title,h)
    extra='<link rel="stylesheet" href="../css/speaking-mock.css?v=20261211-brand">' if 'speaking' in path else ''
    open(R+path,'w').write(h+'<style>'+css+'</style>'+links+extra+'</head><body>'+topbar+body+scripts+SCRIPTS+'</body></html>')
CRUMB=lambda here:'<nav class="breadcrumb" aria-label="Breadcrumb"><a href="../index.html">Home</a><span class="crumb-sep" aria-hidden="true">›</span><a href="mock-tests.html">Full mock tests</a><span class="crumb-sep" aria-hidden="true">›</span><span aria-current="page">%s</span></nav>'%here

# ---------------- Writing ----------------
WCSS='''
.mw-bar{position:sticky;top:0;z-index:20;display:flex;flex-wrap:wrap;align-items:center;gap:10px;margin:18px 0;padding:12px 16px;border:1px solid #e3e7ef;border-radius:16px;background:#fff}
.mw-tabs{display:flex;gap:6px}.mw-tab{min-height:42px;padding:0 16px;border-radius:999px;border:1px solid #e3e7ef;background:#fff;color:#2b3346;font-weight:800}
.mw-tab.on{background:#4d52ac;border-color:#4d52ac;color:#fff}.mw-tab small{font-weight:600;opacity:.85;margin-left:6px}
.mw-sp{flex:1}.mw-timer{font:800 1.2rem/1 "Inter","Segoe UI",sans-serif;color:#2b3346;font-variant-numeric:tabular-nums}.mw-timer.low{color:#a33a35}
.mw-res{margin:18px 0;padding:16px 18px;border:1px solid var(--line);border-radius:16px;background:var(--card,#fff)}.mw-res h3{margin:0 0 8px;font-size:1.02rem}.mw-band{font-size:1.5rem;font-weight:800;margin:6px 0 2px}.mw-band:empty,.mw-how:empty{display:none}.mw-end{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin-top:16px}.mw-again{min-height:42px;padding:0 16px;border-radius:999px;border:1px solid var(--line);background:transparent;color:inherit;font-weight:700}.mw-finish{min-height:42px;padding:0 18px;border-radius:999px;border:0;background:#4d52ac;color:#fff;font-weight:800}
.mw-task{padding:22px;border:1px solid #e3e7ef;border-radius:20px;background:#fff;margin-bottom:22px}
.mw-task h2{margin:0 0 6px;font-size:1.3rem}.mw-meta{margin:0 0 14px;color:var(--ink-718078,#767c88);font-size:.9rem}
.mw-q{margin:0 0 14px;padding:14px 16px;border-left:4px solid #4d52ac;border-radius:10px;background:#f4f7fb;line-height:1.65}
.mw-chart{display:block;width:100%;max-width:720px;height:auto;margin:6px auto 16px;border:1px solid #e3e7ef;border-radius:12px;background:#fff}
.mw-task textarea{width:100%;min-height:340px;padding:14px;border:1px solid #d2d8e4;border-radius:14px;font:inherit;font-size:16px;line-height:1.7;resize:vertical;background:#fff;color:#2b3346}
.mw-count{margin:8px 2px 0;color:var(--ink-718078,#767c88);font-size:.88rem}.mw-count b{color:#2b3346}
.mw-summary{padding:22px;border:1px solid #d5dded;border-radius:20px;background:#f0f4fb;margin-bottom:30px}
.mw-summary h2{margin:0 0 8px}.mw-next{display:inline-flex;align-items:center;min-height:44px;padding:0 20px;border-radius:999px;background:#4d52ac;color:#fff;font-weight:800;text-decoration:none;margin-top:10px}
html[data-theme="dark"] body .mw-bar,html[data-theme="dark"] body .mw-task{background:#161616!important;border-color:#282828!important}
html[data-theme="dark"] body .mw-tab:not(.on){background:#161616!important;border-color:#282828!important;color:#f1f1f1!important}
html[data-theme="dark"] body .mw-timer,html[data-theme="dark"] body .mw-count b{color:#f1f1f1!important}
html[data-theme="dark"] body .mw-q{background:#1b1b1b!important;color:#eaeaea!important}
html[data-theme="dark"] body .mw-task textarea{background:#131313!important;border-color:#282828!important;color:#f1f1f1!important}
html[data-theme="dark"] body .mw-summary{background:#1a1a1a!important;border-color:#282828!important}
html[data-theme="dark"] body .mw-tab.on,html[data-theme="dark"] body .mw-finish,html[data-theme="dark"] body .mw-next{background:#5053c7!important}
@media(max-width:600px){.mw-bar{padding:10px}.mw-tab{padding:0 12px}.mw-task{padding:16px}.mw-task textarea{min-height:280px}}
'''
