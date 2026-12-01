import re
R='/home/claude/work/ielts-atlas/'
src=open(R+'pages/full-tests.html').read()
head=src[:src.index('<style>')]
links=src[src.index('</style>')+8:src.index('</head>')]
topbar=src[src.index('<body>')+6:src.index('<main class="container">')].replace('<a class="active" href="reading.html">','<a href="reading.html">')
SCRIPTS='<script src="../js/features.js?v=20261129-look2"></script><script src="../js/app.js?v=20261128-refresh"></script><!-- Cloudflare Web Analytics: counts visits, no cookies --><script type="module" src="https://static.cloudflareinsights.com/beacon.min.js" data-cf-beacon=\'{"token": "ac91466da98a415b93a1320d7a491246"}\'></script>'
def page(path,title,desc,css,body,scripts):
    h=head.replace('Full IELTS Reading Test — Englisity',title).replace('pages/full-tests.html',path)
    h=re.sub(r'(<meta name="description" content=")[^"]*',r'\g<1>'+desc,h)
    h=re.sub(r'(<meta property="og:description" content=")[^"]*',r'\g<1>'+desc,h)
    h=re.sub(r'(<meta property="og:title" content=")[^"]*',r'\g<1>'+title,h)
    extra='<link rel="stylesheet" href="../css/speaking-mock.css?v=20261127-1">' if 'speaking' in path else ''
    open(R+path,'w').write(h+'<style>'+css+'</style>'+links+extra+'</head><body>'+topbar+body+scripts+SCRIPTS+'</body></html>')
CRUMB=lambda here:'<nav class="breadcrumb" aria-label="Breadcrumb"><a href="../index.html">Home</a><span class="crumb-sep" aria-hidden="true">›</span><a href="mock-tests.html">Full mock tests</a><span class="crumb-sep" aria-hidden="true">›</span><span aria-current="page">%s</span></nav>'%here

