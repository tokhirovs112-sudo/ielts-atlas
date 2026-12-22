import json
R='/home/claude/work/ielts-atlas/'
S=R+'content-staging/mock-03/'
FIX=[("spread sheets","spreadsheets"),("1960's","1960s"),("avalanche prone","avalanche-prone")]
def body(f,skip):
    out=[]
    for line in open(S+f).read().splitlines():
        t=line.strip()
        if not t or any(t.startswith(x) for x in skip): continue
        for a,b in FIX: t=t.replace(a,b)
        out.append(t)
    return out
SK=["Select text to highlight"]
l1=body('passage1.txt',SK+["The Igloo"])
l2=body('passage2.txt',SK+["Computer Viruses"])
l3=body('passage3.txt',SK+["Homeschooling"])
p1=[[str(i+1),t] for i,t in enumerate(l1)]
p2=[[str(i+1),t] for i,t in enumerate(l2)]
p3=[[t[0],t[1:].strip()] for t in l3]
assert len(p1)==6 and len(p2)==9 and [k for k,_ in p3]==list("ABCDEFG"),(len(p1),len(p2),[k for k,_ in p3])
def where(paras,e):
    hits=[k for k,v in paras if e in v]; assert len(hits)==1,(e,hits); return hits[0]
CUR=None
def q(n,typ,p,a,e,why,**kw):
    d={"n":n,"type":typ,"p":p,"a":a,"para":where(CUR,e),"e":e,"why":why}; d.update(kw); return d
def o(*xs): return [[chr(65+i),x] for i,x in enumerate(xs)]
TF=[["TRUE",""],["FALSE",""],["NOT GIVEN",""]]; YN=[["YES",""],["NO",""],["NOT GIVEN",""]]
parts=[]

CUR=p1
parts.append({"title":"The Igloo","subtitle":"","label":"Passage 1","range":"Questions 1–13","hideLabels":True,"paras":p1,"groups":[
 {"title":"Questions 1–3","instructions":"Do the following statements agree with the information given in Reading Passage 1? Choose TRUE if the statement agrees with the information, FALSE if the statement contradicts the information, or NOT GIVEN if there is no information on this.","kind":"TRUE / FALSE / NOT GIVEN","questions":[
  q(1,"mcq","The quinzhee is built to be lived in long-term.","FALSE","and is only for temporary use","The quinzhee ‘is only for temporary use’.",opts=TF),
  q(2,"mcq","The Canadian government has given grants to keep the art of building igloos alive.","NOT GIVEN","Although the traditional art of igloo construction by Inuit natives may have declined, the igloo and variations upon it","The passage says the traditional art may have declined, but nothing about any government or grants.",opts=TF),
  q(3,"mcq","Although relatively warm, the temperature inside an igloo in winter Arctic conditions will never rise above freezing.","FALSE","the temperature may range from minus 7 degrees Celsius to 16 degrees Celsius when warmed by body heat alone","Inside it can reach 16°C, which is above freezing.",opts=TF),
 ]},
 {"title":"Questions 4–10","instructions":"Complete the flow chart below. Choose NO MORE THAN TWO WORDS from the passage for each answer.","summary":"Building an igloo","kind":"FLOW-CHART COMPLETION","questions":[
  q(4,"text","Choose a good spot, away from places with ______ potential. Mark a circle in the snow (2 m across for 2 people, 4 m for 4 people).","avalanche","away from avalanche-prone slopes","Choose a safe location ‘away from avalanche-prone slopes’."),
  q(5,"text","Make a large mound of snow with sides at an angle of about 35 degrees for good ______.","stability","at an angle of around 35 degrees or higher, which is best for stability","An angle of 35 degrees or more ‘is best for stability’."),
  q(6,"text","Use snow of different ______ to help it harden. Dig an entrance trench on the downhill side, away from the wind, put the snow on top of the mound and leave everything for 90 minutes.","temperatures","mix snow of different temperatures to help it to harden","‘Mix snow of different temperatures to help it to harden’."),
  q(7,"text","Finish the tunnel: slightly wider than a body and sloping upwards, because a floor about 30 cm higher than the entrance keeps the ______ in. Hollow out the inside; the walls should be 30–60 cm thick.","warm air","which will help prevent warm air from escaping the shelter","A raised floor ‘will help prevent warm air from escaping’."),
  q(8,"text","Smooth the inside walls to stop ______.","dripping","if the inside walls are smoothed, this will help prevent dripping","Smoothing the walls ‘will help prevent dripping’."),
  q(9,"text","The sleeping area should be ______.","elevated","Leave an elevated platform for sleeping on","‘Leave an elevated platform for sleeping on’.",alts=["raised"]),
  q(10,"text","It is vital to make an ______; then block the entrance with snow or a rucksack.","air vent","make an air vent in the wall of the shelter","An air vent stops the people inside from suffocating.",alts=["vent"]),
 ]},
 {"title":"Questions 11–13","instructions":"Complete the summary below. Choose NO MORE THAN TWO WORDS from the passage for each answer.","summary":"The Jukkasjärvi Ice Hotel","kind":"SUMMARY COMPLETION","questions":[
  q(11,"text","Igloo hotels are popular novelties, where guests can sleep in sleeping bags on ______.","reindeer hides","guests use sleeping bags that sit on top of reindeer hides","Sleeping bags ‘sit on top of reindeer hides’.",alts=["hides"]),
  q(12,"text","These hotels in northern countries are built every year and ______ when it gets warmer.","melt","are constructed each winter and melt in the spring","Ice hotels are built each winter ‘and melt in the spring’."),
  q(13,"text","The famous Jukkasjärvi Ice Hotel is made entirely from the water of a nearby river – even the ______.","interior decorations","beautiful clear ice used to create interior decorations","The river ice is used ‘to create interior decorations’.",alts=["decorations"]),
 ]}]})

