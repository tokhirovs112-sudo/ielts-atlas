import json,re,html
R='/home/claude/work/ielts-atlas/'
src=open(R+'pages/listening-test-04.html').read()
E=lambda s: html.escape(s,quote=True)
def gap(n): return '<div class="q" id="question-%d" data-n="%d"><label class="inline-answer" for="a%d">%d</label><input id="a%d" autocomplete="off" aria-label="Answer %d"></div>'%(n,n,n,n,n,n)
def line(n,before,after=''): return '<div class="q part-four-line" id="question-%d" data-n="%d"><label for="a%d"><strong>%d.</strong> %s</label><input id="a%d" autocomplete="off" aria-label="Answer %d" placeholder="Your answer">%s</div>'%(n,n,n,n,E(before),n,n,('<span>%s</span>'%E(after)) if after else '')
def mcq(n,q,opts):
    o=''.join('<label class="mcq-option"><input %stype="radio" name="a%d" value="%s"><span><b>%s</b> %s</span></label>'%(('id="a%d" '%n) if i==0 else '',n,l,l,E(t)) for i,(l,t) in enumerate(opts))
    return '<div class="q mcq-question" id="question-%d" data-n="%d"><fieldset class="mcq-fieldset"><legend><strong>%d.</strong> %s</legend><div class="mcq-options">%s</div></fieldset></div>'%(n,n,n,E(q),o)
def drop(n,label,letters):
    o='<option value="">Choose %s–%s</option>'%(letters[0],letters[-1])+''.join('<option value="%s">%s</option>'%(l,l) for l in letters)
    return '<div class="q letter-question" id="question-%d" data-n="%d"><label for="a%d">%d. %s</label><select class="qcombobox" id="a%d" aria-label="Choose answer for question %d">%s</select></div>'%(n,n,n,n,E(label),n,n,o)
def box(title,items): return '<div class="choice-box"><p><strong>%s</strong></p><ul class="box-list">%s</ul></div>'%(E(title),''.join('<li><b>%s</b> %s</li>'%(l,E(t)) for l,t in items))
def sec(i,rng,inner,cls=''):
    return '<section class="panel section-panel" id="section-%d"%s><div class="section-heading"><h2>Section %d · Questions %s</h2></div><div class="question-content %s">%s</div></section>'%(i,'' if i==1 else ' hidden',i,rng,cls,inner)
fact=lambda t:'<p class="notes-fact">• %s</p>'%E(t)
sub=lambda t:'<h4 class="notes-subhead">%s</h4>'%E(t)
s1=('<h3>Questions 1–10</h3><p><strong>Complete the notes below.</strong></p><p><em>Write <strong>NO MORE THAN TWO WORDS AND/OR A NUMBER</strong> for each answer.</em></p><h3>PATIENT DETAILS</h3><div class="part-four-summary">'
 +sub('Personal information')+'<p class="notes-fact"><em>Example:</em> Name: Julie Anne <u><b>Garcia</b></u></p>'
 +line(1,'Contact phone:')+line(2,'Date of birth:',', 1992')+line(3,'Occupation: works as a')+line(4,'Insurance company:','Life Insurance')
 +sub('Details of the problem')+line(5,'Type of problem: pain in her left')+line(6,'When it began:','ago')+fact('Action already taken: has taken painkillers and applied ice')
 +sub('Other information')+line(7,'Sports played: belongs to a','club')+line(8,'Goes','regularly')+line(9,'Medical history: injured her','last year; no allergies')+line(10,'No regular medication apart from')+'</div>')
plan='<figure class="listening-plan"><img src="../images/mock/mock-01-sports-centre.webp" alt="Plan of the Sports Super Centre: reception at the bottom, a corridor leading up to a turnstile and the Aquatic Centre with a 50m outdoor pool and a 20m indoor pool; rooms A to I and a creche on either side of the corridor; J outside next to the creche; car park at the bottom left." width="1170" height="1270" fetchpriority="high"></figure>'
L='ABCDEFGHIJ'
s2=('<h3>Questions 11–17</h3><p><strong>Label the plan below.</strong></p><p><em>Write the correct letter, <strong>A–J</strong>, next to Questions 11–17.</em></p><h3>SPORTS SUPER CENTRE</h3>'+plan+'<div class="letter-questions">'
 +''.join(drop(n,t,L) for n,t in [(11,'Access Office'),(12,'Sports Medicine Clinic'),(13,'Bike racks'),(14,'Café'),(15,'Conference Room'),(16,'Men’s Locker Room'),(17,'Pool shop')])+'</div>'
 +'<h3>Question 18</h3><p><em>Choose the correct letter, <strong>A, B or C</strong>.</em></p><div class="part-three-mcqs">'+mcq(18,'The sports centre is open on public holidays from',[('A','7 am to 5 pm'),('B','5 am to 7 pm'),('C','5 am to 9 pm')])+'</div>'
 +'<h3>Questions 19 and 20</h3><p><em>Choose <strong>TWO</strong> letters, <strong>A–E</strong>.</em></p><p><strong>Which TWO services are covered by the membership fee?</strong></p><div class="part-three-answer-markers"><div class="q part-three-answer-marker" id="question-19" data-n="19"><strong>19.</strong></div><div class="q part-three-answer-marker" id="question-20" data-n="20"><strong>20.</strong></div></div><div class="part-three-choice-box"><div class="part-three-checkbox-options">'
 +''.join('<label class="part-three-checkbox-option"><input class="pair-choice-input" type="checkbox" data-pair="19" value="%s"><span><b>%s</b> %s</span></label>'%(l,l,t) for l,t in [('A','Personal training'),('B','Swim squads'),('C','Childminding'),('D','Programme design'),('E','Tennis lessons')])
 +'</div><p class="pair-status" id="pairStatus-19" aria-live="polite"></p></div>')