# ---------------- Writing ----------------
WCSS='''
.mw-bar{position:sticky;top:0;z-index:20;display:flex;flex-wrap:wrap;align-items:center;gap:10px;margin:18px 0;padding:12px 16px;border:1px solid #e2e9e1;border-radius:16px;background:#fff}
.mw-tabs{display:flex;gap:6px}.mw-tab{min-height:42px;padding:0 16px;border-radius:999px;border:1px solid #e2e9e1;background:#fff;color:#1d3a31;font-weight:800}
.mw-tab.on{background:#276c5c;border-color:#276c5c;color:#fff}.mw-tab small{font-weight:600;opacity:.85;margin-left:6px}
.mw-sp{flex:1}.mw-timer{font:800 1.2rem/1 "Manrope","DM Sans",sans-serif;color:#1d3a31;font-variant-numeric:tabular-nums}.mw-timer.low{color:#a33a35}
.mw-res{margin:18px 0;padding:16px 18px;border:1px solid var(--line);border-radius:16px;background:var(--card,#fff)}.mw-res h3{margin:0 0 8px;font-size:1.02rem}.mw-band{font-size:1.5rem;font-weight:800;margin:6px 0 2px}.mw-band:empty,.mw-how:empty{display:none}.mw-end{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin-top:16px}.mw-again{min-height:42px;padding:0 16px;border-radius:999px;border:1px solid var(--line);background:transparent;color:inherit;font-weight:700}.mw-finish{min-height:42px;padding:0 18px;border-radius:999px;border:0;background:#276c5c;color:#fff;font-weight:800}
.mw-task{padding:22px;border:1px solid #e2e9e1;border-radius:20px;background:#fff;margin-bottom:22px}
.mw-task h2{margin:0 0 6px;font-size:1.3rem}.mw-meta{margin:0 0 14px;color:var(--ink-718078,#718078);font-size:.9rem}
.mw-q{margin:0 0 14px;padding:14px 16px;border-left:4px solid #276c5c;border-radius:10px;background:#f3f8f4;line-height:1.65}
.mw-chart{display:block;width:100%;max-width:720px;height:auto;margin:6px auto 16px;border:1px solid #e2e9e1;border-radius:12px;background:#fff}
.mw-task textarea{width:100%;min-height:340px;padding:14px;border:1px solid #cfdcd2;border-radius:14px;font:inherit;font-size:16px;line-height:1.7;resize:vertical;background:#fff;color:#1d3a31}
.mw-count{margin:8px 2px 0;color:var(--ink-718078,#718078);font-size:.88rem}.mw-count b{color:#1d3a31}
.mw-summary{padding:22px;border:1px solid #cfe2d5;border-radius:20px;background:#eef6f0;margin-bottom:30px}
.mw-summary h2{margin:0 0 8px}.mw-next{display:inline-flex;align-items:center;min-height:44px;padding:0 20px;border-radius:999px;background:#276c5c;color:#fff;font-weight:800;text-decoration:none;margin-top:10px}
html[data-theme="dark"] body .mw-bar,html[data-theme="dark"] body .mw-task{background:#161616!important;border-color:#282828!important}
html[data-theme="dark"] body .mw-tab:not(.on){background:#161616!important;border-color:#282828!important;color:#f1f1f1!important}
html[data-theme="dark"] body .mw-timer,html[data-theme="dark"] body .mw-count b{color:#f1f1f1!important}
html[data-theme="dark"] body .mw-q{background:#1b1b1b!important;color:#eaeaea!important}
html[data-theme="dark"] body .mw-task textarea{background:#131313!important;border-color:#282828!important;color:#f1f1f1!important}
html[data-theme="dark"] body .mw-summary{background:#1a1a1a!important;border-color:#282828!important}
html[data-theme="dark"] body .mw-tab.on,html[data-theme="dark"] body .mw-finish,html[data-theme="dark"] body .mw-next{background:#2f7550!important}
@media(max-width:600px){.mw-bar{padding:10px}.mw-tab{padding:0 12px}.mw-task{padding:16px}.mw-task textarea{min-height:280px}}
'''
T1Q='The chart below shows the results of a European survey into young people’s expectations for change in five different areas of life in the next 20 years. They were asked if they thought things would improve or get worse.'
T1I='Summarise the information by selecting and reporting the main features, and make comparisons where relevant.'
T2Q='Nowadays, many people use the Internet to get medical advice instead of going to see a doctor. Why is this? Do you think it is a positive or negative development?'
T2I='Give reasons for your answer and include any relevant examples from your own knowledge or experience.'
def task(n,mins,minw,q,instr,extra=''):
    return ('<section class="mw-task writing-editor" id="mwTask%d"%s><h2>Writing Task %d</h2><p class="mw-meta">Spend about %d minutes on this task. Write at least %d words.</p><div class="mw-q"><p>%s</p><p>%s</p></div>%s'
     '<label class="sr-only" for="task%dDraft">Your answer to Task %d</label><textarea id="task%dDraft" spellcheck="false" placeholder="Write your answer here…"></textarea><p class="mw-count" id="mwCount%d"><b>0</b> words</p>'
     '</section>')%(n,'' if n==1 else ' hidden',n,mins,minw,q,instr,extra,n,n,n,n)
chart='<img class="mw-chart" src="../images/mock/mock-01-task1-chart.png" alt="Bar chart: young people’s expectations for change. Communication between people: 54% will improve, 46% get worse. Quality of food: 49% and 51%. Quality of water: 40% and 60%. Quality of air in cities: 23% and 77%. Health: 42% and 58%." width="1280" height="660">'
wbody=('<main class="container"><section class="page-hero">'+CRUMB('Writing')+'<div class="eyebrow">FULL MOCK TEST 1 · SECTION 3 OF 4</div><h1>Writing</h1><p>Two tasks in 60 minutes, like the real exam. Your writing is saved on this device as you type. When you finish, both tasks are marked by AI and you get your estimated band.</p></section>'
 '<div class="mw-bar"><div class="mw-tabs"><button class="mw-tab on" type="button" data-task="1">Task 1<small id="mwTab1">0 w</small></button><button class="mw-tab" type="button" data-task="2">Task 2<small id="mwTab2">0 w</small></button></div><span class="mw-sp"></span><span class="mw-timer" id="mwTimer" aria-live="off">60:00</span><button class="mw-finish" type="button" id="mwFinish">Finish writing</button></div>'
 +task(1,20,150,T1Q,T1I,chart)+task(2,40,250,T2Q,T2I)+
 '<section class="mw-summary" id="mwSummary" hidden></section></main>')
