// Writing practice: a start screen with Practice mode or Exam mode, like the Reading and Listening tests (13 Dec).
//  Practice: the clock is a guide, "Check my writing with AI" can be used at any time, writing can go on after time is up.
//  Exam: no AI help while writing; "Finish" (or the end of the time) locks the answer and marks it with AI at once.
// On computers the clock is the exam screen's (js/ielts-practice-write.js, events wm:start / wm:timeup);
// on phones this script shows its own small clock above the answer box.
(() => {
  "use strict";
  const wide = matchMedia("(min-width:900px)");
  const TASKS = [
    { ws: document.getElementById("task1Workspace"), n: 1, mins: 20 },
    { ws: document.getElementById("task2Workspace"), n: 2, mins: 40 }
  ].filter(t => t.ws);
  if (!TASKS.length) return;
  const pad = s => String(s).padStart(2, "0");
  const icon = d => '<span class="mode-icon"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + d + "</svg></span>";

  const gate = document.createElement("div");
  gate.className = "mode-gate wm-gate";
  gate.id = "writingModeGate";
  gate.hidden = true;
  gate.innerHTML = '<section class="mode-card" role="dialog" aria-modal="true" aria-labelledby="wmTitle"><div class="mode-kicker">ENGLISITY · IELTS WRITING PRACTICE</div>' +
    '<h2 id="wmTitle"></h2><p id="wmInfo"></p><div class="mode-choices">' +
    '<button class="mode-choice" id="wmPractice" type="button">' + icon('<path d="M4 20h4L19 9a2.1 2.1 0 0 0-3-3L5 17v3Z"/><path d="M14.5 7.5l2 2"/>') + '<span><strong>Practice mode</strong><span>Check your writing with AI whenever you like, and keep writing after the time is up if you need to.</span><b class="mode-feature" id="wmPracticeTag"></b></span></button>' +
    '<button class="mode-choice" id="wmExam" type="button">' + icon('<circle cx="12" cy="13" r="8"/><path d="M12 9v4l2.5 2.5M9.5 2.5h5"/>') + '<span><strong>Exam mode</strong><span>Real test conditions: no AI help while you write. When you press Finish or the time runs out, your answer is locked and marked.</span><b class="mode-feature" id="wmExamTag"></b></span></button>' +
    '</div><button type="button" class="ie-gate-back wm-back">← Back to writing tasks</button></section>';
  document.body.append(gate);

  let current = null;
  TASKS.forEach(T => {
    const ws = T.ws, editor = ws.querySelector(".writing-editor"), draft = editor && editor.querySelector("textarea");
    const ai = ws.querySelector("[data-ai-check]");
    if (!draft) return;
    // Finish button (exam mode only) under the answer box, and a small clock for phones.
    const finish = document.createElement("button");
    finish.type = "button"; finish.className = "primary-action wm-finish"; finish.textContent = "Finish and mark my answer";
    const clock = document.createElement("p");
    clock.className = "wm-clock"; clock.setAttribute("role", "timer"); clock.hidden = true;
    draft.before(clock);
    (ws.querySelector(".ie-pcount") || draft).after(finish);
    // Computers: the exam screen shows only the answer box, so Finish also sits in its bottom bar (where the AI button is).
    const bar = ws.querySelector(".ie-pbar");
    let barFinish = null;
    if (bar) {
      barFinish = document.createElement("button");
      barFinish.type = "button"; barFinish.className = "wm-finish wm-finish-bar"; barFinish.textContent = "Finish";
      bar.append(barFinish);
    }
    let end = 0, tick = 0, mode = null;

    const stopClock = () => { clearInterval(tick); tick = 0; };
    const paint = () => {
      const left = Math.max(0, Math.round((end - Date.now()) / 1000));
      clock.textContent = left > 0 ? "Time left " + pad(Math.floor(left / 60)) + ":" + pad(left % 60) : "Time's up";
      clock.classList.toggle("low", left <= 120);
      if (!left) { stopClock(); if (mode === "exam") done(true); }
    };
    function done(timeUp) {
      if (mode !== "exam" || document.body.classList.contains("wm-done")) return;
      document.body.classList.add("wm-done");
      draft.readOnly = true;
      ws.dispatchEvent(new CustomEvent("wm:stop"));
      stopClock();
      clock.textContent = timeUp ? "Time's up · your answer is being marked" : "Finished · your answer is being marked";
      // Mark it: on computers through the exam screen's button (it opens the AI tab), on phones with the AI button.
      const big = ws.querySelector(".ie-pcheck"), btn = ai && ai.querySelector(".ai-check-btn");
      if (wide.matches && big) big.click(); else if (btn) { btn.click(); ai.scrollIntoView({ behavior: "smooth", block: "start" }); }
    }
    const askFinish = () => {
      if (!draft.value.trim()) { draft.focus(); return; }
      if (confirm("Finish now? Your answer will be locked and marked.")) done(false);
    };
    finish.addEventListener("click", askFinish);
    if (barFinish) barFinish.addEventListener("click", askFinish);
    ws.addEventListener("wm:timeup", () => { if (mode === "exam") done(true); });

    T.begin = chosen => {
      mode = chosen;
      document.body.classList.toggle("wm-exam", mode === "exam");
      document.body.classList.toggle("wm-practice", mode === "practice");
      document.body.classList.remove("wm-done");
      draft.readOnly = false;
      gate.hidden = true;
      document.body.classList.remove("wm-gate-open");
      ws.dispatchEvent(new CustomEvent("wm:start"));
      // Phones: our own clock (computers show the exam screen's clock in the top bar).
      stopClock();
      clock.hidden = wide.matches;
      end = Date.now() + T.mins * 60000;
      tick = setInterval(paint, 1000); paint();
      setTimeout(() => draft.focus(), 50);
    };
    T.reset = () => {
      mode = null; stopClock(); clock.hidden = true; draft.readOnly = false;
      document.body.classList.remove("wm-exam", "wm-practice", "wm-done");
    };
    const show = () => {
      current = T;
      T.reset();
      gate.querySelector("#wmTitle").textContent = "Task " + T.n + " · " + (ws.querySelector("h2")?.textContent.trim() || "Writing practice");
      gate.querySelector("#wmInfo").textContent = "Spend about " + T.mins + " minutes and write at least " + (T.n === 1 ? 150 : 250) + " words. Choose how you want to practise.";
      gate.querySelector("#wmPracticeTag").textContent = T.mins + "-MINUTE GUIDE · AI CHECK ANY TIME";
      gate.querySelector("#wmExamTag").textContent = T.mins + " MINUTES · MARKED AT THE END";
      gate.hidden = false;
      document.body.classList.add("wm-gate-open");
      setTimeout(() => gate.querySelector("#wmExam").focus(), 30);
    };
    let wasOpen = !ws.hidden;
    new MutationObserver(() => {
      const open = !ws.hidden;
      if (open && !wasOpen) show();
      if (!open && wasOpen) { T.reset(); if (current === T) { gate.hidden = true; document.body.classList.remove("wm-gate-open"); } }
      wasOpen = open;
    }).observe(ws, { attributes: true, attributeFilter: ["hidden"] });
    // Another task opened without leaving (Back/Forward): start screen again.
    new MutationObserver(() => { if (!ws.hidden) show(); }).observe(draft, { attributes: true, attributeFilter: ["data-task-id"] });
    if (wasOpen) show();
  });
  gate.querySelector("#wmPractice").addEventListener("click", () => current && current.begin("practice"));
  gate.querySelector("#wmExam").addEventListener("click", () => current && current.begin("exam"));
  gate.querySelector(".wm-back").addEventListener("click", () => {
    gate.hidden = true; document.body.classList.remove("wm-gate-open");
    current && current.ws.querySelector(".task-back")?.click();
  });
  window.EnglisityWritingMode = { begin: m => current && current.begin(m) };
})();
