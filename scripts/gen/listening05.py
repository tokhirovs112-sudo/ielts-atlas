# Listening Mock 05: built from the current Listening Mock 04 page with new questions, key, evidence and audio.
import re, json, html
R='/home/claude/work/ielts-atlas/'
src=open('/home/claude/gen/build_mock03.py').read()
exec(src[src.index('E = html.escape'):src.index('# ---------------- Part 1')])
def box(title, opts):
    return ('<div class="feature-options"><strong>'+title+'</strong><div class="feature-option-grid">'
            + "".join(f"<span><b>{l}</b> {E(t)}</span>" for l, t in opts) + "</div></div>")
L=lambda *xs:[(chr(65+i),x) for i,x in enumerate(xs)]
def mcq3(n, q, opts):
    return mcq(n, q, L(*opts))
p1=('<div class="question-content">'
 '<h3>Questions 1–10</h3><p><strong>Complete the notes below.</strong></p>'
 '<p><em>Write <strong>ONE WORD AND/OR A NUMBER</strong> for each answer.</em></p>'
 '<h3>Getting a job with an airline</h3><div class="notes-list">'
 + fact("Example: Job: <u><strong>cabin crew attendant</strong></u>")
 + '<h4 class="notes-subhead">Duties include</h4>'
 + fact("giving the safety demonstration")
 + text_q(1,"some responsibility for ", " from sales during the flight")
 + fact("serving food")
 + '<h4 class="notes-subhead">Requirements</h4>'
 + text_q(2,"must be over 19 and at least ", " cm tall")
 + text_q(3,"basic academic requirements: English and ")
 + text_q(4,"at least one other ", " is desirable")
 + text_q(5,"must be able to ")
 + '<h4 class="notes-subhead">Training will include</h4>'
 + text_q(6,"what to do in case of ", " during a flight")
 + text_q(7,"awareness of different ")
 + '<h4 class="notes-subhead">Application</h4>'
 + text_q(8,"the airline is called ")
 + fact("you can download the application form from the website")
 + fact("mention experience of dealing with questions from supermarket customers")
 + text_q(9,"and of working in a ", " (voluntary work)")
 + '<h4 class="notes-subhead">Other information</h4>'
 + text_q(10,"you don’t have to buy a ")
 + "</div></div>")
p2=('<div class="question-content part-three-content">'
 + pair(11,"Which TWO kinds of people are the scholarships intended for?",
   L("people working as temporary staff","people with management experience","people straight from college","people with at least three years’ experience","people with or without qualifications"))
 + pair(13,"Which TWO things does Marie say about the hospitality industry in Scotland?",
   L("It mainly attracts UK tourists.","It pays high wages.","It is very important for the Scottish economy.","It is highly regarded by visitors.","It is attracting a lot of investment."))
 + '<h3>Questions 15–20</h3><p><strong>Choose the correct letter, A, B or C.</strong></p>'
 + mcq3(15,"Why did Marie start working at the Rook Hotel?",["It was the only job available.","She needed a job with flexible working hours.","She wanted a job working with people."])
 + mcq3(16,"What did the scholarship application process involve?",["giving a presentation","writing a report about the Rook Hotel","researching the role of hotel manager"])
 + mcq3(17,"What does Marie say about the other winners she met?",["They were not as old as she expected.","They were doing a variety of jobs in the hotel sector.","Most of them had applied for scholarships before."])
 + mcq3(18,"Marie says that at the Florida Beach Hotel, every member of staff",["takes part in annual customer service training sessions.","is responsible for providing an efficient service.","is expected to interact with visitors."])
 + mcq3(19,"What did Marie find out about people’s attitude to visiting Scotland?",["Most people would be interested in visiting it.","People knew a surprising amount about it.","People only wanted to see a limited number of places."])
 + mcq3(20,"What improvement has Marie introduced at the Rook Hotel?",["getting better feedback from customers","providing more information for customers","making contact with more customers"])
 + "</div>")