WJS='''<script src="../js/mock-results.js?v=20261129-mint"></script><script src="../js/writing-ai.js?v=20261127-mock"></script><script>
(function(){
  const KEY="englisity-mock-01-writing", SECONDS=3600;
  const TASKS={task1:{task:1,id:"mock-01-task1",question:%s,data:%s},task2:{task:2,id:"mock-01-task2",question:%s,data:""}};
  window.EnglisityWriting={current:t=>TASKS[t]||null};
  const $=id=>document.getElementById(id);
  const words=t=>(String(t).trim().match(/[A-Za-z0-9’'-]+/g)||[]).length;
  let state={}; try{state=JSON.parse(localStorage.getItem(KEY)||"{}")||{}}catch(e){}
  if(!state.started){state.started=Date.now()}
  const save=()=>{try{localStorage.setItem(KEY,JSON.stringify(state))}catch(e){}};
  [1,2].forEach(n=>{const a=$("task"+n+"Draft");a.value=state["t"+n]||"";const up=()=>{const w=words(a.value);$("mwCount"+n).innerHTML="<b>"+w+"</b> words"+(w<(n===1?150:250)?" · at least "+(n===1?150:250)+" needed":" ✓");$("mwTab"+n).textContent=w+" w"};a.addEventListener("input",()=>{state["t"+n]=a.value;save();up()});up()});
  document.querySelectorAll(".mw-tab").forEach(b=>b.addEventListener("click",()=>{const n=b.dataset.task;document.querySelectorAll(".mw-tab").forEach(x=>x.classList.toggle("on",x===b));[1,2].forEach(k=>$("mwTask"+k).hidden=String(k)!==n);window.scrollTo({top:0,behavior:"smooth"})}));
  const tick=()=>{const left=Math.max(0,SECONDS-Math.floor((Date.now()-state.started)/1000));const t=$("mwTimer");t.textContent=String(Math.floor(left/60)).padStart(2,"0")+":"+String(left%%60).padStart(2,"0");t.classList.toggle("low",left<300);if(!left){t.textContent="Time is up";if(!state.finished)$("mwFinish").click();}};
  tick();setInterval(tick,1000);save();
  // No AI help during the exam: both tasks are marked only after Writing is finished.
  let ai={};try{ai=JSON.parse(localStorage.getItem(KEY+"-ai")||"{}")||{}}catch(e){}
  const saveAI=()=>{try{localStorage.setItem(KEY+"-ai",JSON.stringify(ai))}catch(x){}};
  document.addEventListener("englisity:writing-ai",e=>{ai["task"+e.detail.task]=e.detail.overall;saveAI();result()});
  let flowStarted=false;
  function result(){
    const h=$("mwBand");if(!h)return;
    const has=n=>typeof ai["task"+n]==="number";
    let band=null;
    if(has(1)&&has(2))band=window.EnglisityMock.roundBand((ai.task1+2*ai.task2)/3);
    window.EnglisityMock.save("mock-01","writing",{band:band,words1:words($("task1Draft").value),words2:words($("task2Draft").value)});
    h.textContent=band!==null?"Estimated Writing band: "+band.toFixed(1):"";
    $("mwHow").textContent=band!==null?"Task 2 counts twice as much as Task 1, like the real exam. This is an AI estimate, not an official score.":"";
  }
  function settled(){
    if(flowStarted)return;flowStarted=true;const m=$("mwMarking");if(m)m.remove();
    window.EnglisityMock.autoNext("mock-01-speaking.html?break=1","Your 10-minute break",60);
  }
  function mark(n){
    const wrap=document.querySelector('#mwSummary [data-ai-check="task'+n+'"]');
    if(!wrap||!window.EnglisityWritingAI)return Promise.resolve();
    wrap.dataset.shortOk="1";
    const btn=wrap.querySelector(".ai-check-btn");btn.hidden=true;
    return window.EnglisityWritingAI.check(wrap).then(()=>{if(typeof ai["task"+n]!=="number"){btn.hidden=false;btn.textContent="Try marking Task "+n+" again"}});
  }
  function showSummary(markNow){
    document.querySelectorAll(".mw-task,.mw-bar").forEach(e=>e.hidden=true);
    const w1=words($("task1Draft").value),w2=words($("task2Draft").value);
    const s=$("mwSummary");s.hidden=false;
    const part=(n,w,min)=>'<div class="mw-res"><h3>Task '+n+' · '+w+' words'+(w<min?' (under '+min+')':'')+'</h3><div class="ai-check" data-ai-manual data-ai-check="task'+n+'"><button class="small-button ai-check-btn" type="button" hidden>Mark Task '+n+'</button><div class="ai-result" hidden aria-live="polite"></div></div></div>';
    s.innerHTML='<h2>Writing finished</h2><p class="mw-band" id="mwBand"></p><p class="mw-how" id="mwHow"></p>'+(markNow?'<p class="ai-check-note" id="mwMarking">Your answers are being marked by the AI examiner now (about 30 seconds). Your answers are sent to an AI to be marked and are not saved by Englisity.</p>':'')+part(1,w1,150)+part(2,w2,250)+'<div class="mw-end"><a class="mw-next" href="mock-01-speaking.html?break=1">Next: 10-minute break, then Speaking →</a> <button class="mw-again" type="button" id="mwAgain">Write it again</button></div>';
    s.querySelectorAll(".ai-check-btn").forEach((b,i)=>b.addEventListener("click",()=>mark(i+1)));
    $("mwAgain").onclick=()=>{if(confirm("Delete your Writing answers and start the 60 minutes again?")){try{localStorage.removeItem(KEY);localStorage.removeItem(KEY+"-ai")}catch(e){}location.reload()}};
    window.scrollTo({top:0,behavior:"smooth"});
    result();
    if(markNow)Promise.all([mark(1),mark(2)]).then(settled,settled);
  }
  $("mwFinish").addEventListener("click",()=>{
    if(state.finished)return;
    state.finished=true;save();ai={};saveAI();
    showSummary(true);
  });
  if(state.finished){showSummary(false);[1,2].forEach(n=>{const wrap=document.querySelector('#mwSummary [data-ai-check="task'+n+'"]'),b=wrap.querySelector(".ai-check-btn");if(typeof ai["task"+n]==="number"){const r=wrap.querySelector(".ai-result");r.hidden=false;r.textContent="Marked: band "+ai["task"+n].toFixed(1)+" (full feedback was shown when you finished)."}else{b.hidden=false}})}
})();
</script>'''
import json
WJS=WJS%(json.dumps(T1Q+' '+T1I),json.dumps("Bar chart, % of young people. Will improve / get worse: Communication between people 54 / 46; Quality of food 49 / 51; Quality of water 40 / 60; Quality of air in cities 23 / 77; Health 42 / 58."),json.dumps(T2Q+' '+T2I))
page('pages/mock-01-writing.html','Full Mock Test 1 · Writing — Englisity','Full IELTS mock test 1, Writing section: Task 1 bar chart and Task 2 essay in 60 minutes, with free AI band estimates.',WCSS,wbody,WJS)

