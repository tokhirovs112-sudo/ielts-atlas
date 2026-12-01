"""Build pages/listening-test-04.html from the current Mock 03 page (keeps all site-wide fixes)."""
import sys, re, json, html

repo = sys.argv[1]
key_file = sys.argv[2]  # JSON with key / pairs / evidence
data = json.load(open(key_file, encoding="utf-8"))
key = {int(k): v for k, v in data["key"].items()}
pairs = {int(k): v for k, v in data["pairs"].items()}
evidence = {int(k): v for k, v in data["evidence"].items()}

src = open(f"{repo}/pages/listening-test-03.html", encoding="utf-8").read()
E = html.escape

def cell_q(n):
    return (f'<div class="q" id="question-{n}" data-n="{n}"><label class="inline-answer" for="a{n}">{n}</label>'
            f'<input id="a{n}" autocomplete="off" aria-label="Answer {n}"></div>')

def text_q(n, before="", after=""):
    return (f'<div class="q" id="question-{n}" data-n="{n}"><label for="a{n}">{n}.</label> '
            + before + f'<input id="a{n}" autocomplete="off" aria-label="Answer {n}">' + after + "</div>")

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

def choose_many(first, count, question, options):
    nums = list(range(first, first + count))
    word = {2: "TWO", 3: "THREE"}[count]
    markers = "".join(f'<div class="q part-three-answer-marker" id="question-{n}" data-n="{n}"><strong>{n}.</strong></div>' for n in nums)
    boxes = "".join(
        f'<label class="part-three-checkbox-option"><input class="pair-choice-input" type="checkbox" data-pair="{first}" value="{l}"><span><b>{l}</b> {E(t)}</span></label>'
        for l, t in options)
    return (f'<h3>Questions {nums[0]}–{nums[-1]}</h3><p><em>Choose <strong>{word}</strong> letters.</em></p>'
            f'<p><strong>{E(question)}</strong></p><div class="part-three-answer-markers">{markers}</div>'
            f'<div class="part-three-choice-box"><div class="part-three-checkbox-options">{boxes}</div>'
            f'<p class="part-three-help" id="pairStatus-{first}" aria-live="polite">0 of {count} selected.</p></div>')

def line(n, before, after=""):
    return (f'<div class="q part-four-line" id="question-{n}" data-n="{n}"><label for="a{n}"><strong>{n}.</strong> {before}</label>'
            f'<input id="a{n}" autocomplete="off" aria-label="Answer {n}" placeholder="Your answer">'
            + (f"<span>{after}</span>" if after else "") + "</div>")

def fact(t):
    return f'<p class="notes-fact">• {t}</p>'

def section(i, inner):
    hidden = "" if i == 1 else " hidden"
    return (f'<section class="panel section-panel" id="section-{i}"{hidden}><div class="section-heading">'
            f'<h2>Section {i} · Questions {i*10-9}–{i*10}</h2></div>{inner}</section>')

# ---------------- Part 1 ----------------
p1 = (
    '<div class="question-content">'
    '<h3>Questions 1–6</h3><p><strong>Complete the table below.</strong></p>'
    '<p><em>Write <strong>ONE WORD AND/OR A NUMBER</strong> for each answer.</em></p>'
    '<h3>BEECHEN FESTIVAL</h3><div class="table-scroll">'
    '<table class="club-table"><thead><tr><th>Date</th><th>Time</th><th>Activity</th><th>Place</th><th>Comments</th></tr></thead><tbody>'
    f'<tr><th>June 19th</th><td>7 p.m.</td><td><em>Example:</em> Concert</td><td>the {cell_q(1)}</td><td></td></tr>'
    f'<tr><th>June 20th</th><td>{cell_q(2)} p.m.</td><td>tour</td><td>meet at the {cell_q(3)}</td><td>includes a visit to an old flour mill</td></tr>'
    f'<tr><th>June 21st</th><td>all day</td><td>{cell_q(4)} competition</td><td>Beechen Community Centre</td><td>bring a {cell_q(5)}</td></tr>'
    f'<tr><th>June 21st</th><td>evening</td><td>fireworks</td><td>by the {cell_q(6)}</td><td></td></tr>'
    '</tbody></table></div>'
    '<h3>Questions 7–10</h3><p><strong>Complete the notes below.</strong></p>'
    '<p><em>Write <strong>ONE WORD AND/OR A NUMBER</strong> for each answer.</em></p><div class="notes-list">'
    + text_q(7, "This year, activities end by ", " p.m.")
    + text_q(8, "There won’t be any ", " in the town centre this year.")
    + text_q(9, "The festival’s web address is www.", ".com")
    + text_q(10, "Festival organisers would like to receive ", " online.")
    + "</div></div>"
)