CUR=p2
WORDS=o("recipes","kill","spread","origins","die","cures","reputations","hide","jobs","risks")
parts.append({"title":"Computer Viruses","subtitle":"","label":"Passage 2","range":"Questions 14–26","hideLabels":True,"paras":p2,"groups":[
 {"title":"Questions 14–18","instructions":"Complete the summary using the list of words below. Drag each word onto the correct gap in the summary.","drag":True,"summary":"Computer viruses","boxTitle":"List of Words","box":WORDS,"questions":[
  q(14,"select","Computers today can perform all kinds of tasks, including running computer viruses. Viruses are worse than other computer problems because of their ability to ______ to other systems.","C","they might simply take the virus infection with them and bring more systems down","People may take the infection with them, so viruses spread to other systems.",letters="ABCDEFGHIJ"),
  q(15,"select","Viruses can also circulate false information, and the ______ of people and groups can be harmed.","G","viruses can distribute disinformation and bring shame to individuals or organisations","Disinformation can ‘bring shame to individuals or organisations’, harming their reputations.",letters="ABCDEFGHIJ"),
  q(16,"select","Computer viruses are pieces of program code that become part of programs and then spread to other programs and computers. They usually ______ themselves within systems before causing harm,","H","Successful viruses lie low until they have thoroughly infiltrated the system","Viruses ‘lie low’ (hide) until they have infiltrated the system.",letters="ABCDEFGHIJ",br=True),
  q(17,"select","and their ______ are difficult to trace.","D","The effect of a virus is rarely linked back to its originator","A virus ‘is rarely linked back to its originator’.",letters="ABCDEFGHIJ"),
  q(18,"select","Viruses can be ‘research’ or ‘in the wild’, the former usually creating no ______.","J","has received almost no distribution to the public","Research viruses have ‘almost no distribution to the public’, so they create no risks.",letters="ABCDEFGHIJ",br=True),
 ]},
 {"title":"Questions 19–23","instructions":"Answer the questions below. Choose NO MORE THAN THREE WORDS from the passage for each answer.","kind":"SHORT ANSWERS","questions":[
  q(19,"text","What type of removable media was first responsible for spreading computer viruses? ______","floppy disks","most computer viruses were spread by removable media, predominantly floppy disks","Before the Internet, viruses spread mainly through ‘floppy disks’.",alts=["floppy disk"]),
  q(20,"text","What type of computer virus can be set to delete information at a particular time? ______","logic bomb","A logic bomb is a destructive program activated by a certain combination of circumstances, or on a certain date, to delete information","A logic bomb deletes information ‘on a certain date’.",alts=["a logic bomb"]),
  q(21,"text","What type of computer virus attacks networked computers? ______","worm","A worm is a distributed program that invades computers on a network","A worm ‘invades computers on a network’.",alts=["a worm"]),
  q(22,"text","What combines with various cryptographic techniques to make a modern computer virus difficult to discover? ______","mutation","typically undergo mutation each time they copy themselves to other files","Mutation, combined with cryptography, makes viruses hard to detect."),
  q(23,"text","What is the most common way to distribute a computer virus nowadays? ______","email","Email though has become the most popular way to disperse viruses today","‘Email … has become the most popular way to disperse viruses’.",alts=["e-mail"]),
 ]},
 {"title":"Questions 24–26","instructions":"Complete the sentences below. Choose NO MORE THAN THREE WORDS from the passage for each answer.","kind":"SENTENCE COMPLETION","questions":[
  q(24,"text","Most viruses are just simple ______ of existing viruses.","variants","The majority of viruses are simple variants of others","‘The majority of viruses are simple variants of others’."),
  q(25,"text","A ______ to a trustworthy company that deals in virus protection is a practical precaution against computer viruses.","regular subscription","a regular subscription from a reputable firm","Keep detection programs up to date with ‘a regular subscription from a reputable firm’.",alts=["subscription"]),
  q(26,"text","The key action to avoid computer viruses is the ______, so that they understand the possible results of what they do.","education of users","above all, education of users to the possible results of their actions","‘Above all, education of users to the possible results of their actions’."),
 ]}]})

