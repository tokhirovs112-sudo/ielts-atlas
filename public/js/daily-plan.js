// Today's plan (home page): three short tasks a day, about 10 minutes, ticked off as the student finishes them.
//   1. Question of the day (on the home page)   2. the daily vocabulary quiz
//   3. one Speaking question or one short article, taking turns; doing the other one instead also counts.
// The home page, Vocabulary, Speaking and the articles report a finished task with EnglisityPlan.done(...).
// Saved on this device: englisity-plan-v1 = {date, done: {qod, vocab, speaking, article}, days: [practised dates]}.
(function () {
  "use strict";
  const KEY = "englisity-plan-v1";
  // Articles of up to about 900 words, with minutes for reading and the 5 questions. Longer ones do not fit in 10 minutes.
  const ARTICLES = [
    ["better-nap", "The Art of a Better Nap", 6],
    ["climate", "Are We Entering a Dangerous New Phase of Climate Change?", 4],
    ["horse-training-science", "What Horses Learn When We Get It Wrong", 6],
    ["sleep", "Why Do We Need to Sleep?", 3],
    ["corpse-flower-livestream", "The Slowest Show on the Internet", 6],
    ["cancer", "Health Scares for a New Generation", 4],
    ["sindarov-world-champion", "Javokhir Sindarov: The New King", 6]
  ];
  const ICONS = {
    qod: '<path d="M3 5a2 2 0 0 1 2-2h5v17H5a2 2 0 0 0-2 2zM21 5a2 2 0 0 0-2-2h-5v17h5a2 2 0 0 1 2 2z"/>',
    vocab: '<rect x="3" y="5" width="13" height="15" rx="2"/><path d="M8 3h11a2 2 0 0 1 2 2v13"/>',
    speaking: '<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0 0 14 0M12 18v3"/>',
    article: '<rect x="4" y="3" width="16" height="18" rx="2"/><path d="M8 7h8M8 11h8M8 15h4"/>'
  };
  const root = /\/(pages|articles)\//.test(location.pathname) ? "../" : "";
  const read = key => { try { return JSON.parse(localStorage.getItem(key)); } catch (e) { return null; } };
  const dateKey = d => d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0") + "-" + String(d.getDate()).padStart(2, "0");
  // A number that goes up by one at the student's own midnight.
  const dayIndex = () => { const d = new Date(); return Math.round(Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()) / 864e5); };

  function load() {
    const saved = read(KEY) || {}, today = dateKey(new Date());
    return { date: today, done: saved.date === today && saved.done || {}, days: Array.isArray(saved.days) ? saved.days : [] };
  }

  // Today's article: the next in turn that the student has not finished yet.
  function pickArticle() {
    const finished = read("englisityArticleProgress") || {}, start = Math.floor(dayIndex() / 2) % ARTICLES.length;
    const turn = ARTICLES.map((_, i) => ARTICLES[(start + i) % ARTICLES.length]);
    return turn.find(a => !finished[a[0] + ".html"]) || turn[0];
  }

  function thirdTasks(done) {
    const article = ARTICLES.find(a => a[0] === done.article) || pickArticle();
    const speaking = { kind: "speaking", title: "Answer one Speaking question", text: "A Part 2 card: 1 minute to prepare, up to 2 minutes to talk.", min: 4, href: "pages/speaking.html#today", swap: "Would you rather speak? Answer a Speaking question instead" };
    const reading = { kind: "article", title: "Read a short article", text: "“" + article[1] + "”, then 5 questions.", min: article[2], href: "articles/" + article[0] + ".html", swap: "Can’t speak right now? Read a short article instead" };
    return dayIndex() % 2 ? [reading, speaking] : [speaking, reading];
  }

  function today() {
    const plan = load(), third = thirdTasks(plan.done);
    const swapped = !plan.done[third[0].kind] && plan.done[third[1].kind];
    const tasks = [
      { kind: "qod", title: "Question of the day", text: "One real Reading question on this page.", min: 1, href: "index.html#qod" },
      { kind: "vocab", title: "Vocabulary quiz", text: "Ten quick questions, new every day.", min: 4, href: "pages/vocabulary.html#quiz" },
      swapped ? third[1] : third[0]
    ];
    tasks.forEach(t => { t.done = !!plan.done[t.kind]; });
    return { tasks, count: tasks.filter(t => t.done).length, swap: tasks[2].done ? null : third[1], next: tasks.find(t => !t.done) || null };
  }

  function done(kind, value) {
    const plan = load();
    plan.done[kind] = value || true;
    plan.days = plan.days.filter(d => d !== plan.date).concat(plan.date).slice(-100);
    try { localStorage.setItem(KEY, JSON.stringify(plan)); window.EnglisityProgress.recordActivity(); } catch (e) {}
    render(kind);
  }

  // One line under a finished task: how much of the plan is done, and a link to the next task.
  function strip(host, message) {
    if (!host) return;
    host.querySelectorAll(":scope > .plan-strip").forEach(el => el.remove());
    const { count, next } = today(), el = document.createElement("p");
    el.className = "plan-strip";
    if (message) el.textContent = message;
    else {
      el.innerHTML = "<b>" + (next ? "✓ Today’s plan: " + count + " of 3 done." : "🎉 Today’s plan is complete.") + "</b> ";
      const link = document.createElement("a");
      link.href = root + (next ? next.href : "index.html#plan");
      link.textContent = next ? "Next: " + next.title + " (" + next.min + " min) →" : "See your streak →";
      el.append(link);
    }
    host.append(el);
  }

  // The card on the home page. justDone: the task finished a moment ago, whose tick gets a small animation.
  function render(justDone) {
    const card = document.getElementById("plan");
    if (!card) return;
    const plan = today(), total = plan.tasks.reduce((sum, t) => sum + t.min, 0);
    const streak = window.EnglisityStreakToday ? window.EnglisityStreakToday() : 0;
    card.classList.toggle("is-complete", !plan.next);
    document.getElementById("planTitle").textContent = plan.next ? "Today’s plan" : "All done for today 🎉";
    document.getElementById("planLead").textContent = !plan.next ? "Come back tomorrow for three new tasks."
      : plan.count ? "Good start. Keep going, " + (plan.count === 2 ? "one task" : "two tasks") + " left."
      : "Three short tasks, about " + total + " minutes. Finish one to " + (streak ? "keep your streak going." : "start a streak.");
    document.getElementById("planCount").innerHTML = (streak ? '<span class="plan-streak">🔥 ' + streak + "-day streak</span>" : "") + "<b>" + plan.count + " of 3 done</b>";
    document.getElementById("planBar").innerHTML = plan.tasks.map(t => "<i" + (t.done ? ' class="on"' : "") + "></i>").join("");
    document.getElementById("planTasks").innerHTML = plan.tasks.map(t =>
      '<li><a class="plan-task' + (t.done ? " is-done" : t === plan.next ? " is-next" : "") + (t.done && t.kind === justDone ? " just-done" : "") + '" href="' + (t.kind === "qod" ? "#qod" : t.href) + '">' +
      '<span class="plan-ico"><svg viewBox="0 0 24 24" aria-hidden="true">' + (t.done ? '<path d="M5 12.5l4.5 4.5L19 7.5"/>' : ICONS[t.kind]) + "</svg></span>" +
      '<span class="plan-text"><strong>' + t.title + "</strong><span>" + t.text + "</span></span>" +
      '<span class="plan-go">' + (t.done ? "Done" : "<small>" + t.min + " min</small><em>Start</em>") + "</span></a></li>").join("");
    const swap = document.getElementById("planSwap");
    swap.hidden = !plan.swap;
    if (plan.swap) swap.innerHTML = '<a href="' + plan.swap.href + '">' + plan.swap.swap + "</a>";
  }

  window.EnglisityPlan = { done, strip, render, load, dayIndex };
  // Coming back to an open home page (Back button, or the next morning) shows the current state.
  addEventListener("pageshow", e => { if (e.persisted) render(); });
  document.addEventListener("visibilitychange", () => { if (!document.hidden) render(); });
})();