# ---------------- Speaking ----------------
spk={"back":"mock-tests.html","backLabel":"Full mock tests","doneLabel":"See my full mock result","doneKey":"englisity-mock-01-speaking-done",
 "part1":[{"topic":"Home","questions":["Do you live in a house or an apartment?","Which room is your favourite?","Is there anything you would like to change about your home?"]},
          {"topic":"Watches","questions":["Why do people wear expensive watches?","Have you ever received a watch as a gift?","Do you usually wear a watch?","Do you prefer traditional watches or smartwatches?","Would you buy an expensive watch in the future?"]}],
 "cue":"Describe a traditional product that is made in your country.","prompts":["what the product is","how and where it is made","who usually buys or uses it","and explain why this product is important to people in your country."],
 "part3":["What is the importance of traditional products?","What kinds of traditional products are there in your country?","Is it important to teach young people about traditional products?","How can traditional products be promoted internationally?","Do you think traditional products might disappear in the future?","How can traditional products contribute to a country's economy?","Do you think young people are interested in buying traditional products nowadays?"]}
BREAK=('<section class="mk-break" id="mkBreak" hidden><div class="lab">BREAK</div><div class="big" id="mkBreakTime">10:00</div><p>Rest, drink some water and get ready to speak. In the real exam, Speaking is often on a different day or after a break.</p><button type="button" class="mk-btn pri" id="mkBreakSkip">I’m ready — start Speaking</button></section>')
sbody=('<main class="container"><section class="page-hero">'+CRUMB('Speaking')+'<div class="eyebrow">FULL MOCK TEST 1 · SECTION 4 OF 4</div><h1>Speaking</h1><p>Parts 1, 2 and 3, about 11–14 minutes. Turn on “Record my answers” to get an AI band estimate at the end.</p></section>'
 +BREAK+'<section class="panel practice-screen" id="mockSection"></section></main>')
