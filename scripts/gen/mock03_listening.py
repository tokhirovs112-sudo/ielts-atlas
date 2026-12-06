# Full Mock Test 3 · Listening: built from the current Mock 2 listening page with new questions, key and audio.
import re, json, html
R='/home/claude/work/ielts-atlas/pages/'
src=open('/home/claude/gen/build_mock03.py').read()
exec(src[src.index('E = html.escape'):src.index('# ---------------- Part 1')])
def box(title, opts):
    return ('<div class="feature-options"><strong>'+title+'</strong><div class="feature-option-grid">'
            + "".join(f"<span><b>{l}</b> {E(t)}</span>" for l, t in opts) + "</div></div>")
L=lambda *xs:[(chr(65+i),x) for i,x in enumerate(xs)]
p1=('<div class="question-content">'
 '<h3>Questions 1–10</h3><p><strong>Complete the notes below.</strong></p>'
 '<p><em>Write <strong>ONE WORD ONLY</strong> for each answer.</em></p>'
 '<h3>Watertown Community Centre Programmes</h3><div class="notes-list">'
 + fact("Example: Name of staff member: <u><strong>Maria</strong></u>")
 + '<h4 class="notes-subhead">Yoga</h4>'
 + text_q(1,"‘Modern Yoga’ is good for losing ")
 + text_q(2,"‘Yoga and More’ is good for people with aches in their ")
 + text_q(3,"‘Original Yoga’ is great for ")
 + fact("Classes last 55 minutes.")
 + text_q(4,"Participants should bring a ")
 + '<h4 class="notes-subhead">Ballet</h4>'
 + text_q(5,"The Wednesday class focuses on difficult routines and ")
 + text_q(6,"The Thursday class is preparing for a ")
 + '<h4 class="notes-subhead">Soccer</h4>'
 + fact("In the Rookies team, the children learn the main skills of soccer.")
 + text_q(7,"Parents bring a ", " to be shared")
 + '<h4 class="notes-subhead">Aerobics</h4>'
 + fact("Classes are held 16 times a week.")
 + text_q(8,"It’s best to go before ", " instead of later")
 + text_q(9,"High-impact aerobics helps keep a strong ")
 + '<h4 class="notes-subhead">Registration</h4>'
 + text_q(10,"You can pay online or at ", " in the centre")
 + fact("$360 for 12 weeks.")
 + "</div></div>")
EV=L("enter a competition","pick produce","paint pictures of leaves","take a walk at night","follow winter trails","find carvings of endangered species","learn about the production of a traditional food","take part in an animal show","feed the animals")
p2=('<div class="question-content part-three-content">'
 + pair(11,"Which TWO facts are given about the lake in the Royal Nature Park?",
   L("Aquatic life feeds on plants floating on the lake.","Visitors can swim in any part of the lake.","There is little life in the deepest parts of the lake.","The lake has very low water levels.","There is evidence that corn was grown nearby."))
 + pair(13,"Which TWO facts are given about the First Nations longhouses in the park?",
   L("They are built on two levels.","Several families might live in one house.","Animals were kept inside.","Children helped to build them.","They were later destroyed by fire."))
 + '<h3>Questions 15–20</h3><p><strong>Which activity will people do at each of the following events?</strong></p>'
 '<p>Choose <strong>SIX</strong> answers from the box and write the correct letter, <strong>A–I</strong>, next to Questions 15–20.</p>'
 + box("Activities",EV)
 + '<div class="matching-list"><p class="muted"><strong>Events</strong></p>'
 + "".join(select_q(15+i,name,"ABCDEFGHI") for i,name in enumerate(["Sweet Water Season","Season of the Harvest","Fall into Nature","Moccasin Time","Hide and Seek Trail","Pine Ridge Way"]))
 + "</div></div>")
