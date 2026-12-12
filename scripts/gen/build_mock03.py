"""Build pages/listening-test-03.html from the Mock 01 page's head/styles."""
import sys, re, json, html

repo = sys.argv[1]
src = open(f"{repo}/pages/listening-test-01.html", encoding="utf-8").read().split("\n")

AUDIO = "../assets/audio/listening-mock-03.mp3"
DESC = "Free IELTS Listening Mock Test 03: moving to a new town, a local market, a presentation on lighthouses and the first factories. 40 questions, 4 parts."

# ---- head + styles (lines 1..391 of Mock 01: up to and including <body>) ----
head = "\n".join(src[:391])
head = head.replace("Listening Mock 01 | Englisity", "Listening Mock 03 | Englisity")
head = re.sub(r'(<meta name="description" content=")[^"]*', r"\g<1>" + DESC, head)
head = re.sub(r'(<meta property="og:description" content=")[^"]*', r"\g<1>" + DESC, head)
assert "Listening Mock 03" in head and "<body>" in head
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

def line(n, before, after=""):
    return (f'<div class="q part-four-line" id="question-{n}" data-n="{n}"><label for="a{n}"><strong>{n}.</strong> {before}</label>'
            f'<input id="a{n}" autocomplete="off" aria-label="Answer {n}" placeholder="Your answer">'
            + (f"<span>{after}</span>" if after else "") + "</div>")

def fact(t):
    return f'<p class="notes-fact">• {t}</p>'

# ---------------- Part 1 ----------------
p1 = (
    '<div class="question-content">'
    '<h3>Questions 1–10</h3><p><strong>Complete the notes below.</strong></p>'
    '<p><em>Write <strong>ONE WORD AND/OR A NUMBER</strong> for each answer.</em></p>'
    '<h3>Moving to Burnside</h3><div class="notes-list">'
    '<h4 class="notes-subhead">Accommodation</h4>'
    + fact("The cheapest area is in the west of the town")
    + text_q(1, "Best to rent a ")
    + text_q(2, "Some are available in a converted ")
    + text_q(3, "Address: ", " Road, Hillbrow")
    + text_q(4, "Bus routes number 23 and ", " go to town centre")
    + text_q(5, "Hillbrow has the only ", " in Burnside")
    + text_q(6, "Contact ", " Development")
    + '<h4 class="notes-subhead">Ways to meet people</h4>'
    + text_q(7, "Club called Burnside ")
    + text_q(8, "Singing practice every ", " evening")
    + fact("Singing group specialises in songs from musicals")
    + text_q(9, "Email Dawn Matthews at ")
    + text_q(10, "Contact club about ", " classes")
    + "</div></div>"
)

# ---------------- Part 2 ----------------
p2 = (
    '<div class="question-content part-three-content">'
    '<h3>Questions 11–16</h3><p><em>Choose the correct letter, <strong>A, B or C</strong>.</em></p><div class="part-three-mcqs">'
    + mcq(11, "How did Tracy first get involved in Mahana Market?",
          [("A", "She set up the website."), ("B", "She had a stall there."), ("C", "She made things to be sold there.")])
    + mcq(12, "Tracy became the market manager when",
          [("A", "the previous managers had an argument."), ("B", "the market was threatened with closure."), ("C", "the existing manager asked her to take the job.")])
    + mcq(13, "What new focus did Tracy give the market?",
          [("A", "locally produced crafts"), ("B", "fresh fruit and vegetables"), ("C", "a greater variety of products")])
    + mcq(14, "What does Tracy say about entertainment at the market?",
          [("A", "Anyone is welcome to provide entertainment."), ("B", "Entertainers need to be able to do a variety of things."), ("C", "Some entertainers have gone on to become famous.")])
    + mcq(15, "How did Tracy get the idea of setting up a second market?",
          [("A", "from members of the public"), ("B", "from traders at Mahana Market"), ("C", "from the local authorities")])
    + mcq(16, "What happens at the Kids' Market?",
          [("A", "Children make toys to be sold."), ("B", "Children sell their own possessions."), ("C", "Children raise money for the local school.")])
    + "</div>"
    + pair(17, "Which TWO things does Tracy find most difficult about her job?",
           [("A", "ensuring regulations are followed"), ("B", "the amount of administration involved"),
            ("C", "dealing with conflict between stallholders"), ("D", "the early start and long hours"),
            ("E", "introducing changes to existing systems")])
    + pair(19, "Which TWO pieces of advice does Tracy give people thinking of having a market stall?",
           [("A", "Try to vary your stock regularly."), ("B", "Don't be discouraged if you don't sell much at first."),
            ("C", "Make sure you choose the right type of market."), ("D", "Offer goods at low prices for the first few weeks."),
            ("E", "Take care with the presentation of objects on the stall.")])
    + "</div>"
)