SJS=('<script>window.ENGLISITY_CUSTOM_MOCK='+json.dumps(spk,ensure_ascii=False)+';</script>'
 '<script src="../js/mock-results.js?v=20261129-mint"></script><script src="../js/speaking-ai.js?v=20261127-2"></script><script src="../js/speaking-mock.js?v=20261128-p1"></script>'
 '<script>(function(){const box=document.getElementById("mockSection");window.EnglisitySpeakingMock.init(box);window.EnglisitySpeakingMock.show(1);'
 'if(/[?&]break=1\\b/.test(location.search)){const br=document.getElementById("mkBreak"),tm=document.getElementById("mkBreakTime");box.hidden=true;br.hidden=false;let left=600;const end=()=>{clearInterval(t);br.hidden=true;box.hidden=false;history.replaceState(null,"",location.pathname);window.scrollTo(0,0)};const show=()=>{tm.textContent=String(Math.floor(left/60)).padStart(2,"0")+":"+String(left%60).padStart(2,"0")};show();const t=setInterval(()=>{left--;if(left<=0)end();else show()},1000);document.getElementById("mkBreakSkip").addEventListener("click",end)}'
 'const mark=()=>{const r=(window.EnglisityMock.get("mock-01").speaking)||{};if(!r.at)window.EnglisityMock.save("mock-01","speaking",{band:null})};'
 'new MutationObserver(()=>{if(box.querySelector(".mock-end"))mark()}).observe(box,{childList:true,subtree:true});'
 'document.addEventListener("englisity:speaking-ai",e=>{if(e.detail&&e.detail.mode==="mock")window.EnglisityMock.save("mock-01","speaking",{band:e.detail.overall})});})();</script>')
