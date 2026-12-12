"""Build pages/listening-test-02.html from the Mock 01 page's head/styles."""
import sys, re, json, html

repo = sys.argv[1]
src = open(f"{repo}/pages/listening-test-01.html", encoding="utf-8").read().split("\n")

AUDIO = ("https://pub-a5eb8600f0df44d3a4aff4d53751151f.r2.dev/Listening%20Real%20Exam%201/"
         "Authentic%20Listening%20Mock%20Test%20141%20%40shohrukhposts.mp3")
DESC = "Free IELTS Listening Mock Test 02: local walks, a station plan, workplace research and a modern composer. 40 questions, 4 parts."

# ---- head + styles (lines 1..391 of Mock 01: up to and including <body>) ----
head = "\n".join(src[:391])
head = head.replace("Listening Mock 01 | Englisity", "Listening Mock 02 | Englisity")
head = re.sub(r'(<meta name="description" content=")[^"]*', r"\g<1>" + DESC, head)
head = re.sub(r'(<meta property="og:description" content=")[^"]*', r"\g<1>" + DESC, head)
assert "Listening Mock 02" in head and "<body>" in head
header = "\n".join(src[391:394])  # topbar + <main class="wrap">
assert header.startswith('<header class="topbar">') and header.rstrip().endswith('<main class="wrap">')

E = html.escape

def text_q(n, before="", after="", label=True):
    return (f'<div class="q" id="question-{n}" data-n="{n}">'
            + (f'<label for="a{n}">{n}.</label> ' if label else "")
            + before + f'<input id="a{n}" autocomplete="off" aria-label="Answer {n}">' + after + "</div>")

def cell_q(n):
    return (f'<div class="q" id="question-{n}" data-n="{n}"><label class="inline-answer" for="a{n}">{n}</label>'
            f'<input id="a{n}" autocomplete="off" aria-label="Answer {n}"></div>')

def select_q(n, label, letters):
    opts = "".join(f'<option value="{l}">{l}</option>' for l in letters)
    return (f'<div class="q letter-question" id="question-{n}" data-n="{n}"><label for="a{n}">{n}. {E(label)}</label>'
            f'<select class="qcombobox" id="a{n}" aria-label="Choose answer for question {n}">'
            f'<option value="">Choose {letters[0]}–{letters[-1]}</option>{opts}</select></div>')

def mcq(n, question, options):
    rows = ""
    for i, (l, t) in enumerate(options):
        idattr = f'id="a{n}" ' if i == 0 else ""
        rows += (f'<label class="mcq-option"><input {idattr}type="radio" name="a{n}" value="{l}">'
                 f'<span><b>{l}</b> {E(t)}</span></label>')
    return (f'<div class="q mcq-question" id="question-{n}" data-n="{n}"><fieldset class="mcq-fieldset">'
            f'<legend><strong>{n}.</strong> {E(question)}</legend><div class="mcq-options">{rows}</div></fieldset></div>')

def pair(first, question, options):
    second = first + 1
    markers = "".join(f'<div class="q part-three-answer-marker" id="question-{n}" data-n="{n}"><strong>{n}.</strong></div>' for n in (first, second))
    boxes = "".join(
        f'<label class="part-three-checkbox-option"><input class="pair-choice-input" type="checkbox" data-pair="{first}" value="{l}"><span><b>{l}</b> {E(t)}</span></label>'
        for l, t in options)
    return (f'<h3>Questions {first} and {second}</h3><p><em>Choose <strong>TWO</strong> letters, A–E.</em></p>'
            f'<p><strong>{E(question)}</strong></p><div class="part-three-answer-markers">{markers}</div>'
            f'<div class="part-three-choice-box"><div class="part-three-checkbox-options">{boxes}</div>'
            f'<p class="part-three-help" id="pairStatus-{first}" aria-live="polite">0 of 2 selected.</p></div>')

