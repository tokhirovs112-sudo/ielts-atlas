import re
R='/home/claude/work/ielts-atlas/pages/'
s=open(R+'listening-test-03.html').read()
def rep(a,b,count=1):
    global s
    assert a in s,(a[:80]); s=s.replace(a,b,count)
rep("audio.addEventListener('ended',()=>{if(mode==='exam')$('status').textContent='Recording finished. You can now submit your answers.'});",
    "audio.addEventListener('ended',()=>{if(mode!=='exam')return;let left=120;const upd=()=>{$('status').textContent='Recording finished. You have '+Math.floor(left/60)+':'+String(left%60).padStart(2,'0')+' to check your answers; then they are submitted automatically.'};upd();const t=setInterval(()=>{left--;if(done){clearInterval(t);return}if(left<=0){clearInterval(t);$('submit').click()}else upd()},1000)});")
rep(" done=true;window.EnglisityProgress?.recordActivity?.();",
    " done=true;window.EnglisityProgress?.recordActivity?.();window.EnglisityMock&&window.EnglisityMock.save('mock-02','listening',{score:score,total:40,band:window.EnglisityMock.listeningBand(score)});window.EnglisityMock&&window.EnglisityMock.autoNext('mock-02-reading.html?start=exam','Reading');")
rep("results.innerHTML='<h2>Result: '+score+'/40</h2><p class=\"muted\">Raw score only; this is not an official IELTS band conversion. Open “Evidence” to see what the speaker said.</p><div class=\"grid\">'",
    "results.innerHTML='<h2>Result: '+score+'/40 · estimated band '+(window.EnglisityMock?window.EnglisityMock.listeningBand(score).toFixed(1):'')+'</h2><p class=\"muted\">Band from the usual Listening conversion table, as a guide only. Open “Evidence” to see what the speaker said.</p><p><a class=\"ft-next-section\" href=\"mock-02-reading.html?start=exam\">Next section: Reading →</a></p><div class=\"grid\">'")
s=re.sub(r"const STORE='[^']*';","const STORE='englisity-mock-02-listening';",s,count=1)
rep("window.location.href='listening.html'","window.location.href='mock-tests.html'")
rep('<script src="../js/listening-mini-player.js','<script src="../js/mock-results.js?v=20261129-mint"></script><script src="../js/listening-mini-player.js')
m=re.search(r'(<button type="button" class="mode-choice" id="practice">.*?</button>)(<button type="button" class="mode-choice" id="exam">.*?</button>)',s,re.S)
exam=m.group(2).replace('<strong>Exam mode</strong>','<strong>Exam mode <em class="mode-rec">Recommended for a mock test</em></strong>',1)
s=s[:m.start()]+exam+m.group(1)+s[m.end():]
rep('<h2>Choose how to practise</h2>','<h2>Start the Listening test</h2>')
s=s.replace('ENGLISITY · LISTENING MOCK 03','FULL MOCK TEST 2 · SECTION 1 OF 4').replace('IELTS Listening Mock Test 03','Full Mock Test 2 · Listening').replace('LISTENING MOCK TEST 03','FULL MOCK TEST 2 · LISTENING').replace('LISTENING MOCK 03 · RESULTS','FULL MOCK TEST 2 · LISTENING RESULTS')
s=re.sub(r'<title>[^<]*</title>','<title>Full Mock Test 2 · Listening — Englisity</title>',s,count=1)
s=s.replace('Free IELTS Listening Mock Test 03:','Free Full Mock Test 2 · Listening:')
s=s.replace('pages/listening-test-03.html','pages/mock-02-listening.html')
s=re.sub(r'(<meta property="og:title" content=")[^"]*','\\1Full Mock Test 2 · Listening — Englisity',s)
open(R+'mock-02-listening.html','w').write(s)
# fix mock 1 meta description (it still described Listening Mock 04)
m1=open(R+'mock-01-listening.html').read()
d='Free Full Mock Test 1 · Listening: patient details at a sports clinic, a plan of the Sports Super Centre, Just-in-Time production and the African clawed frog. 40 questions, 4 parts.'
m1=re.sub(r'Free Full Mock Test 1 · Listening: a town festival[^"]*',d,m1)
open(R+'mock-01-listening.html','w').write(m1)
print('listening ok', s.count('Mock 03'), s.count('MOCK 03'))
