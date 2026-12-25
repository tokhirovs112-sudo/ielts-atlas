// The 5-minute level test (pages/level-test.html): 6 vocabulary and 6 reading questions, easiest first in each half,
// and a rough level at the end. New students see the first question on the home page (src/pages/index.astro has the
// same words); a tap there opens this page as #first-<answer> with question 1 answered.
// Saved on this device: englisity-level-v1 = {at, answers}; -1 = "I'm not sure".
(function () {
  "use strict";
  const KEY = "englisity-level-v1", DRAFT = "englisity-level-draft";
  const TF = ["TRUE", "FALSE", "NOT GIVEN"];
  // Reading questions come from the site's own Reading tests: text, statement and answer must stay the same as there
  // (test_level_test checks it). Vocabulary: words from js/vocabulary.js in new sentences.
  const QUESTIONS = [
    { q: "Water is ______ for all living things.", o: ["occasional", "essential", "ancient", "miserable"], a: 1, why: "Essential means completely necessary." },
    { q: "I moved closer to my office because the ______ took two hours every day.", o: ["heritage", "habitat", "commute", "survey"], a: 2, why: "A commute is the journey between home and work." },
    { q: "Working parents often struggle to ______ a balance between their jobs and their children.", o: ["strike", "do", "put", "hit"], a: 0, why: "The fixed expression is “strike a balance”." },
    { q: "The mayor promised to ______ the city’s traffic problem within a year.", o: ["acquire", "foster", "captivate", "tackle"], a: 3, why: "To tackle a problem is to take action to deal with it." },
    { q: "The new medicine can ______ the pain, but it cannot cure the disease.", o: ["accumulate", "alleviate", "reinforce", "acquire"], a: 1, why: "To alleviate pain is to make it less severe." },
    { q: "The minister’s spending has come under close ______ since the report was published.", o: ["consensus", "reluctance", "scrutiny", "outcry"], a: 2, why: "“Come under close scrutiny” means to be examined very carefully." },
    { src: "full-test-05", n: 4, title: "Health in the Wild", text: "Moreover, if healthy wild animals are brought into captivity, their health often deteriorates unless great care is taken over their living conditions.", q: "Wild animals taken into captivity tend to experience a decline in health.", o: TF, a: 0, why: "Their health “often deteriorates” in captivity." },
    { src: "full-test-04", n: 32, title: "The Future of the World’s Languages", lead: "Turin is a researcher who studies languages.", text: "“Many of the choices made by anthropologists and linguists who work on these traditional field-work projects are quite random,” he admits.", q: "Turin argued that anthropologists and linguists usually think carefully before selecting an area to research.", o: TF, a: 1, why: "He says many of their choices are “quite random”." },
    { src: "full-test-06", n: 11, title: "Traditional Farming in Zambia", text: "Branches are stacked by the women, and fired by the men. Formerly women and men cooperated in the planting work, but the harvesting was always done by the women.", q: "Children are a source of extra labour during busy periods.", o: TF, a: 2, why: "The text describes the work of men and women. It never mentions children working." },
    { src: "full-test-04", n: 34, title: "The Future of the World’s Languages", lead: "Turin describes his work with the Thangmi community.", text: "“I wrote 1,000 pages of grammar in English that nobody could use—but I realised that wasn’t enough. It wasn’t enough for me, it wasn’t enough for them. It simply wasn’t going to work as something for the community. So then I produced this trilingual word list in Thangmi, Nepali and English.”", q: "Turin felt that his 1,000-page grammar was not suitable for the Thangmi community.", o: TF, a: 0, why: "Nobody could use it, and “it simply wasn’t going to work” for the community." },
    { src: "five-senses", n: 38, title: "The Myth of the Five Senses", text: "Paul Bach-y-Rita, a neuroscientist at the University of Wisconsin at Madison, believes that the senses are interchangeable; for instance, a tongue can be used for seeing.", q: "Senses are transposable, just as the tongue can also be used to hear sounds.", o: TF, a: 2, why: "The text says a tongue can be used for seeing. It says nothing about hearing." },
    { src: "five-senses", n: 40, title: "The Myth of the Five Senses", text: "New stories that could expand our categorical concepts of the senses are emerging constantly, but we seem to prefer holding onto the old concept of five senses.", q: "New stories and research have persuaded us to accept the idea of five senses.", o: TF, a: 1, why: "New stories could expand the idea of the senses. They are not the reason we accept five." }
  ];
  const TOTAL = QUESTIONS.length, HALF = TOTAL / 2;
  // Right answers needed, level, IELTS band range and one place to go next. Guessing every answer gives about 3 or 4 right.
  const LEVELS = [
    [11, "C1", "band 7 or higher", "Take a full Reading test", "full-tests.html", "60 minutes, 40 questions, with an estimated band."],
    [8, "B2", "band 5.5 to 6.5", "Practise one Reading passage", "passage-1.html", "About 20 minutes. Every answer is shown in the text."],
    [5, "B1", "band 4 to 5", "Practise one Reading passage", "passage-1.html", "About 20 minutes. Every answer is shown in the text."],
    [0, "A2", "below band 4", "Take today’s vocabulary quiz", "vocabulary.html#quiz", "Ten quick questions, new every day."]
  ];
  const box = document.getElementById("levelTest");
  const esc = t => String(t).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
  const read = (store, key) => { try { return JSON.parse(store.getItem(key)); } catch (e) { return null; } };
  const valid = (list, length) => Array.isArray(list) && list.length <= TOTAL && (!length || list.length === length) && list.every((v, i) => Number.isInteger(v) && v >= -1 && v < QUESTIONS[i].o.length);
  const track = (type, ...rest) => { try { window.EnglisityTrack[type](...rest); } catch (e) {} };

  let answers = [], at = 0, busy = false;

  function question(focus) {
    const q = QUESTIONS[at], reading = at >= HALF;
    const options = q.o.map((o, i) => '<button type="button" class="lv-opt" data-i="' + i + '" aria-pressed="' + (answers[at] === i) + '">' + esc(o) + "</button>").join("");
    box.innerHTML =
      '<div class="lv-card"><div class="lv-top"><p>' + (reading ? "Reading" : "Vocabulary") + '</p><p>Question <b>' + (at + 1) + "</b> of " + TOTAL + "</p></div>" +
      '<div class="lv-bar" role="progressbar" aria-label="Level test" aria-valuemin="0" aria-valuemax="' + TOTAL + '" aria-valuenow="' + at + '"><i style="width:' + at / TOTAL * 100 + '%"></i></div>' +
      (reading ? '<div class="lv-text"><b>' + esc(q.title) + "</b>" + (q.lead ? '<p class="lv-lead">' + esc(q.lead) + "</p>" : "") + "<p>" + esc(q.text) + "</p></div>" : "") +
      '<p class="lv-ins">' + (reading ? "Does this sentence agree with the text? Choose NOT GIVEN if the text does not say." : "Choose the best word for the gap.") + "</p>" +
      '<h2 class="lv-q" tabindex="-1">' + esc(q.q).replace("______", '<span class="lv-gap" role="img" aria-label="gap"></span>') + "</h2>" +
      '<div class="lv-opts' + (reading ? " lv-tf" : "") + '">' + options + "</div></div>" +
      '<div class="lv-foot">' + (at ? '<button type="button" class="lv-link" data-back>← Back</button>' : "<span></span>") + '<button type="button" class="lv-link" data-i="-1">I’m not sure</button></div>';
    if (focus) { box.querySelector(".lv-q").focus({ preventScroll: true }); window.scrollTo({ top: 0 }); }
  }

  function choose(i, button) {
    if (busy) return;
    busy = true;
    if (!answers.length) track("add", "start", { item: "Quick start: level test" });
    answers[at] = i;
    box.querySelectorAll(".lv-opt").forEach(b => b.setAttribute("aria-pressed", b === button));
    try { sessionStorage.setItem(DRAFT, JSON.stringify(answers)); } catch (e) {}
    // A short moment to see the choice before the next question.
    setTimeout(() => {
      busy = false;
      if (++at < TOTAL) return question(true);
      const score = answers.filter((a, n) => a === QUESTIONS[n].a).length;
      const wrong = answers.map((a, n) => a === QUESTIONS[n].a ? 0 : n + 1).filter(Boolean).join(",");
      try { localStorage.setItem(KEY, JSON.stringify({ at: Date.now(), answers })); sessionStorage.removeItem(DRAFT); } catch (e) {}
      track("finish", score, TOTAL, "Quick start: level test", wrong || undefined);
      result(true);
    }, 220);
  }

  function result(focus) {
    const right = answers.map((a, i) => a === QUESTIONS[i].a), count = list => list.filter(Boolean).length;
    const score = count(right), level = LEVELS.find(l => score >= l[0]);
    const part = (name, n) => "<p>" + name + " <b>" + n + " of " + HALF + '</b></p><span class="lv-bar"><i style="width:' + n / HALF * 100 + '%"></i></span>';
    box.innerHTML =
      '<div class="lv-result"><p>Your rough level</p><h2 class="lv-level" tabindex="-1"><b>' + level[1] + "</b>About IELTS " + level[2] + "</h2></div>" +
      '<div class="lv-card"><div class="lv-parts">' + part("Vocabulary", count(right.slice(0, HALF))) + part("Reading", count(right.slice(HALF))) + "</div>" +
      '<a class="lv-go" href="' + level[4] + '">' + level[3] + ' <span aria-hidden="true">→</span></a><p class="lv-hint">' + level[5] + "</p>" +
      '<details class="lv-review"><summary>See the answers</summary><ol>' + QUESTIONS.map((q, i) =>
        '<li class="' + (right[i] ? "is-right" : "is-wrong") + '"><p>' + esc(q.q) + "</p><p><b>" + (right[i] ? "✓ " : "") + esc(q.o[q.a]) + "</b>" +
        (right[i] ? "" : " <span>· " + (answers[i] < 0 ? "you were not sure" : "you chose " + esc(q.o[answers[i]])) + "</span>") + "</p><p>" + esc(q.why) + "</p>" +
        (q.src && !right[i] ? '<p class="lv-quote">' + esc(q.text) + "</p>" : "") + "</li>").join("") + "</ol></details></div>" +
      '<p class="lv-note">This is a quick guess from ' + TOTAL + " questions, not an IELTS score. Listening, Writing and Speaking are not included.</p>" +
      '<div class="lv-foot"><a class="lv-link" href="../index.html">← Home page</a><button type="button" class="lv-link" data-again>Take it again</button></div>';
    if (focus) { box.querySelector(".lv-level").focus({ preventScroll: true }); window.scrollTo({ top: 0 }); }
  }

  box.addEventListener("click", e => {
    const b = e.target.closest("button");
    if (!b || busy) return;
    if (b.dataset.i) choose(+b.dataset.i, b);
    else if ("back" in b.dataset) { at--; question(true); }
    else if ("again" in b.dataset) { answers = []; at = 0; question(true); }
  });

  // Finished before: show that result. Reloaded in the middle: go on from the same question.
  const saved = read(localStorage, KEY), draft = read(sessionStorage, DRAFT);
  // From the home page: question 1 is answered there.
  const first = location.hash.match(/^#first-([0-3])$/);
  if (first) {
    history.replaceState(null, "", location.pathname + location.search);
    answers = valid(draft) && draft.length < TOTAL ? draft : [];
    if (!answers.length) track("add", "start", { item: "Quick start: level test" });
    answers[0] = +first[1];
    try { sessionStorage.setItem(DRAFT, JSON.stringify(answers)); } catch (e) {}
    at = answers.length;
    question();
  } else if (valid(draft) && draft.length && draft.length < TOTAL) { answers = draft; at = draft.length; question(); }
  else if (saved && valid(saved.answers, TOTAL)) { answers = saved.answers; result(); }
  else question();
})();
