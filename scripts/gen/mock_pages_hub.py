print('pages ok')

# ---------------- Hub ----------------
HCSS=open('/home/claude/gen/mock_hub.css').read()+'''
.mk-grid{grid-template-columns:repeat(auto-fill,minmax(330px,1fr))!important}
.mk-empty{border-style:dashed;justify-content:center;align-items:center;text-align:center;color:var(--mut);min-height:200px}
.mk-score .big.none{color:var(--mut)}
.ft-next-section{display:inline-flex;align-items:center;min-height:44px;margin-top:12px;padding:0 20px;border-radius:999px;background:#276c5c;color:#fff!important;font-weight:800;text-decoration:none}
'''
hbody=('<main class="container mk"><section class="page-hero"><nav class="breadcrumb" aria-label="Breadcrumb"><a href="../index.html">Home</a><span class="crumb-sep" aria-hidden="true">›</span><span aria-current="page">Full mock tests</span></nav><div class="eyebrow">IELTS ACADEMIC · FULL MOCK TEST</div><h1>Full mock tests</h1><p>All four sections like exam day, with an estimated band. Like the real exam, you see your scores and answers after all four parts. AI marks Writing and Speaking.</p></section>'
 '<div class="mk-resume" id="mkResume" hidden><span class="i" aria-hidden="true">i</span><div><b id="mkResumeTitle"></b><small id="mkResumeText"></small></div><span class="sp"></span><button class="mk-btn ghost" type="button" id="mkClear">✕ Clear</button><a class="mk-btn pri" id="mkResumeGo" href="#">Resume →</a></div>'
 '<section class="mk-score" id="mkScore" hidden><div class="lab">ESTIMATED BAND</div><div class="big none" id="mkBig">—</div><div class="conf" id="mkConf"></div><div class="parts" id="mkParts"></div><p id="mkNote">Finish a section of a full mock test to see your estimated band.</p></section>'
 '<div class="mk-grid" id="mkGrid"></div></main>')
HJS='''<script src="../js/mock-results.js?v=20261129-mint"></script><script>
(function(){
  const TESTS=[{id:"mock-02",title:"Full Mock Test 2",isNew:true,links:{listening:"mock-02-listening.html",reading:"mock-02-reading.html",writing:"mock-02-writing.html",speaking:"mock-02-speaking.html"},counts:{listening:40,reading:40,writing:2,speaking:3}},{id:"mock-01",title:"Full Mock Test 1",isNew:false,links:{listening:"mock-01-listening.html",reading:"mock-01-reading.html",writing:"mock-01-writing.html",speaking:"mock-01-speaking.html"},counts:{listening:40,reading:40,writing:2,speaking:3}}];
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
    $("mkResume").hidden=!resume;
    if(resume){$("mkResumeTitle").textContent=resume.t.title+" in progress";$("mkResumeText").textContent=resume.done.map(s=>NAME[s]+" done"+(typeof M.get(resume.t.id)[s].band==="number"?" ("+M.get(resume.t.id)[s].band.toFixed(1)+")":"")).join(" · ")+" · "+NAME[resume.next]+" next";$("mkResumeGo").href=resume.t.links[resume.next];$("mkClear").onclick=()=>{if(confirm("Clear your saved progress for "+resume.t.title+"?")){M.clear(resume.t.id);render()}}}
    if(latest){const o=latest.o,r=latest.r;$("mkScore").hidden=false;$("mkBig").classList.remove("none");
      $("mkBig").textContent=o.count===4?o.band.toFixed(1):Math.max(0,o.band-0.5).toFixed(1)+"–"+Math.min(9,o.band+0.5).toFixed(1);
      $("mkConf").textContent=o.count===4?"FULL TEST":o.count===3?"MEDIUM CONFIDENCE":"LOW CONFIDENCE";$("mkConf").style.color=o.count===4?"var(--g)":"";
      $("mkParts").innerHTML=S.map(s=>'<span>'+NAME[s]+' <b>'+(r[s]&&typeof r[s].band==="number"?r[s].band.toFixed(1):"—")+'</b></span>').join("");
      $("mkNote").textContent=o.count===4?"Your overall band from "+latest.t.title+", rounded like the real exam. AI marks for Writing and Speaking are estimates.":"Based on "+o.count+" of 4 sections of "+latest.t.title+". "+(o.done>o.count?"Use the AI check in Writing and Speaking to include them.":"Finish all four for a sharper estimate.");}
  }
  render();
})();
</script>'''
page('pages/mock-tests.html','Full IELTS Mock Tests — Englisity','Free full IELTS Academic mock tests on Englisity: Listening, Reading, Writing and Speaking with an estimated band score and AI feedback.',HCSS,hbody,HJS)
print('hub ok')