# ---------------- Part 3 ----------------
changes = [("A", "add some information"), ("B", "make the information less vague"), ("C", "make the content more relevant"),
           ("D", "increase the visual element"), ("E", "reduce the amount of detail"), ("F", "reduce the amount of repetition"),
           ("G", "explain technical terms")]
p3 = (
    '<div class="question-content part-three-content">'
    '<h3>Questions 21–25</h3><p><strong>What changes will Tania and Andy make to each of the following sections of their presentation on lighthouses?</strong></p>'
    '<p>Choose <strong>FIVE</strong> answers from the box and write the correct letter, <strong>A–G</strong>, next to Questions 21–25.</p>'
    '<div class="feature-options"><strong>Changes</strong><div class="feature-option-grid">'
    + "".join(f"<span><b>{l}</b> {E(t)}</span>" for l, t in changes) + "</div></div>"
    '<div class="matching-list"><p class="muted"><strong>Sections</strong></p>'
    + "".join(select_q(21 + i, name, "ABCDEFG") for i, name in enumerate(
        ["Introduction", "History", "Construction", "Recent developments", "The future"]))
    + "</div>"
    '<h3>Questions 26–30</h3><p><em>Choose the correct letter, <strong>A, B or C</strong>.</em></p><div class="part-three-mcqs">'
    + mcq(26, "Tania says that one reason why sailors have always liked lighthouses is that",
          [("A", "they find the powerful lights reassuring."), ("B", "they are likely to be familiar with some lighthouses."), ("C", "they do not require special equipment.")])
    + mcq(27, "What was the main function of ancient lighthouses?",
          [("A", "to show the entrance to a port"), ("B", "to warn about rocks and other dangers"), ("C", "to enable sailors to navigate far from land")])
    + mcq(28, "No new lighthouses were constructed for several centuries before about 1100 because",
          [("A", "traditional construction methods were forgotten."), ("B", "there was less trade than previously."), ("C", "beacons were used instead of lighthouses.")])
    + mcq(29, "What do Andy and Tania particularly admire about the third Eddystone lighthouse?",
          [("A", "the materials"), ("B", "the shape"), ("C", "the height")])
    + mcq(30, "They decide to talk about decommissioned lighthouses that have been",
          [("A", "converted into holiday homes."), ("B", "abandoned."), ("C", "turned into museums.")])
    + "</div></div>"
)

# ---------------- Part 4 ----------------
p4 = (
    '<div class="question-content part-four-content">'
    '<h3>Questions 31–40</h3><p><strong>Complete the notes below.</strong></p>'
    '<p><em>Write <strong>NO MORE THAN TWO WORDS</strong> for each answer.</em></p>'
    '<h3>THE FIRST FACTORIES</h3><div class="part-four-summary">'
    '<h4>Pre-industrial revolution</h4>'
    + line(31, "Most people worked in the", "sector")
    + line(32, "", "were the major disadvantage for workers involved in the ‘putting out’ system")
    + "<h4>Early factories</h4>"
    + line(33, "New types of machines meant that the", "of manufacturing became necessary")
    + line(34, "Workers were expected to obey orders about working and", "")
    + fact("Factories could be built when a new type of cast iron became available for structural use")
    + line(35, "Daylight wasn’t necessary for factory workers because of the use of lamps fuelled by", "")
    + line(36, "1721, probably the earliest factory: made", "")
    + line(37, "Energy source for this factory was", "")
    + line(38, "Major change in methods of production: in the", "sector")
    + fact("Women living in dormitories had to follow many rules")
    + line(39, "Most factory workers lived in slums where there was a serious risk of", "")
    + line(40, "The goal of factory owners was usually to", "workers")
    + "</div></div>"
)


parts = [p1, p2, p3, p4]
names = ["Section 1 · Questions 1–10", "Section 2 · Questions 11–20", "Section 3 · Questions 21–30", "Section 4 · Questions 31–40"]
sections = "".join(
    f'<section class="panel section-panel" id="section-{i+1}"{" hidden" if i else ""}><div class="section-heading"><h2>{names[i]}</h2></div>{p}</section>'
    for i, p in enumerate(parts))