page('pages/mock-01-speaking.html','Full Mock Test 1 · Speaking — Englisity','Full IELTS mock test 1, Speaking section: Parts 1, 2 and 3 with an examiner voice and a free AI band estimate.','.mk-break{margin:22px 0 30px;padding:40px 24px;border:1px solid #e2e9e1;border-radius:22px;background:#fff;text-align:center}\n.mk-break .lab{font-size:.78rem;font-weight:800;letter-spacing:.14em;color:#5d6c64}\n.mk-break .big{margin:10px 0;font:800 clamp(3.4rem,10vw,5.5rem)/1 "Manrope","DM Sans",sans-serif;color:#1d3a31;font-variant-numeric:tabular-nums}\n.mk-break p{max-width:520px;margin:0 auto 18px;color:#5d6c64;line-height:1.6}\n.mk-btn{display:inline-flex;align-items:center;justify-content:center;min-height:46px;padding:0 22px;border-radius:999px;border:0;font-weight:800;cursor:pointer}.mk-btn.pri{background:#276c5c;color:#fff}\nhtml[data-theme="dark"] body .mk-break{background:#161616!important;border-color:#282828!important}\nhtml[data-theme="dark"] body .mk-break .big{color:#f1f1f1!important}html[data-theme="dark"] body .mk-break p,html[data-theme="dark"] body .mk-break .lab{color:#bcbcbc!important}\nhtml[data-theme="dark"] body .mk-btn.pri{background:#2f7550!important;color:#ffffff!important}\n',sbody,SJS)
print('pages ok')

# ---------------- Hub ----------------
HCSS=open('/home/claude/gen/mock_hub.css').read()+'''
.mk-grid{grid-template-columns:repeat(auto-fill,minmax(330px,1fr))!important}
.mk-empty{border-style:dashed;justify-content:center;align-items:center;text-align:center;color:var(--mut);min-height:200px}
.mk-score .big.none{color:var(--mut)}
.ft-next-section{display:inline-flex;align-items:center;min-height:44px;margin-top:12px;padding:0 20px;border-radius:999px;background:#276c5c;color:#fff!important;font-weight:800;text-decoration:none}
'''
hbody=('<main class="container mk"><section class="page-hero"><nav class="breadcrumb" aria-label="Breadcrumb"><a href="../index.html">Home</a><span class="crumb-sep" aria-hidden="true">›</span><span aria-current="page">Full mock tests</span></nav><div class="eyebrow">IELTS ACADEMIC · FULL MOCK TEST</div><h1>Full mock tests</h1><p>Listening, Reading, Writing and Speaking, like exam day. Marked instantly, with AI feedback for Writing and Speaking. Your progress is saved on this device.</p></section>'
 '<div class="mk-resume" id="mkResume" hidden><span class="i" aria-hidden="true">i</span><div><b id="mkResumeTitle"></b><small id="mkResumeText"></small></div><span class="sp"></span><button class="mk-btn ghost" type="button" id="mkClear">✕ Clear</button><a class="mk-btn pri" id="mkResumeGo" href="#">Resume →</a></div>'
 '<section class="mk-score" id="mkScore" hidden><div class="lab">ESTIMATED BAND</div><div class="big none" id="mkBig">—</div><div class="conf" id="mkConf"></div><div class="parts" id="mkParts"></div><p id="mkNote">Finish a section of a full mock test to see your estimated band.</p></section>'
 '<div class="mk-grid" id="mkGrid"></div></main>')
