import json,re
P1=open('/home/claude/work/ielts-atlas/content-staging/mock-01/reading/passage1.txt').read()
P3=open('/home/claude/work/ielts-atlas/content-staging/mock-01/reading/passage3.txt').read()
def paras(txt):
    out=[]
    for line in txt.splitlines():
        m=re.match(r'^([A-K]) (.+)$',line.strip())
        if m: out.append([m.group(1),m.group(2)])
    return out
p1=paras(P1); p3=paras(P3)
p3=[[k,v.replace('radiomagnetics','radiometrics')] for k,v in p3]
p2=[
["A","A rare textile made from the silk of more than a million wild spiders has been on display at the American Museum of Natural History in New York City. To produce this golden cloth, 70 people spent four years collecting golden orb spiders from telephone poles in Madagascar, while another dozen workers carefully extracted about 80 feet of silk filament from each of the arachnids. The resulting 11-foot by 4-foot textile is the only large piece of cloth made from natural spider silk existing in the world today."],
["B","Spider silk is very elastic and strong compared with steel or Kevlar, said textile expert Simon Peers, who co-led the project. Kevlar is a lightweight synthetic fabric which is chemically related to nylon. It is very tough and durable and used in bullet-proof vests. Kevlar is also resistant to wear, tear, and heat and has absolutely no melting point. But the tensile strength of spider silk is even greater than Kevlar’s aramid filaments, and greater than that of high-grade steel. Most importantly, spider silk is extremely lightweight: a strand of spider silk long enough to circle the Earth would weigh less than 500 grams (18 oz). Spider silk is also especially ductile, able to stretch up to 140 percent of its length without breaking. It can hold its strength below −40°C. This gives it a very high toughness, which equals that of commercial fibres."],
["C","Researchers have long been intrigued by the unique properties of spider silk. Unfortunately, spider silk is extremely hard to mass-produce. Unlike silkworms, which are easy to raise in captivity, spiders have a habit of chomping off each other’s heads when housed together. According to Peers, there is scientific research going on all over the world right now trying to replicate the tensile properties of spider silk and apply it to all sorts of areas in medicine and industry, but no one up until now has succeeded in replicating 100 percent of the properties of natural spider silk."],
["D","Peers came up with the idea of weaving spider silk after learning about the French missionary Jacob Paul Camboue, who worked with spiders in Madagascar during the 1880s and 1890s. Camboue built a small, hand-driven machine to extract silk from up to 24 spiders at once, without harming them. The spiders were temporarily restrained, their silk extracted, and then let go. Peers managed to build a replica of this 24-spider silking machine that was used at the turn of the century, said Nicholas Godley, who co-led the project with Peers. As an experiment, the pair collected an initial batch of about 20 spiders. ‘When we stuck them in the machine and started turning it, lo and behold, this beautiful gold-coloured silk started coming out,’ Godley said."],
["E","But to make a textile of any significant size, the silk experts had to drastically scale up their plan. Fourteen thousand spiders yield about an ounce of silk, Godley said, and the textile weighs about 2.6 pounds. The numbers are overwhelming. To get as much silk as they needed, Godley and Peers began hiring dozens of spider handlers to collect wild arachnids and carefully harness them to the silk-extraction machine. ‘We had to find people who were willing to work with spiders,’ Godley said, ‘because they bite.’ By the end of the project, Godley and Peers extracted silk from more than 1 million female golden orb spiders, which are abundant throughout Madagascar and known for the rich golden colour of their silk. Because the spiders only produce silk during the rainy season, workers collected all the spiders between October and June. Then an additional 12 people used hand-powered machines to extract the silk and weave it into 96-filament thread. Once the spiders had been silked, they were released back into the wild, where Godley said it takes them about a week to regenerate their silk. ‘We can go back and re-silk the same spiders,’ he said. ‘It’s like the gift that never stops giving.’"],
["F","Of course, spending four years to produce a single textile of spider silk isn’t very practical for scientists trying to study the properties of spider silk, or companies that want to manufacture the fabric for use as a biomedical product, or an alternative to Kevlar armour. Several groups have tried inserting spider genes into bacteria or even cows and goats to produce silk, but so far, the attempts have been only moderately successful. Part of the reason it’s so hard to generate spider silk in the lab is that it starts out as a liquid protein that’s produced by a special gland in the spider’s abdomen. Using their spinneret, spiders apply force to rearrange the protein’s molecular structure and transform it into solid silk. ‘When we talk about a spider spinning silk, we’re talking about a transformation from liquid to solid,’ said spider silk expert Todd Blackledge of the University of Akron, Ohio, US, who was not involved in creating the textile. ‘Scientists simply can’t replicate the efficiency with which a spider produces silk. Every year we’re getting closer and closer to being able to mass-produce it, but we’re not there yet.’ For now, it seems we’ll have to be content with one incredibly beautiful cloth, graciously provided by more than a million spiders."],
]
P3_SUB="One of the most serious problems facing Australian farmers is an increase in the salt content in the soil. However, there are new weapons emerging in the fight against salinity."
TF=[["TRUE",""],["FALSE",""],["NOT GIVEN",""]]
def mcq(n,p,a,para,e,why,opts=TF): return {"n":n,"type":"mcq","p":p,"opts":opts,"a":a,"para":para,"e":e,"why":why}
def txt(n,p,a,para,e,why,alts=None):
    q={"n":n,"type":"text","p":p,"a":a,"para":para,"e":e,"why":why}
    if alts: q["alts"]=alts
    return q
