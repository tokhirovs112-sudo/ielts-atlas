import json,re
S='/home/claude/work/ielts-atlas/content-staging/mock-02/'
def body(f,skip):
    out=[]
    for line in open(S+f).read().splitlines():
        t=line.strip()
        if not t or any(t.startswith(x) for x in skip): continue
        out.append(t)
    return out
SK=["Part ","You should spend","Select text to highlight"]
l1=body('passage1.txt',SK+["The unsung sense","New research reassesses"])
l2=body('passage2.txt',SK+["The women scientists of Bologna"])
l3=body('passage3.txt',SK+["The Value of Research into Mite Harvestmen"])
p1=[[str(i+1),t] for i,t in enumerate(l1)]
p2=[[t[0],t[1:].strip()] for t in l2]
p3=[[str(i+1),t] for i,t in enumerate(l3)]
assert len(p1)==12 and [k for k,_ in p2]==list("ABCDEFGH") and len(p3)==12,(len(p1),len(p2),len(p3))
def where(paras,e):
    hits=[k for k,v in paras if e in v]; assert len(hits)==1,(e,hits); return hits[0]
CUR=None
def q(n,typ,p,a,e,why,**kw):
    d={"n":n,"type":typ,"p":p,"a":a,"para":where(CUR,e),"e":e,"why":why}; d.update(kw); return d
TF=[["TRUE",""],["FALSE",""],["NOT GIVEN",""]]; YN=[["YES",""],["NO",""],["NOT GIVEN",""]]
parts=[]
CUR=p1
parts.append({"title":"The unsung sense","subtitle":"New research reassesses the nature and importance of smell","label":"Passage 1","range":"Questions 1–13","hideLabels":True,"paras":p1,"groups":[
 {"title":"Questions 1–6","instructions":"Complete the notes below. Choose ONE WORD AND/OR A NUMBER from the passage for each answer.","summary":"Research on smell","kind":"NOTE COMPLETION","questions":[
  q(1,"text","Pierre Paul Broca: categorised humans with other ______ and sea mammals as having a small smell organ","primates","marine mammals and primates, including humans, are microsmatic","Broca grouped ‘marine mammals and primates, including humans’ as microsmatic."),
  q(2,"text","More recent studies: humans have about ______ kinds of smell receptor","400","who only possess four hundred or so different types","Humans have ‘four hundred or so’ receptor types.",alts=["four hundred"]),
  q(3,"text","More recent studies: humans can detect a single ______ of some substance in a huge quantity of liquid","drop","a person can smell just one drop of a chemical in a large swimming pool","‘One drop of a chemical in a large swimming pool’."),
  q(4,"text","The latest research: the effects of introducing certain aromas into a ______ were studied","nightclub","when the smell of orange, seawater or peppermint was pumped through a nightclub","Scents were ‘pumped through a nightclub’."),
  q(5,"text","The latest research: certain smells altered the way Dutch party-goers felt about the ______","music","even thought the music was better than when there was no added scent","Party-goers ‘thought the music was better’."),
  q(6,"text","The latest research: as many as ______ of people in research studies reacted to introduced smells","95%","up to 95% of subjects altered their behaviour","‘Up to 95% of subjects altered their behaviour’.",alts=["95 %","95 percent","95 per cent"]),
 ]},
 {"title":"Questions 7–13","instructions":"Do the following statements agree with the information given in Reading Passage 1? Choose TRUE if the statement agrees with the information, FALSE if the statement contradicts the information, or NOT GIVEN if there is no information on this.","kind":"TRUE / FALSE / NOT GIVEN","questions":[
  q(7,"mcq","Human vision and hearing are designed to locate exactly where stimuli are coming from.","TRUE","which are built to identify sights and sounds with precision","Vision and hearing ‘identify sights and sounds with precision’.",opts=TF),
  q(8,"mcq","Even when complex multiple smells are present, most humans can identify only a few individual odours.","TRUE","we can only ever pick out around four smells from a complex mixture","‘We can only ever pick out around four smells from a complex mixture’.",opts=TF),
  q(9,"mcq","Professional help is needed when a person is developing their sense of smell.","NOT GIVEN","Master perfumers, for instance, learn to recognise, name and imagine an extraordinary range of smells through years of practice","Perfumers train through practice, but nothing says professional help is needed.",opts=TF),
  q(10,"mcq","Smells stimulate more precise memories than sights or sounds do.","FALSE","These memories are neither more accurate nor more detailed","Smell memories are ‘neither more accurate nor more detailed’.",opts=TF),
  q(11,"mcq","A pleasant smell creates the strongest memories.","FALSE","The link between a memory and a smell is stronger if the smell is an unpleasant rather than a pleasant one","Unpleasant smells create stronger links than pleasant ones.",opts=TF),
  q(12,"mcq","Sensitivity to new smells declines in adulthood.","NOT GIVEN","the very first time we associate a smell with an object, it evokes a much greater response in our brains","First encounters create the strongest response, but adult sensitivity to new smells is not discussed.",opts=TF),
  q(13,"mcq","Smell-related memories can frequently evoke childhood experiences.","TRUE","this might explain why smells often carry us back to our childhood","Smells ‘often carry us back to our childhood’.",opts=TF),
 ]}]})