FL=L("the blood","a flower","the hive","the honey","a honeycomb cell","the queen bee","a virus")
PR=L("could introduce pests","needs a warm climate","not much is known about it","numbers are too few to help farmers","spreads weeds","too aggressive","unable to produce honey")
p3=('<div class="question-content part-three-content">'
 '<h3>Questions 21–25</h3><p><strong>Complete the flow-chart below.</strong></p>'
 '<p>Choose <strong>FIVE</strong> answers from the box and write the correct letter, <strong>A–G</strong>, next to Questions 21–25.</p>'
 '<h3>How the Varroa mite attacks</h3>'
 + box("Options",FL)
 + '<div class="matching-list">'
 + select_q(21,"The mite moves from the bee to …","ABCDEFG")
 + select_q(22,"The mite travels to … on a new host.","ABCDEFG")
 + fact("Inside, the mite enters the honeycomb cell.")
 + select_q(23,"The mite uses … to hide its smell.","ABCDEFG")
 + select_q(24,"The mite feeds on … of the bee larva.","ABCDEFG")
 + fact("The mite reproduces and moves on.")
 + select_q(25,"The bee is left weakened and with …","ABCDEFG")
 + "</div>"
 '<h3>Questions 26–30</h3><p><strong>What problem do the speakers identify with each of the following types of bee?</strong></p>'
 '<p>Choose <strong>FIVE</strong> answers from the box and write the correct letter, <strong>A–G</strong>, next to Questions 26–30.</p>'
 + box("Problems",PR)
 + '<div class="matching-list"><p class="muted"><strong>Types of bee</strong></p>'
 + "".join(select_q(26+i,name,"ABCDEFG") for i,name in enumerate(["European Bumblebee","Blue Banded Bee","Africanised Bee","Australian Stingless Bee","Canadian Leafcutter Bee"]))
 + "</div></div>")
p4=('<div class="question-content part-four-content">'
 '<h3>Questions 31–40</h3><p><strong>Complete the notes below.</strong></p>'
 '<p><em>Write <strong>ONE WORD ONLY</strong> for each answer.</em></p>'
 '<h3>AFTER ACTION REVIEW PROCESS</h3><div class="part-four-summary">'
 '<h4>Background</h4>'
 + fact("A way of evaluating during a project in order to make improvements")
 + line(31,"Developed by the","")
 + '<h4>Benefits</h4>'
 + fact("Not just for large projects – can also be used after a staff meeting")
 + line(32,"or after a","incident")
 + line(33,"Develops better team communication because of the emphasis on","")
 + '<h4>What is an After Action Review?</h4>'
 + fact("It’s a meeting that:")
 + line(34,"concentrates on results and the","for them")
 + fact("encourages participation")
 + line(35,"stresses the need to","each other")
 + '<h4>Things to remember when conducting an After Action Review</h4>'
 + fact("Use an external facilitator (so stronger team members cannot dominate)")
 + line(36,"To encourage participation, get the group’s thoughts in","")
 + line(37,"Remember to use","questions")
 + line(38,"Give any recommendations to other team","")
 + line(39,"Make sure you follow up on ideas and provide","for employees")
 + line(40,"Remember to check the","often")
 + "</div></div>")
key={1:["weight"],2:["back"],3:["beginners"],4:["mat"],5:["jumps"],6:["competition"],7:["snack"],8:["work"],9:["heart"],10:["reception"],
 15:["G"],16:["B"],17:["H"],18:["D"],19:["F"],20:["E"],21:["B"],22:["C"],23:["D"],24:["A"],25:["G"],
 26:["E"],27:["C"],28:["F"],29:["B"],30:["D"],
 31:["army"],32:["safety"],33:["learning"],34:["reasons"],35:["trust"],36:["writing"],37:["open"],38:["leaders"],39:["training"],40:["time"]}
pairs={11:["C","E"],13:["B","D"]}
s=open(R+'mock-02-listening.html').read()
parts=[p1,p2,p3,p4]
for i,p in enumerate(parts):
    a=s.index(f'<section class="panel section-panel" id="section-{i+1}"')
    b=s.index('<div class="section-heading">',a); c=s.index('</div>',b)+6
    end=s.index('</section>',c)
    s=s[:c]+p+s[end:]
def sub(pat,rep):
    global s
    s2,k=re.subn(pat,lambda m:rep,s,count=1); assert k==1,pat; s=s2
sub(r'const KEY=\{.*?\};',"const KEY="+json.dumps({str(k):v for k,v in key.items()},ensure_ascii=False)+";")
sub(r'const PAIRS=\{.*?\};',"const PAIRS="+json.dumps({str(k):v for k,v in pairs.items()})+";")
sub(r'const EVIDENCE=\{.*?\};',"const EVIDENCE={};")
s=s.replace('../assets/audio/listening-mock-03.mp3','../assets/audio/mock-03-listening.mp3')
s=re.sub(r"const STORE='[^']*';","const STORE='englisity-mock-03-listening';",s,count=1)
s=s.replace('mock-02','mock-03').replace('Mock Test 2','Mock Test 3').replace('MOCK TEST 2','MOCK TEST 3')
s=re.sub(r'(Free Full Mock Test 3 · Listening:)[^"]*',r'\1 community centre classes, a nature park, a talk on bees and the After Action Review process. 40 questions, 4 parts.',s)
for bad in ['Burnside','Mahana','lighthouse','factories']:
    assert bad.lower() not in s.lower(),bad
open(R+'mock-03-listening.html','w').write(s)
print('listening ok')