def sel(n,p,a,para,e,why,letters=None,choices=None):
    q={"n":n,"type":"select","p":p,"a":a,"para":para,"e":e,"why":why,"letters":letters or ""}
    if choices: q["choices"]=choices
    return q
parts=[]
parts.append({"title":"Sydney Opera House","subtitle":"","label":"Passage 1","range":"Questions 1–13","paras":p1,"groups":[
 {"title":"Questions 1–7","instructions":"Do the following statements agree with the information given in Reading Passage 1? Choose TRUE if the statement agrees with the information, FALSE if the statement contradicts the information, or NOT GIVEN if there is no information on this.","kind":"TRUE / FALSE / NOT GIVEN","questions":[
  mcq(1,"Utzon was famous for his work before he designed the Opera House.","FALSE","B","won by Jørn Utzon, a relatively little-known architect from Denmark","He was ‘relatively little-known’, not famous."),
  mcq(2,"Utzon’s design was favoured by the four judges of the competition from the beginning.","FALSE","B","He looked through their rejected entries and stopped at the Utzon design","The other judges had rejected it; only Saarinen picked it out later."),
  mcq(3,"Utzon’s knowledge of boats gave him the idea for parts of the Opera House.","TRUE","C","His early exposure to shipbuilding provided the inspiration for the design of the roof","His shipbuilding background inspired the roof."),
  mcq(4,"Utzon was impressed by the opera houses he had seen in Mexico.","NOT GIVEN","C","From his travels to Mexico, he had the idea of placing his building on a wide horizontal platform.","Mexico gave him the platform idea; opera houses in Mexico are not mentioned."),
  mcq(5,"Utzon changed his designs in the 1960s after construction began.","TRUE","D","Construction of the platform began in 1959, and throughout the early 1960s Utzon amended his original designs","Construction began in 1959 and he amended the designs in the early 1960s."),
  mcq(6,"Seidler defended Utzon’s role as architect.","TRUE","E","there were protests through the streets led by prominent architect Harry Seidler and others, demanding Utzon be reinstated as architect","Seidler led protests demanding Utzon be reinstated."),
  mcq(7,"Utzon went back to Australia in 1973 for the opening of the Opera House.","FALSE","E","He never returned","Utzon left in 1966 and never returned."),
 ]},
 {"title":"Questions 8–13","instructions":"Complete the notes below. Choose ONE WORD AND/OR A NUMBER from the passage for each answer.","summary":"Sydney Opera House","kind":"NOTE COMPLETION","questions":[
  txt(8,"Final cost: $______","102 million","E","having cost $102 million","The Opera House was completed in 1973, having cost $102 million.",["102","102,000,000","102000000","$102 million"]),
  txt(9,"Construction: over a million tiles from ______","Sweden","G","tiles manufactured in a factory in Sweden","The tiles were made in a factory in Sweden."),
  txt(10,"Construction: ______ from Australia covering the outside walls","granite","G","the building's exterior is mostly clad with granite quarried in Australia","The exterior is clad with Australian granite."),
  txt(11,"Use: ______ performing arts companies have their home base at the Opera House","four","H","including the four resident companies","There are four resident companies.",["4"]),
  txt(12,"Outside: a large ______ at the foot of a wide staircase","forecourt","I","There is a sizeable outdoor forecourt from which people ascend to the main entrance.","The steps lead up from a sizeable forecourt."),
  txt(13,"Alterations: openings made the ______ visible from foyers","harbour","J","enabled theatre patrons to see the harbour for the first time from the theatre foyers","The new openings let patrons see the harbour from the foyers.",["harbor"]),
 ]}]})