SVG='''<figure class="listening-diagram" style="margin:14px 0;max-width:680px"><svg viewBox="0 0 680 400" role="img" aria-label="Diagram of the Education House building: a cooling tower and a weather station on the roof, timber shutters and a shower tower on the right side, a tank in the basement, a balcony, a light shelf and windows on the left side" style="width:100%;height:auto;background:#fff;border:1px solid #c9cfcc;border-radius:8px;font-family:Inter,Arial,sans-serif">
<text x="340" y="28" text-anchor="middle" font-size="18" font-weight="700" fill="#111">Education House</text>
<rect x="150" y="96" width="330" height="236" fill="#fafafa" stroke="#222" stroke-width="2"/>
<line x1="150" y1="155" x2="480" y2="155" stroke="#222"/><line x1="150" y1="214" x2="480" y2="214" stroke="#222"/><line x1="150" y1="273" x2="480" y2="273" stroke="#222"/>
<rect x="215" y="54" width="44" height="42" fill="#eee" stroke="#222" stroke-width="2"/><line x1="222" y1="64" x2="252" y2="64" stroke="#222"/><line x1="222" y1="74" x2="252" y2="74" stroke="#222"/><line x1="222" y1="84" x2="252" y2="84" stroke="#222"/>
<text x="237" y="44" text-anchor="middle" font-size="13" fill="#111">Cooling tower <tspan font-weight="700">(21)</tspan></text>
<line x1="420" y1="96" x2="420" y2="62" stroke="#222" stroke-width="2"/><line x1="408" y1="66" x2="432" y2="66" stroke="#222" stroke-width="2"/><circle cx="420" cy="60" r="4" fill="#222"/>
<text x="420" y="48" text-anchor="middle" font-size="13" fill="#111">Weather station <tspan font-weight="700">(22)</tspan></text>
<g stroke="#222" stroke-width="1.5"><line x1="466" y1="104" x2="466" y2="206"/><line x1="472" y1="104" x2="472" y2="206"/><line x1="478" y1="104" x2="478" y2="206"/></g>
<text x="560" y="118" font-size="13" fill="#111">Timber shutters</text><line x1="556" y1="114" x2="482" y2="130" stroke="#555"/>
<rect x="490" y="100" width="16" height="200" fill="#e9f2f8" stroke="#222" stroke-width="2"/>
<text x="560" y="200" font-size="13" fill="#111">Shower tower <tspan font-weight="700">(23)</tspan></text><line x1="556" y1="196" x2="508" y2="200" stroke="#555"/>
<rect x="150" y="332" width="330" height="48" fill="#f1f1f1" stroke="#222" stroke-width="2"/><text x="315" y="362" text-anchor="middle" font-size="13" fill="#333">Basement</text>
<line x1="40" y1="332" x2="640" y2="332" stroke="#222" stroke-width="2"/>
<rect x="410" y="344" width="52" height="28" fill="#dfe9ef" stroke="#222" stroke-width="2"/>
<text x="560" y="364" font-size="13" fill="#111">Tank <tspan font-weight="700">(24)</tspan></text><line x1="556" y1="360" x2="464" y2="358" stroke="#555"/>
<rect x="118" y="252" width="32" height="5" fill="#222"/><line x1="120" y1="252" x2="120" y2="236" stroke="#222" stroke-width="1.5"/><line x1="118" y1="236" x2="150" y2="236" stroke="#222" stroke-width="1.5"/>
<text x="28" y="248" font-size="13" fill="#111">Balcony <tspan font-weight="700">(25)</tspan></text><line x1="100" y1="250" x2="117" y2="250" stroke="#555"/>
<rect x="128" y="186" width="30" height="4" fill="#222"/>
<text x="28" y="192" font-size="13" fill="#111">Light shelf</text><line x1="96" y1="188" x2="126" y2="188" stroke="#555"/>
<rect x="150" y="110" width="10" height="34" fill="#cfe3ef" stroke="#222"/>
<text x="28" y="132" font-size="13" fill="#111">Windows <tspan font-weight="700">(26)</tspan></text><line x1="104" y1="128" x2="148" y2="128" stroke="#555"/>
<circle cx="80" cy="302" r="22" fill="#cfe5d6" stroke="#2f6b4a"/><line x1="80" y1="324" x2="80" y2="332" stroke="#2f6b4a" stroke-width="3"/>
<circle cx="600" cy="300" r="22" fill="#cfe5d6" stroke="#2f6b4a"/><line x1="600" y1="322" x2="600" y2="332" stroke="#2f6b4a" stroke-width="3"/>
</svg></figure>'''
OPT=L("fresh air is removed","fresh air is pulled in","heat loss is reduced","rainwater is checked","rainwater is used","old air is removed","temperature is checked","water temperature is reduced","water is stored")
p3=('<div class="question-content part-three-content">'
 '<h3>Questions 21–26</h3><p><strong>Label the diagram below.</strong></p>'
 '<p>Choose <strong>SIX</strong> answers from the box and write the correct letter, <strong>A–I</strong>, next to Questions 21–26.</p>'
 + SVG + box("Functions",OPT)
 + '<div class="matching-list">'
 + "".join(select_q(21+i,name,"ABCDEFGHI") for i,name in enumerate(["Cooling tower","Weather station","Shower tower","Tank","Balcony","Windows"]))
 + "</div>"
 '<h3>Questions 27–30</h3><p><strong>Choose the correct letter, A, B or C.</strong></p>'
 + mcq3(27,"What do John and Debbie think will surprise visitors to the Education House building?",["how high the building is","where the main entrance is","what is on the outside walls"])
 + mcq3(28,"What is their reaction to the findings on staff productivity in the building?",["They think the findings are predictable.","They believe more research should be done.","They suggest the findings are reported in the media."])
 + mcq3(29,"What do they think about the ‘edge space’ in the building?",["It might be unpopular with staff.","It is a surprising part of the design.","It is an area for managers."])
 + mcq3(30,"What could be a problem for the building’s water system?",["the reaction of the staff","the completion date","the possible health hazards"])
 + "</div>")