# ---------------- Part 1 ----------------
p1 = (
    '<div class="question-content">'
    '<h3>Questions 1–6</h3><p><strong>Complete the table below.</strong></p>'
    '<p><em>Write <strong>ONE WORD AND/OR A NUMBER</strong> for each answer.</em></p>'
    '<h3>LOCAL WALKS</h3><div class="table-scroll"><table class="club-table"><thead><tr><th></th>'
    '<th>Village Walk</th><th>McGrady Falls Trail</th><th>Coal Mine Walk</th></tr></thead><tbody>'
    '<tr><th>Length</th><td>6 km</td><td>12 km</td><td>13.5 km</td></tr>'
    f'<tr><th>Level of difficulty</th><td>easy</td><td>{cell_q(1)}</td><td>easy</td></tr>'
    '<tr><th>Attractions</th>'
    f'<td>the {cell_q(2)} (centrally located)<br>a {cell_q(3)} with a good view</td>'
    f'<td>a {cell_q(4)} below the falls<br>lots of {cell_q(5)}</td>'
    f'<td>signs about the {cell_q(6)} of the mine</td></tr>'
    '</tbody></table></div>'
    '<h3>Questions 7–10</h3><p><strong>Complete the notes below.</strong></p>'
    '<p><em>Write <strong>ONE WORD AND/OR A NUMBER</strong> for each answer.</em></p>'
    '<h3>McGRADY FALLS TRAIL</h3><div class="notes-list">'
    + text_q(7, "Will be given a ", " with a ticket")
    + text_q(8, "Can buy a picnic from the ", " at the entrance")
    + text_q(9, "Direct bus: number ")
    + text_q(10, "Get off the bus at the ")
    + "</div></div>"
)

# ---------------- Part 2 ----------------
changes = [("A", "improve the road surface"), ("B", "add flowering plants"), ("C", "provide more bus stops"),
           ("D", "plant native trees"), ("E", "create new grassy areas"), ("F", "build a noise barrier"),
           ("G", "install traffic lights")]
p2 = (
    '<div class="question-content">'
    '<h3>Questions 11–15</h3><p><strong>Which change is proposed for each of the following problem areas?</strong></p>'
    '<p>Choose <strong>FIVE</strong> answers from the box and write the correct letter, <strong>A–G</strong>, next to Questions 11–15.</p>'
    '<div class="feature-options"><strong>Proposed changes</strong><div class="feature-option-grid">'
    + "".join(f"<span><b>{l}</b> {E(t)}</span>" for l, t in changes) + "</div></div>"
    '<div class="matching-list"><p class="muted"><strong>Problem areas</strong></p>'
    + "".join(select_q(11 + i, name, "ABCDEFG") for i, name in enumerate(
        ["Shared access paths", "Highway", "Housing estate", "Local roads", "Picnic area"]))
    + "</div>"
    '<h3>Questions 16–20</h3><p><strong>Label the map below.</strong></p>'
    '<p>Choose the correct letter, <strong>A–H</strong>, next to Questions 16–20.</p>'
    '<h3>RICHLANDS STATION</h3>'
    '<div class="campus-map-wrap"><img class="campus-map" src="../images/richlands-station-map.webp" width="800" height="1054" '
    'alt="Plan of Richlands Station: the platform and ticket offices in the centre, Progress Road at the top, Garden Road on the right, '
    'rail lines on the left, a pedestrian path and a cycle path, and locations labelled A to H."></div>'
    '<div class="matching-list">'
    + "".join(select_q(16 + i, name, "ABCDEFGH") for i, name in enumerate(
        ["Park ‘n’ ride car park", "Bus interchange", "Bicycle lockers", "Showers", "Lift"]))
    + "</div></div>"
)

