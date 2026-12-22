// The Listening test engine (tests 2-5 and mock Listening), placed in the page by src/layouts/ListeningTest.astro.
// That file sets STORE, KEY, PAIRS, EVIDENCE and MOCK ("mock-01", or null for a single test) above this code.
const pairStart=n=>{for(const p in PAIRS){const s=+p;if(n>=s&&n<s+PAIRS[p].length)return s}return 0};
const $=id=>document.getElementById(id);
const audio=$('audio'),testArea=$('testArea'),modeScreen=$('modeScreen'),bottomBar=$('bottomBar'),sectionTabs=$('sectionTabs');
let mode='practice',done=false,lastTime=0,currentSection=0;
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const norm=s=>String(s??'').toLowerCase().normalize('NFKC').trim().replace(/[.,!?;:]/g,'').replace(/\s+/g,' ');
function pairSelected(s){return Array.from(document.querySelectorAll('.pair-choice-input[data-pair="'+s+'"]:checked')).map(i=>i.value).sort()}
function answerValue(n){
 const s=pairStart(n);if(s)return pairSelected(s)[n-s]||'';
 const el=$('a'+n);if(!el)return '';
 if(el.type==='radio'){const c=document.querySelector('input[name="a'+n+'"]:checked');return c?c.value:''}
 return el.value||'';
}
function setAnswerValue(n,v){
 if(!v)return;const s=pairStart(n);
 if(s){const box=document.querySelector('.pair-choice-input[data-pair="'+s+'"][value="'+v+'"]');if(box)box.checked=true;return}
 const el=$('a'+n);if(!el)return;
 if(el.type==='radio'){const c=document.querySelector('input[name="a'+n+'"][value="'+v+'"]');if(c)c.checked=true}else el.value=v;
}
function clearAll(){
 document.querySelectorAll('#groups input[type=text],#groups input:not([type]),#groups select').forEach(el=>el.value='');
 document.querySelectorAll('#groups input[type=radio],#groups input[type=checkbox]').forEach(el=>el.checked=false);
 Object.keys(PAIRS).forEach(s=>updatePair(+s));
}
function updatePair(s){
 const boxes=Array.from(document.querySelectorAll('.pair-choice-input[data-pair="'+s+'"]'));const n=boxes.filter(b=>b.checked).length;
 const max=(PAIRS[s]||[]).length||2;boxes.forEach(b=>{b.disabled=n>=max&&!b.checked});
 const st=$('pairStatus-'+s);if(st)st.textContent=n+' of '+max+' selected'+(n===max?' — uncheck one to change your choices.':'.');
}
function isCorrect(n){
 const s=pairStart(n);
 if(s){const v=answerValue(n);return !!v&&PAIRS[s].includes(v)}
 const v=norm(answerValue(n));return !!v&&(KEY[n]||[]).some(k=>norm(k)===v);
}
function answeredCount(){let c=0;for(let n=1;n<=40;n++)if(answerValue(n).trim())c++;$('answeredCount').textContent=c+'/40 answered'}
function save(){const d={};for(let n=1;n<=40;n++)d[n]=answerValue(n);try{localStorage.setItem(STORE,JSON.stringify(d))}catch(e){}}
function navButtons(i){const box=$('numbers-'+i);box.innerHTML='';if(i!==currentSection)return;for(let n=i*10+1;n<=i*10+10;n++){const b=document.createElement('button');b.type='button';b.textContent=n;b.setAttribute('aria-label','Go to question '+n);b.onclick=()=>$('question-'+n).scrollIntoView({behavior:'smooth',block:'center'});if(answerValue(n).trim())b.classList.add('answered');box.append(b)}}
function showSection(i){currentSection=Math.max(0,Math.min(3,i));document.querySelectorAll('.section-panel').forEach((el,k)=>el.hidden=k!==currentSection);sectionTabs.querySelectorAll('.section-tab').forEach((el,k)=>{el.classList.toggle('active',k===currentSection);navButtons(k)});window.scrollTo({top:0,behavior:'smooth'})}
['Section 1','Section 2','Section 3','Section 4'].forEach((label,g)=>{const item=document.createElement('div');item.className='section-item';const tab=document.createElement('button');tab.type='button';tab.className='section-tab';tab.textContent=label;tab.onclick=()=>showSection(g);const nums=document.createElement('div');nums.className='nav-numbers';nums.id='numbers-'+g;item.append(tab,nums);sectionTabs.append(item)});
const results=document.createElement('section');results.id='results';results.className='panel';$('resultModalContent').append(results);
function setMode(m){mode=m;done=false;audio.pause();audio.currentTime=0;lastTime=0;audio.controls=true;modeScreen.hidden=true;testArea.hidden=false;bottomBar.hidden=false;showSection(0);answeredCount();
 $('modeTitle').textContent=m==='practice'?'Practice mode':'Exam mode';
 $('restriction').textContent=m==='practice'?'You can replay and seek through the recording.':'The recording is limited to one play-through in this page. Do not pause or seek backwards during the test.';
 $('status').textContent=(m==='practice'?'Practice':'Exam')+' mode selected. Start the recording when ready.';
 results.classList.remove('show');document.querySelectorAll('.q').forEach(x=>x.classList.remove('good','bad'))}
