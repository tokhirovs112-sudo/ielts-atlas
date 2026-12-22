// Mock Writing: timer, saving and AI marking, placed in the page by src/layouts/MockWriting.astro.
// That file sets MOCK ("mock-01"), KEY, SECONDS and TASKS above this code.
  window.EnglisityWriting={current:t=>TASKS[t]||null};
  const $=id=>document.getElementById(id);
  const words=t=>(String(t).trim().match(/[A-Za-z0-9’'-]+/g)||[]).length;
  let state={}; try{state=JSON.parse(localStorage.getItem(KEY)||"{}")||{}}catch(e){}
  if(!state.started){state.started=Date.now()}
  const save=()=>{try{localStorage.setItem(KEY,JSON.stringify(state))}catch(e){}};
  [1,2].forEach(n=>{const a=$("task"+n+"Draft");a.value=state["t"+n]||"";const up=()=>{const w=words(a.value);$("mwCount"+n).innerHTML="<b>"+w+"</b> words"+(w<(n===1?150:250)?" · at least "+(n===1?150:250)+" needed":" ✓");$("mwTab"+n).textContent=w+" w"};a.addEventListener("input",()=>{state["t"+n]=a.value;save();up()});up()});
  document.querySelectorAll(".mw-tab").forEach(b=>b.addEventListener("click",()=>{const n=b.dataset.task;document.querySelectorAll(".mw-tab").forEach(x=>x.classList.toggle("on",x===b));[1,2].forEach(k=>$("mwTask"+k).hidden=String(k)!==n);window.scrollTo({top:0,behavior:"smooth"})}));
  const tick=()=>{const left=Math.max(0,SECONDS-Math.floor((Date.now()-state.started)/1000));const t=$("mwTimer");t.textContent=String(Math.floor(left/60)).padStart(2,"0")+":"+String(left%60).padStart(2,"0");t.classList.toggle("low",left<300);if(!left){t.textContent="Time is up";if(!state.finished)$("mwFinish").click();}};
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
    window.EnglisityMock.save(MOCK,"writing",{band:band,words1:words($("task1Draft").value),words2:words($("task2Draft").value)});
    h.textContent=band!==null?"Estimated Writing band: "+band.toFixed(1):"";
    $("mwHow").textContent=band!==null?"Task 2 counts twice as much as Task 1, like the real exam. This is an AI estimate, not an official score.":"";
  }
  function settled(){
    if(flowStarted)return;flowStarted=true;const m=$("mwMarking");if(m)m.remove();
    window.EnglisityMock.autoNext(MOCK+"-speaking.html?break=1","Your 10-minute break",60);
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
    s.innerHTML='<h2>Writing finished</h2><p class="mw-band" id="mwBand"></p><p class="mw-how" id="mwHow"></p>'+(markNow?'<p class="ai-check-note" id="mwMarking">Your answers are being marked by the AI examiner now (about 30 seconds). Your answers are sent to an AI to be marked and are not saved by Englisity.</p>':'')+part(1,w1,150)+part(2,w2,250)+'<div class="mw-end"><a class="mw-next" href="'+MOCK+'-speaking.html?break=1">Next: 10-minute break, then Speaking →</a> <button class="mw-again" type="button" id="mwAgain">Write it again</button></div>';
    s.querySelectorAll(".ai-check-btn").forEach((b,i)=>b.addEventListener("click",()=>mark(i+1)));
    $("mwAgain").onclick=()=>{if(confirm("Delete your Writing answers and start the 60 minutes again?")){try{localStorage.removeItem(KEY);localStorage.removeItem(KEY+"-ai")}catch(e){}location.reload()}};
    window.scrollTo({top:0,behavior:"smooth"});
    result();
    // Exam day: no results, no rewriting. The marks are saved for the end of the mock; the break starts after marking.
    if(markNow){s.classList.add("mw-offscreen");flowStarted=true;window.EnglisityMock.autoNext(MOCK+"-speaking.html?break=1","Your 10-minute break",10,{done:"Writing finished",wait:Promise.all([mark(1),mark(2)])});}
  }
  $("mwFinish").addEventListener("click",()=>{
    if(state.finished)return;
    state.finished=true;save();ai={};saveAI();
    showSummary(true);
  });
  if(state.finished){document.querySelectorAll(".mw-task,.mw-bar").forEach(e=>e.hidden=true);window.EnglisityMock.autoNext(MOCK+"-speaking.html?break=1","Your 10-minute break",10,{done:"Writing finished"});}