# ---------------- Part 3 ----------------
p3 = (
    '<div class="question-content part-three-content">'
    '<h3>RESEARCH ON ABSENCE FROM WORK</h3>'
    '<h3>Questions 21–24</h3><p><em>Choose the correct letter, <strong>A, B or C</strong>.</em></p><div class="part-three-mcqs">'
    + mcq(21, "Laura chose Burcock Engineering for her research because",
          [("A", "she was contacted by the managing director."), ("B", "she knew several people who worked there."),
           ("C", "she had already done a work placement there.")])
    + mcq(22, "What does Laura agree to do regarding the central theme of her research?",
          [("A", "check it is relevant"), ("B", "broaden the focus"), ("C", "be more specific in her aims")])
    + mcq(23, "What does Laura expect to find from her research?",
          [("A", "Absence rates are related to the type of work done."), ("B", "A lot of worker absence is actually unnecessary."),
           ("C", "Employee absence rates are increasing.")])
    + mcq(24, "What employee information does the tutor think Laura will be able to obtain from company records?",
          [("A", "dates of birth"), ("B", "details of employment"), ("C", "individual records of absence")])
    + "</div>"
    + pair(25, "Which TWO recommendations does the tutor make about Laura’s questionnaire?",
           [("A", "Leave a space for contact details."), ("B", "Specify a completion date."),
            ("C", "Provide a mixture of question types."), ("D", "Keep the length to a minimum."),
            ("E", "Trial it on someone before finalising it.")])
    + pair(27, "Which TWO things will Laura explain in her covering letter to participants?",
           [("A", "when the questionnaire should be completed"), ("B", "the fact that participation in the survey is voluntary"),
            ("C", "how long the questionnaire is likely to take"), ("D", "the purpose of the survey"),
            ("E", "the benefits of participation in the survey")])
    + pair(29, "Which TWO activities does Laura already have definite dates for?",
           [("A", "completion of her finished assignment"), ("B", "questionnaire distribution"),
            ("C", "collection of completed questionnaires"), ("D", "the next meeting with her tutor"),
            ("E", "analysis of figures from the company’s database")])
    + "</div>"
)

# ---------------- Part 4 ----------------
def line(n, before, after=""):
    return (f'<div class="q part-four-line" id="question-{n}" data-n="{n}"><label for="a{n}"><strong>{n}.</strong> {before}</label>'
            f'<input id="a{n}" autocomplete="off" aria-label="Answer {n}" placeholder="Your answer">'
            + (f"<span>{after}</span>" if after else "") + "</div>")

def fact(t):
    return f'<p class="notes-fact">• {t}</p>'

p4 = (
    '<div class="question-content part-four-content">'
    '<h3>Questions 31–40</h3><p><strong>Complete the notes below.</strong></p>'
    '<p><em>Write <strong>ONE WORD ONLY</strong> for each answer.</em></p>'
    '<h3>THE MUSIC OF SALVATORE SCIARRINO</h3><div class="part-four-summary">'
    '<h4>Biographical details</h4>'
    + fact("He was born in Palermo in 1947.")
    + fact("He moved to Rome in 1969 and took a course in electronic music, which influenced his style as a composer.")
    + "<h4>Work</h4>"
    + fact("In the 1970s he composed a lot of music and taught until 1982.")
    + line(31, "As well as music, he has written many", ".")
    + line(32, "He has won many awards, including one in 2011 for", "in music.")
    + "<h4>Musical characteristics</h4>"
    + line(33, "Surprisingly, his music often features", "and very soft sounds.")
    + line(34, "His music uses unusual instrument techniques, e.g. violins often produce sounds which resemble those found in", ".")
    + line(35, "He is seen as a", "of music.")
    + line(36, "Sciarrino compares his music to a distant", ".")
    + "<h4>Concert piece</h4>"
    + fact("for piano, chorus and orchestra")
    + line(37, "finished in 1979 and written in memory of a", "")
    + fact("very difficult to play")
    + line(38, "starts with a noise that sounds like", ",")
    + line(39, "produced by two people moving large pieces of", "")
    + line(40, "although the music is unusual, it has a traditional", "")
    + "</div></div>"
)

parts = [p1, p2, p3, p4]
names = ["Section 1 · Questions 1–10", "Section 2 · Questions 11–20", "Section 3 · Questions 21–30", "Section 4 · Questions 31–40"]
sections = "".join(
    f'<section class="panel section-panel" id="section-{i+1}"{" hidden" if i else ""}><div class="section-heading"><h2>{names[i]}</h2></div>{p}</section>'
    for i, p in enumerate(parts))