CUR=p2
W=[["A","Laura Bassi"],["B","Anna Morandi"],["C","Maria Gaetana Agnesi"],["D","Maria Dalle Donne"]]
parts.append({"title":"The women scientists of Bologna","subtitle":"","label":"Passage 2","range":"Questions 14–26","paras":p2,"groups":[
 {"title":"Questions 14–18","instructions":"Reading Passage 2 has eight paragraphs, A–H. Which paragraph contains the following information?","kind":"MATCHING INFORMATION","questions":[
  q(14,"select","a description of a teaching aid used in the 18th century","D","These models were used to familiarize students with the human body","Paragraph D: Lelli’s wax models were used to teach students anatomy.",letters="ABCDEFGH"),
  q(15,"select","reference to a promotion arising from the misfortune of a close family member","E","When her husband fell ill and could no longer teach, Morandi was officially charged with delivering his lectures","Paragraph E: Morandi took over her husband’s lectures when he fell ill.",letters="ABCDEFGH"),
  q(16,"select","how a handicap may have resulted in a girl being given the opportunity to study","G","but Dalle Donne was born with a physical deformity; this may have led her family to think she would never marry","Paragraph G: Dalle Donne’s deformity may have made her family more willing to educate her.",letters="ABCDEFGH"),
  q(17,"select","mention of a restriction placed on where a woman could teach","C","Bassi was therefore obliged to conduct her lectures, and her experiments, in her home","Paragraph C: Bassi could not lecture at the university, only ‘in her home’.",letters="ABCDEFGH"),
  q(18,"select","reference to an important academic text","F","compiled the book that made her famous","Paragraph F: Agnesi’s Instituzioni Analitiche ‘made her famous’.",letters="ABCDEFGH"),
 ]},
 {"title":"Questions 19–22","instructions":"Complete the summary below. Choose NO MORE THAN TWO WORDS from the passage for each answer.","summary":"Women’s education in 18th-century Europe","kind":"SUMMARY COMPLETION","questions":[
  q(19,"text","During the 18th century, Italy was the only country in Europe to give women the chance to study at university. The most notable of the institutions which opened their doors to women was the University of Bologna. Although it was originally intended to teach the subject of ______,","law","was founded in 1088 as a law school","Bologna was ‘founded in 1088 as a law school’."),
  q(20,"text","many of its most famous women students worked in the field of ______.","science","flourished in various areas of science","Most of the women ‘flourished in various areas of science’."),
  q(21,"text","Laura Bassi was the first woman teacher at the University of Bologna, and as well as teaching her students she also at times addressed people outside the university on the subject of ______.","experimental physics","for over thirty years offered an annual public lecture on experimental physics","Bassi gave a public lecture ‘on experimental physics’ each year."),
  q(22,"text","Of all her studies, Bassi gave least importance to the subject of ______.","literature","She also continued her own studies in literature as well as science, but considered only science as truly valuable","She studied literature but ‘considered only science as truly valuable’."),
 ]},
 {"title":"Questions 23–26","instructions":"Look at the following statements (Questions 23–26) and the list of women scholars below. Match each statement with the correct scholar, A–D.","boxTitle":"List of Women Scholars","box":W,"questions":[
  q(23,"select","She offered tuition to those who could not afford the normal fee.","D","accepted girls into her program without regard for their ability to pay","Dalle Donne accepted girls ‘without regard for their ability to pay’.",letters="ABCD"),
  q(24,"select","Her example helped others to obtain a right she did not have herself.","A","her successors were accorded full professorial privileges without restrictions based on gender","Bassi was not allowed to lecture at the university, but her successors got full privileges.",letters="ABCD"),
  q(25,"select","She devoted a long period of her life to charitable work.","C","abandoned mathematics and the academy to care for the elderly, the poor and the sick until her death in 1799","Agnesi cared for the elderly, poor and sick from 1752 until 1799.",letters="ABCD"),
  q(26,"select","She was put in charge of creating teaching materials.","B","named the anatomy department's chief model maker","Morandi became the department’s ‘chief model maker’.",letters="ABCD"),
 ]}]})