$('practice').onclick=()=>setMode('practice');$('exam').onclick=()=>setMode('exam');
$('quitTest').onclick=()=>{if(!confirm('Your answers and unfinished work will be deleted if you exit this test. Do you want to leave?'))return;audio.pause();try{localStorage.removeItem(STORE)}catch(e){}window.location.href=MOCK?'mock-tests.html':'listening.html'};
audio.addEventListener('play',()=>{if(mode==='exam'){audio.controls=false;$('status').textContent='Exam recording is playing. Playback controls are locked until it finishes.'}});
audio.addEventListener('timeupdate',()=>{lastTime=audio.currentTime});
audio.addEventListener('seeking',()=>{if(mode==='exam'&&Math.abs(audio.currentTime-lastTime)>1)audio.currentTime=lastTime});
audio.addEventListener('ended',()=>{if(mode==='exam'&&!MOCK)$('status').textContent='Recording finished. You can now submit your answers.'});
audio.addEventListener('error',()=>{$('status').textContent='The recording could not be loaded. Check your connection and refresh the page.'},true);
try{const d=JSON.parse(localStorage.getItem(STORE)||'{}');Object.keys(d).forEach(n=>setAnswerValue(+n,d[n]))}catch(e){}
Object.keys(PAIRS).forEach(s=>updatePair(+s));
const changed=()=>{save();answeredCount();navButtons(currentSection)};
document.querySelectorAll('#groups input,#groups select').forEach(el=>{
 if(el.classList.contains('pair-choice-input'))el.addEventListener('change',()=>{updatePair(+el.dataset.pair);changed()});
 else el.addEventListener(el.tagName==='SELECT'||el.type==='radio'?'change':'input',changed);
});
$('submit').onclick=()=>{
 if(done){$('resultModal').hidden=false;document.body.style.overflow='hidden';return}
 // In a full mock test the marks stay hidden until all four parts are done (?review=1).
 const REVEAL=!!(MOCK&&window.EnglisityMock&&window.EnglisityMock.reviewing(MOCK));
 let score=0;const rows=[];
 for(let n=1;n<=40;n++){
  const ok=isCorrect(n);if(ok)score++;
  const card=document.querySelector('[data-n="'+n+'"]');if(card&&(!MOCK||REVEAL)){card.classList.remove('good','bad');card.classList.add(ok?'good':'bad')}
  const s=pairStart(n);const correct=s?PAIRS[s].join(', ')+(PAIRS[s].length>2?' (any order)':' (either order)'):KEY[n].join(' / ');
  rows.push('<div class="q '+(ok?'good':'bad')+'"><strong>Q'+n+' · '+(ok?'Correct':'Incorrect')+'</strong><br><span class="muted">Your answer: '+(esc(answerValue(n))||'Not answered')+'</span><br><span class="muted">Correct answer: '+esc(correct)+'</span><br><button type="button" class="review-transcript" data-view-question="'+n+'">View in test</button>'+(EVIDENCE[n]?'<details class="answer-evidence"><summary>🔍 Evidence</summary><p>'+esc(EVIDENCE[n])+'</p></details>':'')+'</div>');
 }
 done=true;
 if(MOCK&&!REVEAL){const snap={};for(let k=1;k<=40;k++)snap[k]=answerValue(k);window.EnglisityProgress?.recordActivity?.();window.EnglisityMock&&window.EnglisityMock.save(MOCK,'listening',{score:score,total:40,band:window.EnglisityMock.listeningBand(score),answers:snap});window.EnglisityMock&&window.EnglisityMock.autoNext(MOCK+'-reading.html?start=exam','Reading');
  $('resultModalTitle').textContent='Listening finished';document.querySelectorAll('.result-eyebrow').forEach(e=>e.textContent=e.textContent.replace(' RESULTS',''));results.innerHTML='<p><a class="ft-next-section" href="'+MOCK+'-reading.html?start=exam">Next section: Reading →</a></p>';
 }
 else if(MOCK)results.innerHTML='<h2>Result: '+score+'/40 · estimated band '+(window.EnglisityMock?window.EnglisityMock.listeningBand(score).toFixed(1):'')+'</h2><p class="muted">Band from the usual Listening conversion table, as a guide only. Open “Evidence” to see what the speaker said.</p><p><a class="ft-next-section" href="mock-tests.html">← Back to full mock tests</a></p><div class="grid">'+rows.join('')+'</div>';
 else{window.EnglisityProgress?.recordActivity?.();results.innerHTML='<h2>Result: '+score+'/40</h2><p class="muted">Raw score only; this is not an official IELTS band conversion. Open “Evidence” to see what the speaker said.</p><div class="grid">'+rows.join('')+'</div>';}
 results.classList.add('show');$('resultModal').hidden=false;document.body.style.overflow='hidden';
 results.querySelectorAll('[data-view-question]').forEach(b=>b.addEventListener('click',()=>{const n=+b.dataset.viewQuestion;$('resultModal').hidden=true;document.body.style.overflow='';showSection(Math.floor((n-1)/10));setTimeout(()=>{const t=$('question-'+n);if(t)t.scrollIntoView({behavior:'smooth',block:'center'})},350)}));
 save();
};
const closeModal=()=>{$('resultModal').hidden=true;document.body.style.overflow=''};
$('closeResultModal').onclick=closeModal;
$('resultModal').addEventListener('click',e=>{if(e.target.id==='resultModal')closeModal()});
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&!$('resultModal').hidden)closeModal()});
$('reset').onclick=()=>{if(!confirm('Clear all answers and restart?'))return;clearAll();try{localStorage.removeItem(STORE)}catch(e){}done=false;document.querySelectorAll('.q').forEach(x=>x.classList.remove('good','bad'));results.classList.remove('show');answeredCount();showSection(currentSection);audio.pause();audio.currentTime=0;lastTime=0};
answeredCount();
addEventListener('load',()=>{if(MOCK&&window.EnglisityMock&&window.EnglisityMock.reviewing(MOCK)){const saved=(window.EnglisityMock.get(MOCK).listening||{}).answers;if(saved){setMode('practice');Object.keys(saved).forEach(k=>setAnswerValue(+k,saved[k]));setTimeout(()=>$('submit').click(),50)}}});