body = f'''<section class="panel" id="modeScreen"><div class="eyebrow">ENGLISITY · LISTENING MOCK 02</div><h1>IELTS Listening Mock Test 02</h1><p class="muted">40 questions · 4 parts · approximately 30 minutes</p><p class="muted">Unofficial practice material. This is not an official IELTS test and is not endorsed by IELTS.</p><h2>Choose how to practise</h2><div class="mode-chooser"><button type="button" class="mode-choice" id="practice"><strong>Practice mode</strong><span>Replay and seek through the recording. Check your answers when you finish.</span></button><button type="button" class="mode-choice" id="exam"><strong>Exam mode</strong><span>One continuous play-through. No seeking backwards. Check answers after the recording.</span></button></div></section>
<div class="test-area" id="testArea" hidden>
<section class="panel audio-panel"><div class="test-meta"><div><div class="eyebrow">LISTENING MOCK TEST 02</div><h2 id="modeTitle">Practice mode</h2></div><button class="alt" id="quitTest" type="button">Exit test</button></div><p class="muted" id="status">Use headphones and adjust your volume before starting.</p><audio id="audio" class="audio" controls preload="metadata"><source src="{AUDIO}" type="audio/mpeg"></audio><p class="muted" id="restriction"></p></section>
<div class="review-layout" id="reviewLayout"><div id="groups">{sections}</div></div><div class="actions"><button class="alt" id="reset" type="button">Reset answers</button></div>
</div></main><div class="result-modal" id="resultModal" hidden><section class="result-dialog" role="dialog" aria-modal="true" aria-labelledby="resultModalTitle"><div class="result-dialog-head"><div><p class="result-eyebrow">LISTENING MOCK 02 · RESULTS</p><h2 id="resultModalTitle">Your result</h2></div><button type="button" class="result-close" id="closeResultModal" aria-label="Close results">×</button></div><div id="resultModalContent"></div></section></div><nav class="bottom-bar" id="bottomBar" hidden><div class="bottom-sections" id="sectionTabs"></div><div class="submit-area"><button id="submit" type="button">Submit answers</button><span class="answered-count" id="answeredCount">0/40 answered</span></div></nav>'''

key = {
    1: ["moderate"], 2: ["museum"], 3: ["park"], 4: ["pool"], 5: ["flowers"], 6: ["history"], 7: ["map"],
    8: ["cafe", "café"], 9: ["279"], 10: ["lake"],
    11: ["E"], 12: ["D"], 13: ["F"], 14: ["C"], 15: ["B"], 16: ["A"], 17: ["G"], 18: ["C"], 19: ["D"], 20: ["F"],
    21: ["A"], 22: ["B"], 23: ["A"], 24: ["B"],
    31: ["essays"], 32: ["originality"], 33: ["silence"], 34: ["nature"], 35: ["pioneer"], 36: ["volcano"],
    37: ["friend"], 38: ["thunder"], 39: ["metal"], 40: ["structure"],
}
pairs = {25: ["C", "E"], 27: ["C", "D"], 29: ["A", "D"]}
evidence = {
    1: "The Coal Mine Walk is mostly flat with very good paths, so it’s easy despite its length. (The McGrady Falls Trail is moderate.)",
    2: "…the museum. It tells you about the background to the region.",
    3: "…a park where you can rest and enjoy a fantastic view of the mountains.",
    4: "…a pool. It’s chilly at this time of year, but it’s a good way to cool off after the climb.",
    5: "If you like flowers, it’s a really good walk – you’ll see lots of them.",
    6: "…signs about the mine’s history.",
    7: "You’ll need a map because the walk isn’t guided, but they’ll give you one when you pay.",
    8: "…the cafe at the beginning of the trail.",
    9: "…number 279. It goes directly to the start of the trail.",
    10: "…the lake. The start of the walk is just beyond it.",
    11: "…create new grassy areas.",
    12: "…plant native trees to provide shade and make the area more attractive.",
    13: "…build a noise barrier.",
    14: "…provide more bus stops.",
    15: "…add flowering plants.",
    16: "The car park is marked A.",
    17: "…the bus interchange, shown as G.",
    18: "Eighty new bicycle lockers will be located in the bottom-left corner next to the bike path, at C.",
    19: "That location is D.",
    20: "…for disabled passengers. The lift is at F.",
    21: "…he then got in touch with me.",
    22: "…broaden the focus.",
    23: "…has something to do with the type of job the employee is doing.",
    24: "…details like the type of work and how long employees have been with the company.",
    25: "A mixture of question types will let you collect unexpected information as well.",
    26: "Give it to at least one person to check for problems and leave time for revisions.",
    27: "…explain what the questionnaire is for.",
    28: "…how long it will take.",
    29: "I have to finish the assignment by the second of June because I have a work placement after that.",
    30: "Our next meeting is two weeks from today.",
    31: "…essays on topics such as the philosophy behind his work and musical form.",
    32: "…recognised his musical originality.",
    33: "…silence. He also prefers extremely soft sounds.",
    34: "…sounds associated with nature.",
    35: "…a pioneer in creating new sounds.",
    36: "…a volcano viewed from afar: it builds slowly to an exciting climax.",
    37: "…a friend who died unexpectedly.",
    38: "…a sound similar to thunder.",
    39: "…vibrating sheets of metal.",
    40: "…a very conventional structure.",
}
assert len(evidence) == 40