CUR=p3
def o(*xs): return [[chr(65+i),x] for i,x in enumerate(xs)]
SUMBOX=o("branches","fossils","drift","DNA","evolution","Pangea","dispersal","ancestors","continents")
parts.append({"title":"The Value of Research into Mite Harvestmen","subtitle":"","label":"Passage 3","range":"Questions 27–40","hideLabels":True,"paras":p3,"groups":[
 {"title":"Questions 27–32","instructions":"Choose the correct letter, A, B, C or D.","questions":[
  q(27,"mcq","Why is it difficult to find mite harvestmen?","C","The animals respond by turning motionless, making them impossible for even a trained eye to pick out","When they stay still they ‘look like grains of dirt’.",opts=o("they are too small to see with the naked eye.","they can easily be confused with daddy longlegs.","they are hard to distinguish from their surroundings.","they do not exist in large numbers in any one place.")),
  q(28,"mcq","Why are mite harvestmen of interest to Dr Giribet and his colleagues?","D","they carry a record of hundreds of millions of years of geological history","They record geological history, a field other than the study of insects.",opts=o("they have been studied far less than most other species.","they show the effects of climate on the evolution of animals.","they have an unusual relationship with plants and other animals.","they provide evidence relating to a field of study other than insects.")),
  q(29,"mcq","What factor contributed to Wegener’s idea that present-day continents used to form a single landmass?","B","The ocean was too big for the species to have traveled across it on their own","The species could not have crossed such a big ocean.",opts=o("changes in the level of the ocean","the distance that species could travel","the lack of certain fossils on one side of the Atlantic","similarities in living conditions on both sides of the Atlantic")),
  q(30,"mcq","What point is made by the reference to armadillos?","A","When South America and North America connected a few million years ago","Continents that were joined split apart, and others later connected.",opts=o("regions have both separated and become connected.","certain animals could travel longer distances than others.","the oldest species of animals are likely to be found in Africa.","there is a tendency for animals to spread in a particular direction.")),
  q(31,"mcq","Which of the following is stated in the sixth paragraph?","D","Having colonized Hawaii, it branched off from that species, losing its ability to fly","The goose lost the ability to fly after it colonised Hawaii.",opts=o("Hawaii is a habitat that cannot support large birds.","Hawaii is an attractive habitat for certain species of birds.","flightless birds are more likely to become extinct than others.","the Hawaiian goose became flightless after it had reached Hawaii.")),
  q(32,"mcq","Why is evidence from cockroaches of limited value?","A","because they can move quickly from continent to continent","Cockroaches spread too fast, so their history is blurred.",opts=o("they spread too fast.","they multiply too quickly.","they are found in too few places.","they have divided into too many species.")),
 ]},
 {"title":"Questions 33–36","instructions":"Do the following statements agree with the claims of the writer in Reading Passage 3? Choose YES if the statement agrees with the claims of the writer, NO if the statement contradicts the claims of the writer, or NOT GIVEN if it is impossible to say what the writer thinks about this.","kind":"YES / NO / NOT GIVEN","questions":[
  q(33,"mcq","The colonization of Hawaii by geese provides evidence of continental drift.","NO","they must also recognize cases where species have spread for other reasons, such as by crossing great stretches of water","The goose crossed the sea (dispersal); it is not evidence of continental drift.",opts=YN),
  q(34,"mcq","The reason why mite harvestmen don’t exist on Hawaii can be explained.","YES","Harvestmen are not found on young islands like Hawaii, as these types of islands emerged long after the break-up of Pangea","Hawaii emerged long after Pangea broke up, which explains it.",opts=YN),
  q(35,"mcq","The DNA of certain species has evolved more quickly than that of others.","NOT GIVEN","By calculating how quickly the DNA mutated","Mutation rates were calculated, but no species are compared.",opts=YN),
  q(36,"mcq","Dr Boyer’s theory concerning the origins of Florida is widely accepted.","NOT GIVEN","Dr Boyer then began investigating the geological history of Florida","Boyer used recent research; whether her explanation is widely accepted is not said.",opts=YN),
 ]},
 {"title":"Questions 37–40","instructions":"Complete the summary using the list of words, A–I, below.","summary":"The age and evolution of mite harvestmen","boxTitle":"List of Words","box":SUMBOX,"questions":[
  q(37,"select","Some of the first creatures to live on land were the ______ of mite harvestmen.","H","Their ancestors were among the first land animals","Their ‘ancestors were among the first land animals’.",letters="ABCDEFGHI"),
  q(38,"select","Boyer, Giribet and others study differences in the ______ of these insects,","D","from which they extracted DNA","They extracted DNA and studied variations in the genes."  ,letters="ABCDEFGHI"),
  q(39,"select","and trace the development of a number of ______ of the species.","A","the scientists could estimate when lineages branched off","They worked out when lineages ‘branched off’.",letters="ABCDEFGHI"),
  q(40,"select","Their evolution appears to reflect changes in the location of ______. For example, the same type of mite harvestman is found in places that are now far apart but used to form Gondwana, part of a huge landmass.","I","They then compared the harvestmen's evolution to the movements of the continents","Their evolution was compared with the movements of the continents.",letters="ABCDEFGHI"),
 ]}]})