# ---------------- Part 2 ----------------
p2 = (
    '<div class="question-content part-three-content">'
    '<h3>Questions 11–14</h3><p><em>Choose the correct letter, <strong>A, B or C</strong>.</em></p>'
    '<h3>WALKING HOLIDAY</h3><div class="part-three-mcqs">'
    + mcq(11, "Approximately how many passengers does the ferry hold?", [("A", "160"), ("B", "600"), ("C", "2000")])
    + mcq(12, "Which items should the tourists pack in a separate bag?", [("A", "food"), ("B", "reading material"), ("C", "medicines")])
    + mcq(13, "The hostel in La Vega de Liébana has", [("A", "good washing facilities."), ("B", "a games room."), ("C", "a number of single bedrooms.")])
    + mcq(14, "Residents at the hostel are not allowed to", [("A", "take furniture out of the hostel building."), ("B", "enter the hostel after a certain time."), ("C", "smoke in the hostel gardens.")])
    + "</div>"
    '<h3>Questions 15–17</h3><p><strong>Complete the notes below.</strong></p>'
    '<p><em>Write <strong>NO MORE THAN THREE WORDS</strong> for each answer.</em></p>'
    '<h3>Clothes and equipment</h3><div class="notes-list"><h4 class="notes-subhead">Bring:</h4>'
    + fact("boots with thick soles")
    + text_q(15, "spare ")
    + fact("light waterproofs")
    + text_q(16, "suncream: strength – ")
    + text_q(17, "a ", " folder for map, etc.")
    + "</div>"
    + choose_many(18, 3, "Which THREE of the following features of the area in Spain does the speaker talk about?",
                  data["options_18"])
    + "</div>"
)

# ---------------- Part 3 ----------------
p3 = (
    '<div class="question-content part-three-content">'
    '<h3>Questions 21–24</h3><p><em>Choose the correct letter, <strong>A, B or C</strong>.</em></p>'
    '<h3>PEER ASSESSMENT</h3><div class="part-three-mcqs">'
    + mcq(21, "Sally says many students see peer assessment as", [("A", "a way for tutors to save time."), ("B", "a useful learning tool."), ("C", "a valuable form of assessment.")])
    + mcq(22, "What do Steve and Sally agree is an advantage of peer assessment?", [("A", "It is more reliable than self-assessment."), ("B", "It increases students’ self-awareness."), ("C", "It builds rapport between students.")])
    + mcq(23, "If the peer-assessment marks seem incorrect,", [("A", "students should mark the assignments again."), ("B", "the tutor should check those assignments."), ("C", "the marking criteria should be rewritten.")])
    + mcq(24, "How were the presentations in the research project marked?", [("A", "Students and lecturers marked all the presentations."), ("B", "Students chose which presentations they wanted to mark."), ("C", "Lecturers marked a selection of presentations.")])
    + "</div>"
    '<h3>Questions 25–30</h3><p><strong>How did the following categories of student markers compare with the rest of the group when marking student presentations?</strong></p>'
    '<p>Choose the correct letter, <strong>A, B or C</strong>, next to Questions 25–30.</p>'
    '<div class="feature-options"><strong>Options</strong><div class="feature-option-grid">'
    '<span><b>A</b> They gave higher marks.</span><span><b>B</b> They gave lower marks.</span><span><b>C</b> Their marks were not significantly different.</span>'
    '</div></div><div class="matching-list">'
    + "".join(select_q(25 + i, name, "ABC") for i, name in enumerate([
        "Male students marking female presenters", "Female students marking male presenters",
        "Female students marking female presenters", "Younger students marking older presenters",
        "Students marking presenters from a different university", "Students who had helped set criteria"]))
    + "</div></div>"
)

# ---------------- Part 4 ----------------
p4 = (
    '<div class="question-content part-four-content">'
    '<h3>Questions 31–40</h3><p><strong>Complete the notes below.</strong></p>'
    '<p><em>Write <strong>ONE WORD ONLY</strong> for each answer.</em></p>'
    '<h3>BISLAMA – THE PIDGIN ENGLISH LANGUAGE OF VANUATU</h3><div class="part-four-summary">'
    '<h4>Languages in Vanuatu</h4><h4 class="notes-subhead">Local languages</h4>'
    + fact("Actively spoken languages: 81") + fact("Declining languages: 17")
    + line(31, "", "languages: 8") + fact("Total: 106")
    + '<h4 class="notes-subhead">Foreign languages</h4>'
    + line(32, "English is used in the", "system.")
    + '<h4>Bislama</h4>'
    + fact("It is spoken by 90% of the population today.")
    + line(33, "In the past, this language was described as", "")
    + '<h4>History of Bislama</h4>'
    + fact("Around 1800, it was used as a common language on many ships.")
    + line(34, "After 1860, Vanuatu people worked in Australian", "")
    + line(35, "After 1950, people moved to the", "")
    + '<h4>Description of Bislama</h4><h4 class="notes-subhead">General</h4>'
    + line(36, "Bislama should be called a", "pidgin.")
    + '<h4 class="notes-subhead">Vocabulary</h4>'
    + fact("Most words come from English.")
    + line(37, "Words such as “from” may have more", "in Bislama.")
    + line(38, "Less than 10% of words are of", "origin.")
    + line(39, "Pacific words describe the natural world and also local", "")
    + '<h4 class="notes-subhead">Grammar</h4>'
    + fact("It is based on Vanuatu languages.")
    + line(40, "The word “long” acts as an important", "in Bislama.")
    + "</div></div>"
)