H=[["i","Experimenting with an old idea"],["ii","Life cycle of Madagascar spiders"],["iii","Advances in the textile industry"],["iv","Resources needed to meet the project’s demands"],["v","The physical properties of spider silk"],["vi","A scientific analysis of spider silk"],["vii","A unique work of art"],["viii","Importance of the silk textile market"],["ix","Difficulties of raising spiders in captivity"]]
ch=[[k,k] for k,_ in H]
parts.append({"title":"A Unique Golden Textile","subtitle":"A two-man project to use spider silk is achieved after four years","label":"Passage 2","range":"Questions 14–26","paras":p2,"groups":[
 {"title":"Questions 14–19","instructions":"Reading Passage 2 has six paragraphs, A–F. Choose the correct heading for each paragraph from the list of headings below.","kind":"MATCHING HEADINGS","boxTitle":"List of Headings","box":H,"questions":[
  sel(14,"Paragraph A","vii","A","The resulting 11-foot by 4-foot textile is the only large piece of cloth made from natural spider silk existing in the world today.","The cloth is the only one of its kind: a unique work of art.",choices=ch),
  sel(15,"Paragraph B","v","B","Spider silk is very elastic and strong compared with steel or Kevlar","The paragraph describes strength, weight and stretch: physical properties.",choices=ch),
  sel(16,"Paragraph C","ix","C","spiders have a habit of chomping off each other’s heads when housed together","Spiders kill each other when kept together, so they are hard to raise.",choices=ch),
  sel(17,"Paragraph D","i","D","Peers managed to build a replica of this 24-spider silking machine","They rebuilt a machine from the 1880s–90s: an old idea.",choices=ch),
  sel(18,"Paragraph E","iv","E","the silk experts had to drastically scale up their plan","They needed a million spiders and dozens of workers: the resources the project demanded.",choices=ch),
  sel(19,"Paragraph F","vi","F","it starts out as a liquid protein that’s produced by a special gland in the spider’s abdomen","The paragraph explains scientifically how silk is made.",choices=ch),
 ]},
 {"title":"Questions 20–23","instructions":"Match each statement with the correct researcher, A–C. NB You may use any letter more than once.","boxTitle":"List of Researchers","box":[["A","Simon Peers"],["B","Nicholas Godley"],["C","Todd Blackledge"]],"questions":[
  sel(20,"It takes a tremendous number of spiders to make a small amount of silk.","B","E","Fourteen thousand spiders yield about an ounce of silk, Godley said","Godley says 14,000 spiders give only an ounce of silk.","ABC"),
  sel(21,"Scientists want to use the qualities of spider silk for medical purposes.","A","C","According to Peers, there is scientific research going on all over the world right now trying to replicate the tensile properties of spider silk and apply it to all sorts of areas in medicine and industry","Peers says research aims to apply spider silk in medicine.","ABC"),
  sel(22,"Scientists are making some progress in their efforts to manufacture spider silk.","C","F","Every year we’re getting closer and closer to being able to mass-produce it","Blackledge says scientists are getting closer every year.","ABC"),
  sel(23,"Spider silk compares favourably to materials known for their strength.","A","B","Spider silk is very elastic and strong compared with steel or Kevlar, said textile expert Simon Peers","Peers compares spider silk with steel and Kevlar.","ABC"),
 ]},
 {"title":"Questions 24–26","instructions":"Complete the summary below. Choose ONE WORD ONLY from the passage for each answer.","summary":"Producing spider silk in the lab","questions":[
  txt(24,"Some researchers have tried to grow silk by introducing genetic material into ______ and some animals.","bacteria","F","Several groups have tried inserting spider genes into bacteria or even cows and goats","Spider genes were inserted into bacteria, cows and goats."),
  txt(25,"The silk comes from a liquid protein made in a ______ inside the spider’s body.","gland","F","a liquid protein that’s produced by a special gland in the spider’s abdomen","The protein is made in a gland in the abdomen."),
  txt(26,"When a spider spins silk, it causes a ______ that turns this liquid into solid silk.","transformation","F","we’re talking about a transformation from liquid to solid","Spinning is ‘a transformation from liquid to solid’."),
 ]}]})
