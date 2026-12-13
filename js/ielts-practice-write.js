// Computer-delivered IELTS screen for Writing practice (pages/writing.html, ≥900px), like the mock Writing screen
// (js/ielts-write.js): top bar (Writing practice · time left · Exit), part bar (Task N · title, time and word advice),
// question + chart on the left, answer box on the right, bottom bar with Task / AI feedback tabs and the AI check.
// The timer (20 min Task 1, 40 min Task 2) starts when the student picks Practice or Exam mode (js/writing-mode.js).
// Practice: keep writing after time is up. Exam: writing-mode.js locks the answer and marks it at time up.
// AI results show on the left so the essay and the corrections sit side by side. Phones keep the normal page.
(() => {
  "use strict";
  const wide = matchMedia("(min-width:900px)"), root = document.documentElement;
  const TASKS = [
    { ws: document.getElementById("task1Workspace"), n: 1, mins: 20, min: 150, box: "#task1TaskInstruction" },
    { ws: document.getElementById("task2Workspace"), n: 2, mins: 40, min: 250, box: "#task2Prompt" }
  ].filter(t => t.ws);
  if (!TASKS.length) return;
  const words = v => { const t = v.trim(); return t ? t.split(/\s+/).length : 0; };
  const pad = s => String(s).padStart(2, "0");

  TASKS.forEach(T => {
    const ws = T.ws, editor = ws.querySelector(".writing-editor"), draft = editor.querySelector("textarea");
    const ai = editor.querySelector("[data-ai-check]"), aiBtn = ai && ai.querySelector(".ai-check-btn");
    ws.classList.add("ie-pws");
    // Question text in one box (DOM order kept for phones), then the two columns.
    const qbox = document.createElement("div");
    qbox.className = "ie-pq";
    const first = ws.querySelector(T.box);
    first.before(qbox);
    if (T.n === 1) ws.querySelectorAll(":scope > p.task-instructions").forEach(p => qbox.append(p));
    else {
      qbox.append(first);
      ws.querySelectorAll(":scope > p.task-instructions").forEach(p => qbox.append(p));
    }
    const body = document.createElement("div"), left = document.createElement("div"), task = document.createElement("div"), right = document.createElement("div");
    body.className = "ie-pbody"; left.className = "ie-pleft"; task.className = "ie-ptask"; right.className = "ie-pright";
    [...ws.children].forEach(c => { if (c !== editor) task.append(c); });
    left.append(task); right.append(editor); body.append(left, right); ws.append(body);
    const count = document.createElement("p");
    count.className = "ie-pcount"; count.setAttribute("aria-live", "polite");
    draft.after(count);

    const top = document.createElement("div");
    top.className = "ie-ptop";
    top.innerHTML = '<div class="ie-wname"><i aria-hidden="true"></i><b>Writing practice</b></div><div class="ie-wtime"><b>' + pad(T.mins) + ':00</b><span>left</span></div><div class="ie-wtools"><button type="button" class="ie-pexit">Exit</button></div>';
    const part = document.createElement("div");
    part.className = "ie-ppart";
    part.innerHTML = "<b></b><span></span>";
    const bar = document.createElement("div");
    bar.className = "ie-pbar";
    bar.innerHTML = '<div class="ie-ptabs" role="tablist"><button type="button" class="ie-ptab on" data-view="task" role="tab" aria-selected="true">Task ' + T.n + '</button><button type="button" class="ie-ptab" data-view="ai" role="tab" aria-selected="false" hidden>AI feedback</button></div><button type="button" class="ie-pcheck">✦ Check my writing with AI</button>';
    ws.prepend(top, part);
    ws.append(bar);
    const time = top.querySelector(".ie-wtime b"), timeLabel = top.querySelector(".ie-wtime span");
    const check = bar.querySelector(".ie-pcheck"), aiTab = bar.querySelector('[data-view="ai"]');
    if (!ai) check.hidden = true;

    const view = v => {
      ws.classList.toggle("ie-pshow-ai", v === "ai");
      bar.querySelectorAll(".ie-ptab").forEach(b => { const on = b.dataset.view === v; b.classList.toggle("on", on); b.setAttribute("aria-selected", on ? "true" : "false"); });
      left.scrollTop = 0;
    };
    bar.querySelectorAll(".ie-ptab").forEach(b => b.addEventListener("click", () => view(b.dataset.view)));
    check.addEventListener("click", () => { aiTab.hidden = false; view("ai"); aiBtn.click(); });
    // The bottom button mirrors the real one ("Checking…", disabled while the AI marks).
    if (aiBtn) new MutationObserver(() => { check.disabled = aiBtn.disabled; check.textContent = aiBtn.textContent; }).observe(aiBtn, { attributes: true, childList: true, characterData: true, subtree: true });
    top.querySelector(".ie-pexit").addEventListener("click", () => ws.querySelector(".task-back")?.click());

    const renderCount = () => {
      const n = words(draft.value);
      count.innerHTML = "<b>" + n + "</b> " + (n === 1 ? "word" : "words") + (n >= T.min ? ' · <span class="ok">✓ minimum reached</span>' : " · at least " + T.min + " needed");
    };
    // Drafts are kept on this device as the student types (the same key as "Save draft").
    let saveT = 0;
    draft.addEventListener("input", () => {
      renderCount();
      clearTimeout(saveT);
      saveT = setTimeout(() => { const id = draft.dataset.taskId; if (id && document.body.classList.contains("ie-pwrite")) try { localStorage.setItem("englisity-task" + T.n + "-" + id + "-draft", draft.value); } catch (e) {} }, 600);
    });

    let end = 0, tick = 0;
    const paint = () => {
      const left = Math.max(0, Math.round((end - Date.now()) / 1000));
      if (left > 0) { time.textContent = pad(Math.floor(left / 60)) + ":" + pad(left % 60); timeLabel.textContent = "left"; }
      else { time.textContent = "Time's up"; timeLabel.textContent = ""; if (tick) ws.dispatchEvent(new CustomEvent("wm:timeup")); clearInterval(tick); tick = 0; }
      time.classList.toggle("low", left <= 120);
      part.classList.toggle("over", left === 0);
    };
    const start = () => { end = Date.now() + T.mins * 60000; clearInterval(tick); tick = setInterval(paint, 1000); paint(); };
    const open = () => {
      part.querySelector("b").textContent = "Task " + T.n + " · " + (ws.querySelector("h2")?.textContent || "");
      part.querySelector("span").textContent = "Spend about " + T.mins + " minutes on this task. Write at least " + T.min + " words.";
      aiTab.hidden = true; view("task"); renderCount();
      // The clock starts when the student picks Practice or Exam on the start screen (js/writing-mode.js).
      clearInterval(tick); time.textContent = pad(T.mins) + ":00"; timeLabel.textContent = "left"; time.classList.remove("low"); part.classList.remove("over");
    };
    ws.addEventListener("wm:start", start);
    ws.addEventListener("wm:stop", () => clearInterval(tick));

    // Exam screen on computers only; the AI box moves to the left column there and back under the answer on phones.
    let swapped = false, wasOpen = false;
    const sync = () => {
      const visible = !ws.hidden, on = visible && wide.matches;
      if (visible && !wasOpen) open();
      if (!visible) clearInterval(tick);
      wasOpen = visible;
      if (ai) { if (wide.matches && ai.parentElement !== left) left.append(ai); else if (!wide.matches && ai.parentElement !== editor) editor.append(ai); }
      if (visible || !TASKS.some(t => !t.ws.hidden)) {
        document.body.classList.toggle("ie-pwrite", on);
        document.body.classList.toggle("sb-test", on);
        if (on && root.dataset.theme === "dark") { swapped = true; root.dataset.theme = "light"; }
        else if (!on && swapped) { swapped = false; root.dataset.theme = "dark"; }
      }
    };
    new MutationObserver(sync).observe(ws, { attributes: true, attributeFilter: ["hidden"] });
    // Opening another task without leaving the page (Back/Forward) starts it fresh.
    new MutationObserver(() => { if (!ws.hidden) open(); }).observe(draft, { attributes: true, attributeFilter: ["data-task-id"] });
    new MutationObserver(() => { if (document.body.classList.contains("ie-pwrite") && root.dataset.theme === "dark") { swapped = true; root.dataset.theme = "light"; } }).observe(root, { attributes: true, attributeFilter: ["data-theme"] });
    wide.addEventListener?.("change", sync);
    sync();
  });
})();