crit=[('A','Too informal'),('B','Too irregular'),('C','Too predictable'),('D','Too sudden'),('E','Too technical'),('F','Too unenthusiastic'),('G','Too loosely related'),('H','Too vague')]
s3=('<h3>Questions 21–24</h3><p><em>Choose the correct letter, <strong>A, B or C</strong>.</em></p><h3>THE JUST IN TIME SUPPLY SYSTEM (JIT)</h3><div class="part-three-mcqs">'
 +mcq(21,'Ron suggests that in his presentation he should have',[('A','given credit to the originators of the JIT idea.'),('B','discussed why the Japanese adopted the JIT idea.'),('C','explained how supermarkets used the JIT idea.')])
 +mcq(22,'The tutor says that in his presentation Ron omitted',[('A','a description of classic business theory.'),('B','an introductory definition of JIT.'),('C','a statement of the aims of JIT.')])
 +mcq(23,'Ron says that he found his information on standardising parts from',[('A','a website.'),('B','journal articles.'),('C','a textbook.')])
 +mcq(24,'The tutor suggests that in the service sector, JIT is',[('A','difficult to apply because of the absence of countable things.'),('B','regarded by most members of staff as unfashionable.'),('C','unlikely to be accepted by important clients.')])+'</div>'
 +'<h3>Questions 25–30</h3><p><strong>What criticism is made of each of the following technical aspects of Ron’s presentation?</strong></p><p><em>Choose <strong>SIX</strong> answers from the box and write the correct letter, <strong>A–H</strong>, next to Questions 25–30.</em></p>'+box('Criticisms',crit)
 +'<p><strong>Technical aspects of presentation</strong></p><div class="letter-questions">'+''.join(drop(n,t,'ABCDEFGH') for n,t in [(25,'speed of delivery'),(26,'purpose'),(27,'transitions'),(28,'visuals'),(29,'vocabulary'),(30,'body language')])+'</div>')
s4=('<h3>Questions 31–40</h3><p><strong>Complete the notes below.</strong></p><p><em>Write <strong>ONE WORD ONLY</strong> for each answer.</em></p><h3>AFRICAN CLAWED FROG (<em>XENOPUS LAEVIS</em>)</h3><div class="part-four-summary">'
 +sub('Description')+fact('They have no tongue or external ears.')+line(31,'Their skin is')+line(32,'The mucus on their skin is for')+line(33,'Male frogs are','the size of female frogs.')
 +sub('Habitats')+line(34,'They prefer','water.')+fact('They live in oases or glacier-covered lakes.')+line(35,'They live in conditions with a high level of')+line(36,'In conditions of drought, they can survive in','for a long period of time.')
 +sub('Diet')+line(37,'They use the sense of','to capture food.')+fact('They use their claws to tear apart large food.')+line(38,'They use their front feet and a unique','system when feeding.')
 +sub('Other information')+line(39,'People in some states of the USA regard them as a')+line(40,'The mucus on their skin has','properties.')+'</div>')
groups='<div id="groups">'+sec(1,'1–10',s1,'part-four-content')+sec(2,'11–20',s2,'part-three-content')+sec(3,'21–30',s3,'part-three-content')+sec(4,'31–40',s4,'part-four-content')+'</div>'
# answers + evidence from the owner's key
ev={}; key={}
txt=open(R+'content-staging/mock-01/listening/answers-evidence.txt').read()
for m in re.finditer(r'Question (\d+)\nNot answered\nCorrect: (.+)\nView in test → 🔍 Evidence\n(.+)',txt):
    n=m.group(1); key[n]=[a.strip() for a in m.group(2).split(' / ')]; ev[n]=m.group(3).strip()
assert len(key)==40, len(key)
pairs={"19":["D","E"]}
del key["19"]; del key["20"]
# assemble from the test-04 template
out=src
a=out.index('<div id="groups">'); b=out.index('<div class="actions">',a)
out=out[:a]+groups+'</div>'+out[b:] if False else out[:a]+groups+out[out.index('</div></div><div class="actions">',a)+len('</div>'):] 
out=re.sub(r"const STORE='[^']*';","const STORE='englisity-mock-01-listening';",out)
out=re.sub(r"const KEY=\{.*?\};","const KEY="+json.dumps(key,ensure_ascii=False)+";",out,count=1,flags=re.S)
out=re.sub(r"const PAIRS=\{.*?\};","const PAIRS="+json.dumps(pairs)+";",out,count=1,flags=re.S)
out=re.sub(r"const EVIDENCE=\{.*?\};","const EVIDENCE="+json.dumps(ev,ensure_ascii=False)+";",out,count=1,flags=re.S)
out=out.replace('listening-mock-04.mp3','mock-01-listening.mp3')
out=out.replace('ENGLISITY · LISTENING MOCK 04','FULL MOCK TEST 1 · SECTION 1 OF 4').replace('IELTS Listening Mock Test 04','Full Mock Test 1 · Listening').replace('LISTENING MOCK TEST 04','FULL MOCK TEST 1 · LISTENING').replace('LISTENING MOCK 04 · RESULTS','FULL MOCK TEST 1 · LISTENING RESULTS')
out=out.replace("window.location.href='listening.html'","window.location.href='mock-tests.html'")
out=re.sub(r'<title>[^<]*</title>','<title>Full Mock Test 1 · Listening — Englisity</title>',out)
open(R+'pages/mock-01-listening.html','w').write(out)
print('ok', out.count('data-n="'), 'mock-01' in out)