body = f'''<section class="panel" id="modeScreen"><div class="eyebrow">ENGLISITY · LISTENING MOCK 03</div><h1>IELTS Listening Mock Test 03</h1><p class="muted">40 questions · 4 parts · approximately 30 minutes</p><p class="muted">Unofficial practice material. This is not an official IELTS test and is not endorsed by IELTS.</p><h2>Choose how to practise</h2><div class="mode-chooser"><button type="button" class="mode-choice" id="practice"><strong>Practice mode</strong><span>Replay and seek through the recording. Check your answers when you finish.</span></button><button type="button" class="mode-choice" id="exam"><strong>Exam mode</strong><span>One continuous play-through. No seeking backwards. Check answers after the recording.</span></button></div></section>
<div class="test-area" id="testArea" hidden>
<section class="panel audio-panel"><div class="test-meta"><div><div class="eyebrow">LISTENING MOCK TEST 03</div><h2 id="modeTitle">Practice mode</h2></div><button class="alt" id="quitTest" type="button">Exit test</button></div><p class="muted" id="status">Use headphones and adjust your volume before starting.</p><audio id="audio" class="audio" controls preload="metadata"><source src="{AUDIO}" type="audio/mpeg"></audio><p class="muted" id="restriction"></p></section>
<div class="review-layout" id="reviewLayout"><div id="groups">{sections}</div></div><div class="actions"><button class="alt" id="reset" type="button">Reset answers</button></div>
</div></main><div class="result-modal" id="resultModal" hidden><section class="result-dialog" role="dialog" aria-modal="true" aria-labelledby="resultModalTitle"><div class="result-dialog-head"><div><p class="result-eyebrow">LISTENING MOCK 03 · RESULTS</p><h2 id="resultModalTitle">Your result</h2></div><button type="button" class="result-close" id="closeResultModal" aria-label="Close results">×</button></div><div id="resultModalContent"></div></section></div><nav class="bottom-bar" id="bottomBar" hidden><div class="bottom-sections" id="sectionTabs"></div><div class="submit-area"><button id="submit" type="button">Submit answers</button><span class="answered-count" id="answeredCount">0/40 answered</span></div></nav>'''

key = {
    1: ["studio"], 2: ["factory"], 3: ["valley"], 4: ["79"], 5: ["cinema"], 6: ["kohlans"], 7: ["friends"],
    8: ["thursday"], 9: ["info@burnsidesingers.co.uk"], 10: ["pottery"],
    11: ["C"], 12: ["B"], 13: ["A"], 14: ["A"], 15: ["B"], 16: ["B"],
    21: ["E"], 22: ["A"], 23: ["G"], 24: ["F"], 25: ["B"],
    26: ["C"], 27: ["A"], 28: ["B"], 29: ["B"], 30: ["A"],
    31: ["agriculture", "agricultural"], 32: ["low wages"], 33: ["centralization", "centralisation"],
    34: ["timekeeping", "time keeping", "time-keeping"], 35: ["gas"], 36: ["silk"], 37: ["water", "water power"],
    38: ["textile", "textiles"], 39: ["disease", "diseases"], 40: ["replace"],
}
pairs = {17: ["A", "D"], 19: ["B", "E"]}
evidence = {
    1: "Yes, you can find some fairly cheap ones.",
    2: "But there’s a factory that’s just been converted.",
    5: "There’s also a cinema. There’s just that one in Burnside.",
    7: "There’s Burnside Friends.",
    8: "A singing group rehearses once a week on Thursday at 7:30.",
    9: "You can email her at info@burnsidesingers.co.uk.",
    10: "I’ve also been thinking about taking up pottery.",
    11: "A friend of mine who had a stall at the market offered to display some of them.",
    12: "It was looking as if it might have to close down.",
    14: "We’re open to all individuals and groups who want to showcase their talent.",
    15: "People who had stalls at the market were actually based in the north of the city and they said they thought there’d be plenty of customers.",
    16: "The children bring along their old toys and books and even clothes they’ve grown out of, and they sell them to the public.",
    17: "I do get fed up with having to make sure all the stallholders keep to the rules that the council impose on us.",
    18: "I need to be there in very good time in the morning, even before the stallholders, and I don’t get home until late.",
    19: "You might find things don’t sell all that quickly at the beginning, but it’s important not to give up.",
    20: "Make sure your display stands out.",
    21: "I think there’s just too much information in it.",
    22: "There’s nothing about some important periods.",
    23: "We need to say what those words mean.",
    24: "We seem to be making the same few comments over and over again.",
    25: "We need to express them more clearly.",
    26: "With more sophisticated navigation systems, there’s always the risk that they’ll break down.",
    27: "In ancient times they were more like arrows, guiding ships into a harbour.",
    28: "Didn’t commerce decline after the collapse of the Roman Empire? So there wasn’t much of a need for any warnings.",
    29: "It was larger at the base than at the top and it curved upwards.",
    30: "Yes, or holiday homes. That’s quite a fun idea. Shall we mention it?",
    31: "The sector that employed the largest number of people was agriculture.",
    32: "Probably the worst feature of ‘putting out’ is low wages.",
    33: "Newly invented machinery made centralization necessary, so factories were constructed where large-scale operations were possible.",
    34: "…required discipline in working practices and in timekeeping.",
    35: "This was because gas lamps had become available.",
    36: "This was a silk mill in the English Midlands.",
    37: "…operated by water power.",
    38: "The change between the earlier modes of working and the factory system was most radical in the textile sector.",
    39: "…high levels of disease that they had to endure.",
    40: "…ultimately to replace employees entirely with machines.",
}

