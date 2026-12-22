"""Reading Passage 2 single test "ART" (owner's text, questions and key, 22 Dec 2026).
Run from anywhere: python3 scripts/gen/p2-dec22/build.py
Builds js/art-data.js and pages/art.html (copied from the current science-and-filmmaking page).

Numbered 14-26 like the other Passage 2 tests (the owner's sheet had 1-13).
Text fixes: a missing question mark in B; "allowed in, it" -> "allowed in; it" in C; "Life- casting" in D;
"with the new are using" -> "with the new art using" in E; "paddy" -> "padded" in F; "intension" -> "intention" in G.
Question fixes: "seven paragraphs A-H" -> eight; grammar of Q15, 16, 17, 19-22, 24, 25, 26 and some options. Answers unchanged.
"""
import json, pathlib
R = pathlib.Path(__file__).resolve().parents[3]

paras = [
 ["A", "When these life-castings were made in the 19th century, no one thought of them as art. But, if critics today can hail Tracey Emin’s unmade bed and the lights going off and on in a gallery as masterpieces of some kind, then shouldn’t these more skillful and profoundly strange works have a greater claim on our attention?"],
 ["B", "Art changes over time; what is art changes, too. Objects intended for devotional, ritualistic or recreational use are re-categorised, by latecomers from another civilisation who no longer respond to these original purposes. Where would New Yorker cartooning be without Lascaux gags in which one bison-painter makes anachronistically “artistic” remarks to another? What also happens is that techniques and crafts judged non-artistic at the time are reassessed."],
 ["C", "In the 19th century, life-casting was to sculpture what photography was to painting; and both were viewed as cheating short-cuts by the senior arts. Their virtues – of speed and unwavering realism – also implied their limitations; they left little or no room for the imagination. For many, life-casting was an insult to the sculptor’s creative gesture; in a famous lawsuit of 1834, a moulder whose mask of the dying Napoleon had been reproduced and sold without his permission, was judged to have no rights in the image – in other words, he was specifically held not to be an artist. Rodin said of life-casting: “It happens fast, but it doesn’t make art.” Others feared that the whole canon of aesthetics might be blown off course if too much nature was allowed in; it would lead art away from its proper pursuit of the ideal."],
 ["D", "Gauguin, at the end of the century, worried about future developments in photography: if ever the process went into colour, what painter would labour away at a likeness with a brush made from squirrel-tail? But painting has proved robust. Photography changed it, of course, just as the novel had to reassess narrative after the arrival of the cinema. But the gap between the senior and junior arts was always narrower than the die-hards implied: painters have always used technical back-up – studio assistants to do the boring bits, cameras lucida and obscura; while apparently lesser crafts involve great skill, thought, preparation, choice, and – depending how we define it – imagination. Life-casting was complex, technical work, as Benjamin Robert Haydon discovered when he poured 250 litres of plaster over his black model Wilson and nearly killed him."],
 ["E", "Time changes our view in another way, too. Each new art movement implies a reassessment of what has gone before; what is done now alters what was done before. In some cases, this is merely self-serving, with the new art using the old to justify itself: Look how all of that points to this; aren’t we clever to be the culmination of all that has gone before? But usually it is a matter of re-alerting the sensibility, reminding us not to take things for granted; every so often we need the aesthetic equivalent of a cataract operation. So there are many items in this show – innocent bit-players back in the last half of the 19th century – which would sit happily nowadays in a commercial or public gallery. Many curators would probably put in for the stunning cast of the hand of a giant from Barnum’s circus."],
 ["F", "The initial impact is on the eye, in the contradiction (which Mueck constantly exploits) between unexpected size and extreme verisimilitude. Next, the human element kicks in: you note that the nails are dirt-encrusted – unless this is the caster’s decorative addition – and the padded fingertips extend far beyond them. (Was the giant an anxious gnawer, or does giantism mean that the flesh simply outgrows the nails?) Then you take in the element of choice, arrangement, art if you like – the neat, pleated, buttoned sleeve end that gives the item balance and variation of texture. This is just a moulded hand, yet the part stands utterly for the whole: and, as an item on public display, it reminds us, slyly, poignantly, of the full-size original who in his time was just as much a victim of gawping. We are not a long way from Degas’s La Petite Danseuse (which, after all, one critic said should be in the Dupuytren pathology museum); though we are nearer to contemporary art that lazily gets called cutting-edge."],
 ["G", "Barthes proclaimed the death of the author, the liberation of the text from authorial intention, and the consequent empowerment of the reader; he announced this, needless to say, in a text written with a particular intention in order to communicate something very specific to a reader. An own goal of Keith Weller proportions. But what doesn’t work for literature works much better for art. Pictures do float free of their creators’ intentions; over time, the “reader” does become more powerful. Few of us can look at a medieval altarpiece as its painter “intended”, we believe too little and aesthetically know too much, so we recreate, we find new fields of pleasure in the work. Equally, the lack of artistic intention of Paul Richer and other forgotten craftsmen who brushed oil on to flesh, who moulded, cast, decorated and primped a century and more ago is now irrelevant."],
 ["H", "What counts is the surviving object and our living response to it. The tests are simple: does it interest the eye, excite the brain, move the mind to reflection, and involve the heart; further, is an apparent level of skill involved? Much currently fashionable art bothers only the eye and briefly the brain; but it fails to engage the mind or the heart. It may, to use the old dichotomy, be beautiful, but it is rarely true to any significant depth. One of the constant pleasures of art is its ability to come at us from an unexpected angle and stop us short in wonder. That is what many of the objects in this show do. The Ataxic Venus doesn’t make Ron Mueck’s Dead Dad any less intense and moving an image; but she does offer herself as a companion, precursor, and, yes, rival."],
]
YNNG = [["YES", ""], ["NO", ""], ["NOT GIVEN", ""]]
mc = lambda *o: [[l, t] for l, t in zip("ABCD", o)]
info = lambda n, p, a, e, why: {"n": n, "type": "select", "letters": "ABCDEFGH", "p": p, "a": a, "para": a, "e": e, "why": why}
yn = lambda n, p, a, para, e, why: {"n": n, "type": "mcq", "opts": YNNG, "p": p, "a": a, "para": para, "e": e, "why": why}