U=[["A","can help farmers choose the best location for plants"],["B","can show the composition of the top layer of the ground"],["C","can detect how far below ground the salt is"],["D","can determine how old the salt is in a particular area"]]
parts.append({"title":"Sea Change for Salinity","subtitle":P3_SUB,"label":"Passage 3","range":"Questions 27–40","paras":p3,"groups":[
 {"title":"Questions 27–33","instructions":"Reading Passage 3 has eight sections, A–H. Which section contains the following information? NB You may use any letter more than once.","kind":"MATCHING INFORMATION","questions":[
  sel(27,"a prediction of the future risk of salt to water supplies","E","E","the waters of Australia’s Murray River will regularly exceed the World Health Organisation’s salt limits for drinking water","Section E predicts the Murray River will exceed drinking-water salt limits by 2050.","ABCDEFGH"),
  sel(28,"the reason why technologies must be combined to be effective","H","H","Individually, these technologies only gave clues to what was going on underground.","Alone they give only clues; together they show far more.","ABCDEFGH"),
  sel(29,"a reference to the recent improvements in the accuracy of airborne electromagnetics","B","B","the past two years have seen a major development in its precision and powers of detection","Section B mentions recent gains in precision.","ABCDEFGH"),
  sel(30,"the organisation of concerned farmers into an official body","C","C","established a government-funded ‘Landcare’ group","The farmers set up a government-funded Landcare group.","ABCDEFGH"),
  sel(31,"the estimated length of time salinity is likely to be a problem","E","E","Defeating this assault may take centuries, not decades.","It may take centuries to defeat salinity.","ABCDEFGH"),
  sel(32,"a summary of stages in a proposed plan of action to combat the salt problem","H","H","locate salt stores, identify how saline they are, look at man-made and natural changes to the landscape that may cause it to mobilise, and then predict where it will head to","Section H lists the steps: locate, identify, look at changes, predict, then model and test.","ABCDEFGH"),
  sel(33,"the possibility that current re-vegetation practices are a waste of time","B","B","the hard work now underway of planning and tree-planting on the surface may be rendered ineffective","Tree-planting may be ‘rendered ineffective’.","ABCDEFGH"),
 ]},
 {"title":"Questions 34–36","instructions":"Match each technique with the correct use, A–D.","boxTitle":"List of Uses","box":U,"questions":[
  sel(34,"Electromagnetic surveys","B","F","Electromagnetic surveys measure the electrical conductivity of soil to reveal the distribution of salt and the nature and variability of the regolith","They reveal the regolith: the top layer of weathered rock and sediment.","ABCD"),
  sel(35,"Radiometric analysis","A","G","help determine where to plant particular crop species to tackle the problem","Radiometrics helps decide where to plant crops.","ABCD"),
  sel(36,"Airborne electromagnetics","C","H","to take ‘slices’ of the landscape at depths of five metres, ten metres, fifteen metres and so on, to determine where salt may be stored at depth","It shows the depth at which salt is stored.","ABCD"),
 ]},
 {"title":"Questions 37–40","instructions":"Choose the correct letter, A, B, C or D.","questions":[
  mcq(37,"What link does the writer make between salt and gold?","C","A","A suite of high technologies used by geologists to see underground and prospect for gold and minerals is now being used to pinpoint the presence of salt","The technology used to find gold is now used to find salt.",[["A","They can both be found in the same locations."],["B","Both have been found to have an impact on the landscape."],["C","The same techniques can be used to find both."],["D","Neither are present in mountainous areas."]]),
  mcq(38,"What is the ‘process’ referred to in Section B?","B","B","salt can still sneak past and erupt, following one of the ancient river channels formed millions of years ago","The process is salt moving underground along ancient channels.",[["A","the killing of vegetation by salt"],["B","salt’s ability to travel below ground"],["C","the ability of trees to decrease salt levels"],["D","the detection of salt by tracing other minerals"]]),
  mcq(39,"According to Angus Howell, one problem in the fight against salinity is that","C","D","How do you introduce the land-use changes that are needed when people still need to make a living?","Changing land use could cost farmers their income.",[["A","not enough farmers are concerned about the fight."],["B","farmers’ requests for help have been ignored."],["C","some possible measures may cause farmers to lose income."],["D","the government has not provided farmers with sufficient financial support."]]),
  mcq(40,"Which of the following best describes the writer’s view of the salinity problem in Australia?","A","A","the deadly salt that is stealthily killing so much of the Australian landscape","The writer describes salt as a hidden, stealthy enemy throughout.",[["A","Farmers are fighting an enemy that moves secretly and hides well."],["B","Farmers have been able to contain this enemy in a small area."],["C","Farmers have already had significant success in fighting this problem."],["D","Farmers need to form more organised groups to solve this problem."]]),
 ]}]})
T={"id":"mock-01-reading","title":"Full Mock Test 1 · Reading","minutes":60,"parts":parts}
# checks: evidence must appear exactly in its paragraph; 40 questions
n=0
for p in parts:
    d=dict(p["paras"])
    for g in p["groups"]:
        for q in g["questions"]:
            n+=1
            if q["e"] not in d[q["para"]]: q["e"]=q["e"].replace("’","'").replace("‘","'")
            assert q["e"] in d[q["para"]], (q["n"], q["e"][:60])
assert n==40, n
open('/home/claude/work/ielts-atlas/js/mock-01-reading-data.js','w').write("window.ENGLISITY_FULL_TEST="+json.dumps(T,ensure_ascii=False)+";\n")
print("ok", n, [len(p["paras"]) for p in parts])
