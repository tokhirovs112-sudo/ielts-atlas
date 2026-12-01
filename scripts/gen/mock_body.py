T1Q=M['t1q']
T1I='Summarise the information by selecting and reporting the main features, and make comparisons where relevant.'
T2Q=M['t2q']
T2I='Give reasons for your answer and include any relevant examples from your own knowledge or experience.'
def task(n,mins,minw,q,instr,extra=''):
    return ('<section class="mw-task writing-editor" id="mwTask%d"%s><h2>Writing Task %d</h2><p class="mw-meta">Spend about %d minutes on this task. Write at least %d words.</p><div class="mw-q"><p>%s</p><p>%s</p></div>%s'
     '<label class="sr-only" for="task%dDraft">Your answer to Task %d</label><textarea id="task%dDraft" spellcheck="false" placeholder="Write your answer here…"></textarea><p class="mw-count" id="mwCount%d"><b>0</b> words</p>'
     '</section>')%(n,'' if n==1 else ' hidden',n,mins,minw,q,instr,extra,n,n,n,n)
chart=M['chart']
wbody=('<main class="container"><section class="page-hero">'+CRUMB('Writing')+'<div class="eyebrow">FULL MOCK TEST 1 · SECTION 3 OF 4</div><h1>Writing</h1><p>Two tasks in 60 minutes, like the real exam. Your writing is saved on this device as you type. When you finish, both tasks are marked by AI and you get your estimated band.</p></section>'
 '<div class="mw-bar"><div class="mw-tabs"><button class="mw-tab on" type="button" data-task="1">Task 1<small id="mwTab1">0 w</small></button><button class="mw-tab" type="button" data-task="2">Task 2<small id="mwTab2">0 w</small></button></div><span class="mw-sp"></span><span class="mw-timer" id="mwTimer" aria-live="off">60:00</span><button class="mw-finish" type="button" id="mwFinish">Finish writing</button></div>'
 +task(1,20,150,T1Q,T1I,chart)+task(2,40,250,T2Q,T2I)+
 '<section class="mw-summary" id="mwSummary" hidden></section></main>')
WJS='''<script src="../js/mock-results.js?v=20261129-mint"></script><script src="../js/ielts-write.js?v=20261129-1" defer></script><script src="../js/writing-ai.js?v=20261127-mock"></script><script>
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
WJS=WJS%(json.dumps(T1Q+' '+T1I),json.dumps(M['chartDesc']),json.dumps(T2Q+' '+T2I))
page('pages/mock-01-writing.html','Full Mock Test 1 · Writing — Englisity','Full IELTS mock test 1, Writing section: Task 1 bar chart and Task 2 essay in 60 minutes, with free AI band estimates.',WCSS,wbody,WJS)

# ---------------- Speaking ----------------
spk=dict(M['spk'])
BREAK=('<section class="mk-break" id="mkBreak" hidden><div class="lab">BREAK</div><div class="big" id="mkBreakTime">10:00</div><p>Rest, drink some water and get ready to speak. In the real exam, Speaking is often on a different day or after a break.</p><button type="button" class="mk-btn pri" id="mkBreakSkip">I’m ready — start Speaking</button></section>')
sbody=('<main class="container"><section class="page-hero">'+CRUMB('Speaking')+'<div class="eyebrow">FULL MOCK TEST 1 · SECTION 4 OF 4</div><h1>Speaking</h1><p>Parts 1, 2 and 3, about 11–14 minutes. Turn on “Record my answers” to get an AI band estimate at the end.</p></section>'
 +BREAK+'<section class="panel practice-screen" id="mockSection"></section></main>')
SJS=('<script>window.ENGLISITY_CUSTOM_MOCK='+json.dumps(spk,ensure_ascii=False)+';</script>'
 '<script src="../js/mock-results.js?v=20261129-mint"></script><script src="../js/speaking-ai.js?v=20261127-2"></script><script src="../js/speaking-mock.js?v=20261128-p1"></script>'
 '<script>(function(){const box=document.getElementById("mockSection");window.EnglisitySpeakingMock.init(box);window.EnglisitySpeakingMock.show('+str(spk.get("n",1))+');'
 'if(/[?&]break=1\\b/.test(location.search)){const br=document.getElementById("mkBreak"),tm=document.getElementById("mkBreakTime");box.hidden=true;br.hidden=false;let left=600;const end=()=>{clearInterval(t);br.hidden=true;box.hidden=false;history.replaceState(null,"",location.pathname);window.scrollTo(0,0)};const show=()=>{tm.textContent=String(Math.floor(left/60)).padStart(2,"0")+":"+String(left%60).padStart(2,"0")};show();const t=setInterval(()=>{left--;if(left<=0)end();else show()},1000);document.getElementById("mkBreakSkip").addEventListener("click",end)}'
 'const mark=()=>{const r=(window.EnglisityMock.get("mock-01").speaking)||{};if(!r.at)window.EnglisityMock.save("mock-01","speaking",{band:null})};'
 'new MutationObserver(()=>{if(box.querySelector(".mock-end"))mark()}).observe(box,{childList:true,subtree:true});'
 'document.addEventListener("englisity:speaking-ai",e=>{if(e.detail&&e.detail.mode==="mock")window.EnglisityMock.save("mock-01","speaking",{band:e.detail.overall})});})();</script>')
page('pages/mock-01-speaking.html','Full Mock Test 1 · Speaking — Englisity','Full IELTS mock test 1, Speaking section: Parts 1, 2 and 3 with an examiner voice and a free AI band estimate.','.mk-break{margin:22px 0 30px;padding:40px 24px;border:1px solid #e2e9e1;border-radius:22px;background:#fff;text-align:center}\n.mk-break .lab{font-size:.78rem;font-weight:800;letter-spacing:.14em;color:#5d6c64}\n.mk-break .big{margin:10px 0;font:800 clamp(3.4rem,10vw,5.5rem)/1 "Manrope","DM Sans",sans-serif;color:#1d3a31;font-variant-numeric:tabular-nums}\n.mk-break p{max-width:520px;margin:0 auto 18px;color:#5d6c64;line-height:1.6}\n.mk-btn{display:inline-flex;align-items:center;justify-content:center;min-height:46px;padding:0 22px;border-radius:999px;border:0;font-weight:800;cursor:pointer}.mk-btn.pri{background:#276c5c;color:#fff}\nhtml[data-theme="dark"] body .mk-break{background:#161616!important;border-color:#282828!important}\nhtml[data-theme="dark"] body .mk-break .big{color:#f1f1f1!important}html[data-theme="dark"] body .mk-break p,html[data-theme="dark"] body .mk-break .lab{color:#bcbcbc!important}\nhtml[data-theme="dark"] body .mk-btn.pri{background:#2f7550!important;color:#ffffff!important}\n',sbody,SJS)