assert all(n in key or any(n in (p, p + 1) for p in pairs) for n in range(1, 41))

script = r'''<script>
(()=>{
const STORE='englisity-listening-03';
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
  rows.push('<div class="q '+(ok?'good':'bad')+'"><strong>Q'+n+' · '+(ok?'Correct':'Incorrect')+'</strong><br><span class="muted">Your answer: '+(esc(answerValue(n))||'Not answered')+'</span><br><span class="muted">Correct answer: '+esc(correct)+'</span><br><button type="button" class="review-transcript" data-view-question="'+n+'">View in test</button>'+(EVIDENCE[n]?'<details class="answer-evidence"><summary>🔍 Evidence</summary><p>'+esc(EVIDENCE[n])+'</p></details>':'')+'</div>');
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
</script><script src="../js/listening-mini-player.js?v=20261211-brand"></script><script src="../js/app.js?v=20261211-brand"></script><script src="../js/features.js?v=20261212-counts"></script></body></html>'''
script = (script.replace("__KEY__", json.dumps(key, ensure_ascii=False))
                .replace("__PAIRS__", json.dumps(pairs))
                .replace("__EVIDENCE__", json.dumps(evidence, ensure_ascii=False)))

extra_css = '''<style>
.notes-fact{margin:6px 0;color:#3c4557;line-height:1.6}
.notes-subhead{margin:16px 0 6px;color:#404592;font-size:1rem}
.part-four-summary h4{margin:18px 0 6px;color:#404592;font-size:1rem}
.campus-map-wrap .campus-map{display:block;max-width:100%;height:auto;margin:0 auto}
.club-table td .q{display:inline-flex;vertical-align:middle;margin:2px 0}
html[data-theme="dark"] body .notes-fact{color:#e8e8e8!important}
html[data-theme="dark"] body .part-four-summary h4{color:#a5b4fc!important}
</style>'''
head = head.replace("</head>", extra_css + '<style id="choose-letters-list">\n/* "Choose TWO/THREE letters" questions: a simple vertical list, like the real test. */\n.part-three-choice-box{background:transparent!important;border:0!important;padding:4px 0 0!important;box-shadow:none!important}\n.part-three-checkbox-options{display:flex!important;flex-direction:column!important;gap:2px!important}\n.part-three-checkbox-option{display:flex!important;align-items:center!important;gap:12px!important;min-height:44px;padding:8px 6px!important;border:0!important;border-radius:8px!important;background:transparent!important;box-shadow:none!important;font-size:1rem!important;line-height:1.45;cursor:pointer}\n.part-three-checkbox-option:hover{background:#f4f6fa!important}\n.part-three-checkbox-option input{flex:none;width:18px!important;height:18px!important;margin:0!important;accent-color:#4a4eb1;cursor:pointer}\n.part-three-checkbox-option span{display:flex;gap:12px;align-items:baseline}\n.part-three-checkbox-option b{min-width:14px;color:#252b37}\n.part-three-checkbox-option:has(input:disabled){opacity:.55;cursor:not-allowed}\n.part-three-checkbox-option:has(input:checked){background:#edf1f9!important}\nhtml[data-theme="dark"] .part-three-checkbox-option:hover{background:#242424!important}\nhtml[data-theme="dark"] .part-three-checkbox-option:has(input:checked){background:#2b2b2b!important}\nhtml[data-theme="dark"] .part-three-checkbox-option b{color:#ececec}\n</style>' + "</head>", 1)

out = head + "\n" + header + "\n" + body + "\n" + script + "\n"
open(f"{repo}/pages/listening-test-03.html", "w", encoding="utf-8").write(out)
print("written", len(out))