groups = '<div id="groups">' + section(1, p1) + section(2, p2) + section(3, p3) + section(4, p4) + "</div>"
assert all(n in key or any(p <= n < p + len(v) for p, v in pairs.items()) for n in range(1, 41)), "answer key incomplete"

out = src
out = out.replace("Listening Mock 03", "Listening Mock 04").replace("Listening Mock Test 03", "Listening Mock Test 04")
out = out.replace("LISTENING MOCK TEST 03", "LISTENING MOCK TEST 04").replace("LISTENING MOCK 03", "LISTENING MOCK 04")
out = out.replace("</head>", "<style>.table-scroll{overflow-x:auto;-webkit-overflow-scrolling:touch;margin:8px 0}.table-scroll .club-table{min-width:620px}.table-scroll .club-table th{white-space:nowrap}</style></head>", 1)
out = out.replace("listening-mock-03.mp3", "listening-mock-04.mp3").replace("englisity-listening-03", "englisity-listening-04")
out = out.replace("listening-test-03.html", "listening-test-04.html")
DESC = "Free IELTS Listening Mock Test 04: a town festival, a walking holiday in Spain, peer assessment and the Bislama language of Vanuatu. 40 questions, 4 parts."
out = re.sub(r'(<meta name="description" content=")[^"]*', r"\g<1>" + DESC, out)
out = re.sub(r'(<meta property="og:description" content=")[^"]*', r"\g<1>" + DESC, out)
# Replace the question groups (from <div id="groups"> up to the review layout's closing of groups).
start = out.index('<div id="groups">')
end = out.index('</div>', out.index('<section class="panel section-panel" id="section-4"'))
# find the end of section-4 then the closing </div> of #groups
sec4_end = out.index('</section>', out.index('id="section-4"'))
while True:  # section-4 may contain nested sections? (it doesn't) – close at the first </section> after its start
    break
groups_end = out.index('</div>', sec4_end) + len('</div>')
out = out[:start] + groups + out[groups_end:]
# Answer key line.
out = re.sub(r"const KEY=.*?;const PAIRS=.*?;const EVIDENCE=.*?;\n",
             lambda m: "const KEY=" + json.dumps(key, ensure_ascii=False) + ";const PAIRS=" + json.dumps(pairs)
             + ";const EVIDENCE=" + json.dumps(evidence, ensure_ascii=False) + ";\n", out, count=1, flags=re.S)
# Support "choose THREE letters" groups (not only pairs).
out = out.replace("const pairStart=n=>{for(const p in PAIRS){const s=+p;if(n===s||n===s+1)return s}return 0};",
                  "const pairStart=n=>{for(const p in PAIRS){const s=+p;if(n>=s&&n<s+PAIRS[p].length)return s}return 0};")
out = out.replace("boxes.forEach(b=>{b.disabled=n>=2&&!b.checked});",
                  "const max=(PAIRS[s]||[]).length||2;boxes.forEach(b=>{b.disabled=n>=max&&!b.checked});")
out = out.replace("st.textContent=n+' of 2 selected'+(n===2?' — uncheck one to change your choices.':'.');",
                  "st.textContent=n+' of '+max+' selected'+(n===max?' — uncheck one to change your choices.':'.');")
out = out.replace("PAIRS[s].join(', ')+' (either order)'", "PAIRS[s].join(', ')+' (any order)'")
for must in ["const pairStart=n=>{for(const p in PAIRS){const s=+p;if(n>=s&&n<s+PAIRS[p].length)", "const max=(PAIRS[s]", "listening-mock-04.mp3", "englisity-listening-04", "BEECHEN FESTIVAL"]:
    assert must in out, must
assert not re.search(r"MOCK (TEST )?03", out), "Mock 03 label left over"
assert "Burnside" not in out and "lighthouse" not in out.lower(), "Mock 03 content left over"
open(f"{repo}/pages/listening-test-04.html", "w", encoding="utf-8").write(out)
print("written", len(out))