CUR=p3
parts.append({"title":"Homeschooling","subtitle":"","label":"Passage 3","range":"Questions 27–40","paras":p3,"groups":[
 {"title":"Questions 27–33","instructions":"Reading Passage 3 has seven paragraphs, A–G. Which paragraph contains the following information?","kind":"MATCHING INFORMATION","questions":[
  q(27,"select","the traditional school environment as a good model for living in today’s society","E","is a model of some core aspects of citizenship","Paragraph E: the classroom ‘is a model of some core aspects of citizenship’.",letters="ABCDEFG"),
  q(28,"select","a criticism that homeschooling holds back children’s social development","C","children may be deprived of the chance to form friendships and may suffer socially","Paragraph C: homeschooled children ‘may suffer socially’.",letters="ABCDEFG"),
  q(29,"select","how homeschooling can better suit a child’s special learning needs","G","Some children also have special abilities or needs, or simply idiosyncratic learning styles or habits","Paragraph G: some children are best taught by those who know them best.",letters="ABCDEFG"),
  q(30,"select","companies that focus on providing homeschooling materials and curricula","A","by using a company that specialises in providing homeschooling curricula and materials","Paragraph A: companies that specialise in homeschooling curricula and materials.",letters="ABCDEFG"),
  q(31,"select","homeschooling as a financial burden for some families","D","homeschooling can also be costly","Paragraph D: ‘homeschooling can also be costly’.",letters="ABCDEFG"),
  q(32,"select","the claim that homeschooling may help diseases to spread","F","A final criticism of homeschooling is that there is a public health risk","Paragraph F: missed immunisations create ‘a public health risk’.",letters="ABCDEFG"),
  q(33,"select","cheaper holidays outside the busy school holiday seasons","B","families can schedule offseason vacations","Paragraph B: families ‘can schedule offseason vacations’.",letters="ABCDEFG"),
 ]},
 {"title":"Questions 34–37","instructions":"Choose the correct letter, A, B, C or D.","questions":[
  q(34,"mcq","Homeschooled children will often","A","universities and colleges have no qualms about accepting them","Universities ‘have no qualms about accepting them’.",opts=o("have no problem getting into university.","have difficulty being accepted by universities.","go to universities with teaching styles like the ones they had as children.","not need to go to university.")),
  q(35,"mcq","Homeschooled children can","C","Homeschooled children do not have to worry about bullying, peer pressure and spiteful competition","They ‘do not have to worry about bullying’.",opts=o("often become bullies when they meet other children.","be bullied more often.","be bullied less often.","often suffer a special kind of bullying from their parents.")),
  q(36,"mcq","Homeschooling lessons","C","They usually accomplish in a few hours each day what typically takes a week or more to complete in a classroom setting","A few hours a day at home equals a week or more at school.",opts=o("generally take up more time than lessons at traditional schools.","take up about the same time as lessons at traditional schools.","generally take up a lot less time than lessons at traditional schools.","generally take place in the mornings.")),
  q(37,"mcq","Homeschooling parents can often choose not to","B","so that they can avoid subjects which they disapprove of","Parents ‘can avoid subjects which they disapprove of’.",opts=o("make their children sit exams.","teach certain subjects they do not approve of.","give their children any holidays from learning.","share their children’s results with universities.")),
 ]},
 {"title":"Questions 38–40","instructions":"Do the following statements agree with the views of the writer in Reading Passage 3? Choose YES if the statement agrees with the views of the writer, NO if the statement contradicts the views of the writer, or NOT GIVEN if it is impossible to say what the writer thinks about this.","kind":"YES / NO / NOT GIVEN","questions":[
  q(38,"mcq","Many parents find it hard to give the time that homeschooling their children requires.","YES","Parents choosing to homeschool their children may also be faced with the common problem of time","The writer calls time ‘the common problem’ for homeschooling parents.",opts=YN),
  q(39,"mcq","Parents’ love for their children is unconditional.","NO","The unconditional love children receive at home is actually anything but unconditional","The writer says this love is ‘anything but unconditional’.",opts=YN),
  q(40,"mcq","US law should require parents who homeschool to be inspected at least once a year.","NOT GIVEN","It is hard in many countries to ensure that mandatory immunisation is verified","The writer mentions checking immunisation, but says nothing about US law or yearly inspections.",opts=YN),
 ]}]})