n=sum(len(g["questions"]) for p in parts for g in p["groups"]); assert n==40
nums=[x["n"] for p in parts for g in p["groups"] for x in g["questions"]]; assert nums==list(range(1,41))
T={"id":"mock-02-reading","title":"Full Mock Test 2 · Reading","minutes":60,"parts":parts,"mock":"mock-02","next":"mock-02-writing.html","nextLabel":"Writing"}
open('/home/claude/work/ielts-atlas/js/mock-02-reading-data.js','w').write("window.ENGLISITY_FULL_TEST="+json.dumps(T,ensure_ascii=False)+";\n")
# page from the mock 1 reading page
R='/home/claude/work/ielts-atlas/pages/'
s=open(R+'mock-01-reading.html').read()
s=s.replace('Sydney Opera House, A Unique Golden Textile, Sea Change for Salinity','The unsung sense, The women scientists of Bologna, The Value of Research into Mite Harvestmen')
s=s.replace('Sydney Opera House, A Unique Golden Textile, and Sea Change for Salinity','The unsung sense, The women scientists of Bologna, and The Value of Research into Mite Harvestmen')
assert 'Sydney' not in s
s=s.replace('mock-01','mock-02').replace('Mock Test 1','Mock Test 2').replace('MOCK TEST 1','MOCK TEST 2').replace('mock test 1','mock test 2')
s=s.replace('mock-02-reading-data.js?v=20261127-1','mock-02-reading-data.js?v=20261128-1')
open(R+'mock-02-reading.html','w').write(s)
print("reading ok")