p4=('<div class="question-content part-four-content">'
 '<h3>Questions 31–40</h3><p><strong>Complete the notes below.</strong></p>'
 '<p><em>Write <strong>NO MORE THAN TWO WORDS</strong> for each answer.</em></p>'
 '<h3>TEXTILES WITH BUSINESS STUDIES</h3><div class="part-four-summary">'
 '<h4>New development</h4>'
 + line(31,"Now possible to work with the","Faculty to widen learning opportunities")
 + '<h4>Aims of the course</h4>'
 + fact("To cover three areas of textiles: knitted,")
 + line(32,"","and woven")
 + fact("To focus on related business operations")
 + line(33,"Work placement: focus on studio work in the context of the","")
 + '<h4>Course content</h4>'
 + fact("Year One: experimentation")
 + line(34,"Visual research with","and suggestions for its application")
 + fact("Year Two: relating skills to the real world")
 + line(35,"Optional course:","design processes")
 + line(36,"Three- or four-year course? Students are offered","to help them make their decision.")
 + fact("Year Three: consolidation")
 + line(37,"Learning style:","practice")
 + fact("Students produce a dissertation, a portfolio and")
 + line(38,"a","")
 + '<h4>Career opportunities</h4>'
 + fact("Within the textile business, e.g. stylists, retail managers")
 + line(39,"Further opportunities: jobs in","and trend forecasting")
 + line(40,"If interested, come back tomorrow for a short","")
 + "</div></div>")
key={1:["money"],2:["168"],3:["maths","mathematics","math"],4:["language"],5:["swim"],6:["illness"],7:["cultures"],8:["Eurontas"],9:["team"],10:["uniform"],
 15:["B"],16:["B"],17:["A"],18:["C"],19:["C"],20:["A"],21:["F"],22:["G"],23:["B"],24:["H"],25:["E"],26:["C"],27:["B"],28:["A"],29:["B"],30:["A"],
 31:["engineering"],32:["printed"],33:["global market","the global market"],34:["documentation"],35:["traditional"],36:["tutorials"],37:["reflective"],38:["business plan"],39:["journalism"],40:["interview"]}
pairs={11:["D","E"],13:["C","D"]}
ev={}
lines=open(R+'content-staging/listening-05/key.txt').read().splitlines()
cur=None
for i,l in enumerate(lines):
    m=re.match(r'\s*Question (\d+)\s*$',l)
    if m: cur=int(m.group(1)); continue
    if cur and 'Evidence' in l and i+1<len(lines) and lines[i+1].strip() not in ('','?','—'):
        ev[str(cur)]=lines[i+1].strip(); cur=None
s=open(R+'pages/listening-test-04.html').read()
for i,p in enumerate([p1,p2,p3,p4]):
    a=s.index(f'<section class="panel section-panel" id="section-{i+1}"')
    b=s.index('<div class="section-heading">',a); c=s.index('</div>',b)+6
    end=s.index('</section>',c)
    s=s[:c]+p+s[end:]
def sub(pat,rep):
    global s
    s2,k=re.subn(pat,lambda m:rep,s,count=1); assert k==1,pat; s=s2
sub(r'const KEY=\{.*?\};',"const KEY="+json.dumps({str(k):v for k,v in key.items()},ensure_ascii=False)+";")
sub(r'const PAIRS=\{.*?\};',"const PAIRS="+json.dumps({str(k):v for k,v in pairs.items()})+";")
sub(r'const EVIDENCE=\{.*?\};',"const EVIDENCE="+json.dumps(ev,ensure_ascii=False)+";")
s=s.replace('../assets/audio/listening-mock-04.mp3','../assets/audio/listening-mock-05.mp3')
s=s.replace("const STORE='englisity-listening-04'","const STORE='englisity-listening-05'")
s=s.replace('listening-test-04','listening-test-05').replace('Mock Test 04','Mock Test 05').replace('Mock 04','Mock 05').replace('MOCK TEST 04','MOCK TEST 05').replace('MOCK 04','MOCK 05')
s=re.sub(r'(<meta name="description" content=")[^"]*"',r'\1Free IELTS Listening Mock Test 05: a job with an airline, a hotel scholarship, an energy-saving building and a textiles course. 40 questions, 4 parts."',s,count=1)
s=re.sub(r'(<meta property="og:description" content=")[^"]*"',r'\1Free IELTS Listening Mock Test 05: a job with an airline, a hotel scholarship, an energy-saving building and a textiles course. 40 questions, 4 parts."',s)
for bad in ['Bislama','Vanuatu','Beechen','peer assessment','walking holiday']:
    if bad.lower() in s.lower(): print('WARN still contains',bad, [m.start() for m in re.finditer(bad,s,re.I)][:3])
open(R+'pages/listening-test-05.html','w').write(s)
print('ok, evidence for', sorted(int(k) for k in ev))