n=sum(len(g["questions"]) for p in parts for g in p["groups"]); assert n==40
nums=[x["n"] for p in parts for g in p["groups"] for x in g["questions"]]; assert nums==list(range(1,41))
T={"id":"mock-03-reading","title":"Full Mock Test 3 · Reading","minutes":60,"parts":parts,"mock":"mock-03","next":"mock-03-writing.html","nextLabel":"Writing"}
open(R+'js/mock-03-reading-data.js','w').write("window.ENGLISITY_FULL_TEST="+json.dumps(T,ensure_ascii=False)+";\n")
P=R+'pages/'
s=open(P+'mock-02-reading.html').read()
for a in ['The unsung sense, The women scientists of Bologna, The Value of Research into Mite Harvestmen','The unsung sense, The women scientists of Bologna, and The Value of Research into Mite Harvestmen']:
    assert a in s,a
s=s.replace('The unsung sense, The women scientists of Bologna, The Value of Research into Mite Harvestmen','The Igloo, Computer Viruses, Homeschooling')
s=s.replace('The unsung sense, The women scientists of Bologna, and The Value of Research into Mite Harvestmen','The Igloo, Computer Viruses and Homeschooling')
assert 'unsung' not in s.lower() and 'Bologna' not in s
s=s.replace('mock-02','mock-03').replace('Mock Test 2','Mock Test 3').replace('MOCK TEST 2','MOCK TEST 3').replace('mock test 2','mock test 3')
import re
s=re.sub(r'mock-03-reading-data\.js\?v=[0-9a-z-]+','mock-03-reading-data.js?v=20261222-check',s)
open(P+'mock-03-reading.html','w').write(s)
print("reading ok")