# Words the online dictionary misses or explains badly here (names, compounds, special uses). Keys are lower case.
glossary = {
 "life-casting": "making an exact copy of a living person’s body or face by covering it with plaster",
 "life-castings": "exact plaster copies made directly from a living person’s body or face",
 "emin": "Tracey Emin, a British artist. Her work “My Bed” (1998) was her own unmade bed shown in a gallery",
 "tracey": "Tracey Emin, a British artist known for “My Bed”",
 "lascaux": "caves in France famous for their prehistoric paintings of animals",
 "bison-painter": "a joke name for a prehistoric person who painted animals such as bison on cave walls",
 "short-cuts": "quicker and easier ways of doing something, often with a worse result",
 "moulder": "a person who makes moulds and casts, here in plaster",
 "canon": "the generally accepted set of rules or great works in a subject",
 "rodin": "Auguste Rodin (1840–1917), a famous French sculptor",
 "gauguin": "Paul Gauguin (1848–1903), a French painter",
 "squirrel-tail": "hair from a squirrel’s tail, used to make fine paintbrushes",
 "die-hards": "people who refuse to change their old opinions",
 "back-up": "help or support",
 "lucida": "camera lucida: a device that lets an artist see an image on the paper and draw around it",
 "obscura": "camera obscura: a dark box or room where an image of the outside appears on a surface, so it can be copied",
 "haydon": "Benjamin Robert Haydon (1786–1846), a British painter",
 "self-serving": "done only to help yourself",
 "re-alerting": "making something awake and attentive again",
 "bit-players": "people or things with only a small, unimportant part",
 "cataract": "an eye problem that makes sight cloudy. The writer means that new art helps us see clearly again",
 "barnum": "P. T. Barnum (1810–1891), an American showman who ran a famous circus",
 "mueck": "Ron Mueck, a sculptor who makes extremely realistic human figures, much bigger or smaller than real life",
 "verisimilitude": "the quality of looking real or true",
 "dirt-encrusted": "covered with a hard layer of dirt",
 "gnawer": "someone who keeps biting something, here their own nails",
 "giantism": "a condition that makes a person grow unusually large (also called gigantism)",
 "gawping": "staring at someone in a rude or stupid way",
 "degas": "Edgar Degas (1834–1917), a French artist known for his dancers",
 "danseuse": "French for a female dancer. “La Petite Danseuse” is a sculpture of a young ballet dancer by Degas",
 "dupuytren": "a medical museum in Paris that showed bodies and models affected by disease",
 "cutting-edge": "very new and modern",
 "barthes": "Roland Barthes (1915–1980), a French writer and thinker who wrote the essay “The Death of the Author”",
 "authorial": "of the author; coming from the writer",
 "goal": "an “own goal” is a mistake that harms the person who makes it",
 "altarpiece": "a painting or carving placed behind the altar in a church",
 "richer": "Paul Richer (1849–1933), a French doctor and sculptor",
 "primped": "made neat and attractive with small changes",
 "dichotomy": "a division into two opposite things, here beauty and truth",
 "ataxic": "having ataxia, an illness that makes it hard to control movement. The “Ataxic Venus” is a cast of a woman who had it",
}
test = {
 "glossary": glossary,
 "id": "passage-art", "title": "ART", "minutes": 20, "back": "passage-2.html", "backLabel": "Passage 2 tests",
 "parts": [{
  "title": "ART", "subtitle": "Life-Casting and Art", "label": "Passage 2", "range": "Questions 14–26", "paras": paras,
  "groups": [
   {"title": "Questions 14–18", "kind": "MATCHING INFORMATION",
    "instructions": "Reading Passage 2 has eight paragraphs, A–H. Which paragraph contains the following information? Choose the correct letter, A–H.",
    "questions": [
     info(14, "technicians doing the boring work", "D", "painters have always used technical back-up – studio assistants to do the boring bits", "‘Technicians’ are the ‘studio assistants’ (technical back-up), who ‘do the boring bits’ for painters."),
     info(15, "a trial about a famous figure’s mask in the 19th century", "C", "in a famous lawsuit of 1834, a moulder whose mask of the dying Napoleon had been reproduced and sold without his permission, was judged to have no rights in the image", "The ‘trial’ is the ‘famous lawsuit of 1834’, and the ‘famous figure’ is Napoleon."),
     info(16, "a claim about whether the creator’s intention matters in art", "G", "Pictures do float free of their creators’ intentions", "Paragraph G argues that what the creator intended stops mattering in art over time. It even calls the craftsmen’s lack of artistic intention ‘now irrelevant’."),
     info(17, "how to assess a work of art", "H", "The tests are simple: does it interest the eye, excite the brain, move the mind to reflection, and involve the heart", "‘How to assess’ = ‘the tests’. The writer lists the questions to ask about any work."),
     info(18, "a detailed description of an earlier work", "F", "the neat, pleated, buttoned sleeve end that gives the item balance and variation of texture", "Paragraph F describes the 19th-century cast of the giant’s hand closely: its size, nails, fingertips and sleeve. Paragraph E only mentions the hand."),
    ]},
   {"title": "Questions 19–24", "kind": "YES / NO / NOT GIVEN",
    "instructions": "Do the following statements agree with the views of the writer in Reading Passage 2? Choose YES if the statement agrees with the views of the writer, NO if the statement contradicts the views of the writer, or NOT GIVEN if it is impossible to say what the writer thinks about this.",
    "questions": [
     yn(19, "The purpose of artistic objects changes as time passes.", "YES", "B", "Objects intended for devotional, ritualistic or recreational use are re-categorised, by latecomers from another civilisation who no longer respond to these original purposes.", "Things made for worship, ritual or play are later seen as art, because people ‘no longer respond to these original purposes’."),
     yn(20, "In the 19th century, people appreciated the speed and realism of life-casting.", "NO", "C", "both were viewed as cheating short-cuts by the senior arts", "Speed and realism did not win it respect: life-casting was seen as a ‘cheating short-cut’ that left little room for imagination, and for many it was ‘an insult’."),
     yn(21, "Rodin indicated that a slower pace would improve the artistic quality of casting.", "NOT GIVEN", "C", "It happens fast, but it doesn’t make art.", "Rodin says casting is fast and is not art. He does not say that working more slowly would make it better."),
     yn(22, "The importance of painting declined as photography developed.", "NO", "D", "But painting has proved robust.", "‘Robust’ means strong: photography changed painting, but painting did not lose its place."),
     yn(23, "Life-casting requires less skill and costs less than painting.", "NOT GIVEN", "D", "apparently lesser crafts involve great skill, thought, preparation, choice", "The writer says such crafts need great skill, but never compares the amount of skill with painting, and cost is not mentioned at all."),
     yn(24, "The emergence of new art makes people think about the meaning of art again.", "YES", "E", "Each new art movement implies a reassessment of what has gone before", "‘Reassessment’ means judging something again: each new movement makes us look at earlier art in a new way."),
    ]},
   {"title": "Questions 25–26", "kind": "MULTIPLE CHOICE", "instructions": "Choose the correct letter, A, B, C or D.",
    "questions": [
     {"n": 25, "type": "mcq", "p": "Why does the hand of the giant from Barnum’s circus attract people’s attention in the first place?", "opts": mc("its details and human element", "its size and realism", "its texture and colour", "its imagination and intuition"), "a": "B", "para": "F", "e": "The initial impact is on the eye, in the contradiction (which Mueck constantly exploits) between unexpected size and extreme verisimilitude.", "why": "‘In the first place’ = ‘the initial impact’, and ‘verisimilitude’ means looking real. The human element (A) only comes ‘next’, and texture is noticed after that."},
     {"n": 26, "type": "mcq", "p": "What does judging whether an object is “art” depend on?", "opts": mc("the status of the audience", "whether it is new or old", "how long it lasts", "the public’s response"), "a": "D", "para": "H", "e": "What counts is the surviving object and our living response to it.", "why": "What matters is ‘our living response’: how the object affects the eye, brain, mind and heart of the people who see it."},
    ]},
  ]}]}