script = r'''<script>
(()=>{
const STORE='englisity-listening-02';
const KEY=__KEY__;const PAIRS=__PAIRS__;const EVIDENCE=__EVIDENCE__;
const pairStart=n=>{for(const p in PAIRS){const s=+p;if(n===s||n===s+1)return s}return 0};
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
 boxes.forEach(b=>{b.disabled=n>=2&&!b.checked});
 const st=$('pairStatus-'+s);if(st)st.textContent=n+' of 2 selected'+(n===2?' — uncheck one to change your choices.':'.');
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
$('quitTest').onclick=()=>{if(!confirm('Your answers and unfinished work will be deleted if you exit this test. Do you want to leave?'))return;audio.pause();try{localStorage.removeItem(STORE)}catch(e){}window.location.href='listening.html'};
audio.addEventListener('play',()=>{if(mode==='exam'){audio.controls=false;$('status').textContent='Exam recording is playing. Playback controls are locked until it finishes.'}});
audio.addEventListener('timeupdate',()=>{lastTime=audio.currentTime});
audio.addEventListener('seeking',()=>{if(mode==='exam'&&Math.abs(audio.currentTime-lastTime)>1)audio.currentTime=lastTime});
audio.addEventListener('ended',()=>{if(mode==='exam')$('status').textContent='Recording finished. You can now submit your answers.'});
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
 let score=0;const rows=[];
 for(let n=1;n<=40;n++){
  const ok=isCorrect(n);if(ok)score++;
  const card=document.querySelector('[data-n="'+n+'"]');if(card){card.classList.remove('good','bad');card.classList.add(ok?'good':'bad')}
  const s=pairStart(n);const correct=s?PAIRS[s].join(', ')+' (either order)':KEY[n].join(' / ');
  rows.push('<div class="q '+(ok?'good':'bad')+'"><strong>Q'+n+' · '+(ok?'Correct':'Incorrect')+'</strong><br><span class="muted">Your answer: '+(esc(answerValue(n))||'Not answered')+'</span><br><span class="muted">Correct answer: '+esc(correct)+'</span><br><button type="button" class="review-transcript" data-view-question="'+n+'">View in test</button><details class="answer-evidence"><summary>🔍 Evidence</summary><p>'+esc(EVIDENCE[n])+'</p></details></div>');
 }
 done=true;window.EnglisityProgress?.recordActivity?.();
 results.innerHTML='<h2>Result: '+score+'/40</h2><p class="muted">Raw score only; this is not an official IELTS band conversion. Open “Evidence” to see what the speaker said.</p><div class="grid">'+rows.join('')+'</div>';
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
})();
</script><script src="../js/app.js"></script><script src="../js/features.js?v=20261212-counts"></script></body></html>'''
script = (script.replace("__KEY__", json.dumps(key, ensure_ascii=False))
                .replace("__PAIRS__", json.dumps(pairs))
                .replace("__EVIDENCE__", json.dumps(evidence, ensure_ascii=False)))

extra_css = '''<style>
.notes-fact{margin:6px 0;color:#3c4557;line-height:1.6}
.part-four-summary h4{margin:18px 0 6px;color:#404592;font-size:1rem}
.campus-map-wrap .campus-map{display:block;max-width:100%;height:auto;margin:0 auto}
.club-table td .q{display:inline-flex;vertical-align:middle;margin:2px 0}
html[data-theme="dark"] body .notes-fact{color:#e8e8e8!important}
html[data-theme="dark"] body .part-four-summary h4{color:#a5b4fc!important}
</style>'''
head = head.replace("</head>", extra_css + "</head>", 1)

out = head + "\n" + header + "\n" + body + "\n" + script + "\n"
open(f"{repo}/pages/listening-test-02.html", "w", encoding="utf-8").write(out)
print("written", len(out))