HJS='''<script src="../js/mock-results.js?v=20261129-mint"></script><script>
(function(){
  const TESTS=[{id:"mock-01",title:"Full Mock Test 1",isNew:true,links:{listening:"mock-01-listening.html",reading:"mock-01-reading.html",writing:"mock-01-writing.html",speaking:"mock-01-speaking.html"},counts:{listening:40,reading:40,writing:2,speaking:3}}];
  const M=window.EnglisityMock,S=M.SECTIONS,NAME={listening:"Listening",reading:"Reading",writing:"Writing",speaking:"Speaking"};
  const $=id=>document.getElementById(id);
  const esc=s=>String(s).replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
  function render(){
    const grid=$("mkGrid");grid.innerHTML="";
    let resume=null,latest=null;
    TESTS.forEach(t=>{
      const r=M.get(t.id),done=S.filter(s=>r[s]),next=S.find(s=>!r[s]),o=M.overall(t.id);
      if(done.length&&next&&!resume)resume={t,next,done};
      if(o&&(!latest||Math.max(...done.map(s=>r[s].at))>latest.at))latest={t,o,r,at:Math.max(...done.map(s=>r[s].at))};
      const card=document.createElement("article");card.className="mk-card";
      card.innerHTML='<div class="top"><h3>'+esc(t.title)+'</h3>'+(t.isNew?'<span class="new">NEW</span>':'')+'</div>'+
        '<div class="mk-tags"><span>Academic</span><span>About 2 h 45 min</span><span>AI marking</span></div>'+
        '<div class="mk-sections">'+S.map(s=>'<a href="'+t.links[s]+'" class="'+(r[s]?"done":"")+'" style="text-decoration:none"><div class="'+(r[s]?"done":"")+'"><b>'+(r[s]?(typeof r[s].band==="number"?r[s].band.toFixed(1):"✓"):t.counts[s])+'</b>'+NAME[s]+'</div></a>').join("")+'</div>'+
        '<div class="mk-stats"><div><small>Sections done</small><b>'+done.length+' of 4</b></div><div><small>'+(o&&o.count===4?"Your band":"Band so far")+'</small><b>'+(o?o.band.toFixed(1):"Not taken")+'</b>'+(o&&o.count<4?'<small>'+o.count+' of 4 marked</small>':'')+'</div></div>'+
        '<div class="acts">'+(done.length===4?'<a class="mk-btn pri" href="'+t.links.listening+'">Take it again</a>':'<a class="mk-btn pri" href="'+t.links[next]+'">'+(done.length?"Resume: "+NAME[next]:"Start test")+' →</a>')+'</div>';
      card.querySelectorAll(".mk-sections a").forEach(a=>a.setAttribute("aria-label","Open "+a.textContent.replace(/^[\\d.✓]+/,"")));
      grid.append(card);
    });
    const soon=document.createElement("article");soon.className="mk-card mk-empty";soon.innerHTML="<div><h3>Full Mock Test 2</h3><p>Coming soon</p></div>";grid.append(soon);
    $("mkResume").hidden=!resume;
    if(resume){$("mkResumeTitle").textContent=resume.t.title+" in progress";$("mkResumeText").textContent=resume.done.map(s=>NAME[s]+" done"+(typeof M.get(resume.t.id)[s].band==="number"?" ("+M.get(resume.t.id)[s].band.toFixed(1)+")":"")).join(" · ")+" · "+NAME[resume.next]+" next";$("mkResumeGo").href=resume.t.links[resume.next];$("mkClear").onclick=()=>{if(confirm("Clear your saved progress for "+resume.t.title+"?")){M.clear(resume.t.id);render()}}}
    if(latest){const o=latest.o,r=latest.r;$("mkScore").hidden=false;$("mkBig").classList.remove("none");
      $("mkBig").textContent=o.count===4?o.band.toFixed(1):Math.max(1,o.band-0.5).toFixed(1)+"–"+Math.min(9,o.band+0.5).toFixed(1);
      $("mkConf").textContent=o.count===4?"FULL TEST":o.count===3?"MEDIUM CONFIDENCE":"LOW CONFIDENCE";$("mkConf").style.color=o.count===4?"var(--g)":"";
      $("mkParts").innerHTML=S.map(s=>'<span>'+NAME[s]+' <b>'+(r[s]&&typeof r[s].band==="number"?r[s].band.toFixed(1):"—")+'</b></span>').join("");
      $("mkNote").textContent=o.count===4?"Your overall band from "+latest.t.title+", rounded like the real exam. AI marks for Writing and Speaking are estimates.":"Based on "+o.count+" of 4 sections of "+latest.t.title+". "+(o.done>o.count?"Use the AI check in Writing and Speaking to include them.":"Finish all four for a sharper estimate.");}
  }
  render();
})();
</script>'''
page('pages/mock-tests.html','Full IELTS Mock Tests — Englisity','Free full IELTS Academic mock tests on Englisity: Listening, Reading, Writing and Speaking with an estimated band score and AI feedback.',HCSS,hbody,HJS)
print('hub ok')