P = dict(paras); ns = []
import re
words = {re.sub(r"[’']s$", "", w.lower()) for t in P.values() for w in re.findall(r"[^\W\d_]+(?:['’\-][^\W\d_]+)*", t)}
assert not (set(glossary) - words), set(glossary) - words
for g in test["parts"][0]["groups"]:
    for q in g["questions"]:
        assert q["e"] in P[q["para"]], q["n"]
        assert q["a"] in (q.get("letters") or [o[0] for o in q["opts"]]), q["n"]
        ns.append(q["n"])
assert ns == list(range(14, 27))
key = [q["a"] for g in test["parts"][0]["groups"] for q in g["questions"]]
assert key == "D C G H F|YES|NO|NOT GIVEN|NO|NOT GIVEN|YES|B|D".replace(" ", "|", 4).split("|"), key  # the owner's key
(R / "js/art-data.js").write_text("// Reading Passage 2 single test (owner, 22 Dec). Built by scripts/gen/p2-dec22/build.py.\nwindow.ENGLISITY_FULL_TEST = " + json.dumps(test, ensure_ascii=False, indent=1) + ";\n", encoding="utf-8")

s = (R / "pages/science-and-filmmaking.html").read_text(encoding="utf-8")
for a, b in [
 ("Passage 3 practice: Science and Filmmaking. 14 questions (27–40)", "Passage 2 practice: ART (Life-Casting and Art). 13 questions (14–26)"),
 ("Science and Filmmaking — IELTS Reading Passage 3 practice", "ART — IELTS Reading Passage 2 practice"),
 ("pages/science-and-filmmaking", "pages/art"),
 ("READING · PASSAGE 3", "READING · PASSAGE 2"),
 ('<h1 id="modeTitle">Science and Filmmaking</h1>', '<h1 id="modeTitle">ART</h1>'),
 ("Reading Passage 3 · 14 questions (27–40) · 20 minutes. How computer scientists won an Oscar. Multiple choice, YES / NO / NOT GIVEN and summary completion with a word list.",
  "Reading Passage 2 · 13 questions (14–26) · 20 minutes. Can a plaster copy of a real body be art? Matching information, YES / NO / NOT GIVEN and multiple choice."),
 ("science-and-filmmaking-data.js?v=20261213-1", "art-data.js?v=20261222-1"),
 ("0 of 14 answered", "0 of 13 answered"),
]:
    assert a in s, a
    s = s.replace(a, b)
assert "ilmmaking" not in s and "Passage 3" not in s
(R / "pages/art.html").write_text(s, encoding="utf-8")
print("ART: 13 questions OK")
