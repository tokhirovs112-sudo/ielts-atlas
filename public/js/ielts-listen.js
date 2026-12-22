// Computer-delivered IELTS screen for Listening tests (laptops/computers): the test fills the window with a top bar
// (test name · audio · Exit), a part bar ("Part 1 · Listen and answer questions 1–10") and the existing bottom bar
// restyled with a Review box, Part 1–4, previous/next arrows and Finish. Marking and audio stay in the page script.
(() => {
  "use strict";
  const area = document.getElementById("testArea"), tabs = document.getElementById("sectionTabs"), bar = document.getElementById("bottomBar");
  const panel = area && area.querySelector(".audio-panel");
  if (!area || !tabs || !bar || !panel) return;
  document.body.classList.add("ie-listen-page");
  const h1 = document.querySelector("#modeScreen h1"), eb = panel.querySelector(".eyebrow");
  if (h1 && eb) eb.textContent = h1.textContent.trim();
  const part = document.createElement("div");
  part.className = "ie-lpart"; part.setAttribute("aria-live", "polite");
  panel.after(part);
  const cur = () => [...tabs.querySelectorAll(".section-tab")].findIndex(t => t.classList.contains("active"));
  const status = document.getElementById("status");
  const renderPart = () => {
    const i = Math.max(0, cur());
    part.innerHTML = "<div><b>Part " + (i + 1) + "</b><span>Listen and answer questions " + (i * 10 + 1) + "–" + (i * 10 + 10) + ".</span></div>";
    if (status && status.textContent.trim()) part.insertAdjacentHTML("beforeend", '<p class="ie-lstatus"></p>'), part.querySelector(".ie-lstatus").textContent = status.textContent.trim();
    tabs.querySelectorAll(".section-tab").forEach(t => { if (/^Section\s/.test(t.textContent)) t.textContent = t.textContent.replace(/^Section/, "Part"); });
  };
  // Review box and arrows in the bottom bar
  bar.insertAdjacentHTML("afterbegin", '<label class="ie-review"><input type="checkbox" id="ieLReview"> Review</label>');
  const submit = document.getElementById("submit");
  const arrows = document.createElement("div");
  arrows.className = "ie-larrows";
  arrows.innerHTML = '<button type="button" class="ie-prev" aria-label="Previous question">‹</button><button type="button" class="ie-next" aria-label="Next question">›</button>';
  if (submit) submit.before(arrows);
  let q = 1;
  const marked = new Set();
  const paintNums = () => tabs.querySelectorAll(".nav-numbers button").forEach(b => { const n = +b.textContent; b.classList.toggle("current", n === q); b.classList.toggle("review", marked.has(n)); });
  const go = n => {
    n = Math.max(1, Math.min(40, n)); q = n;
    const sec = Math.floor((n - 1) / 10);
    if (sec !== cur()) tabs.querySelectorAll(".section-tab")[sec]?.click();
    setTimeout(() => {
      if (n !== q) return;
      const el = document.getElementById("question-" + n);
      el?.scrollIntoView({ behavior: "smooth", block: "center" });
      (el?.matches("input,select") ? el : el?.querySelector("input:not([disabled]),select:not([disabled])"))?.focus({ preventScroll: true });
      document.getElementById("ieLReview").checked = marked.has(n); paintNums();
    }, 60);
  };
  arrows.addEventListener("click", e => { if (e.target.closest(".ie-prev")) go(q - 1); if (e.target.closest(".ie-next")) go(q + 1); });
  document.getElementById("ieLReview").addEventListener("change", e => { e.target.checked ? marked.add(q) : marked.delete(q); paintNums(); });
  area.addEventListener("focusin", e => {
    const host = e.target.closest('[id^="question-"]') || (/^question-\d+$/.test(e.target.id) ? e.target : null);
    if (host) { q = +host.id.split("-")[1]; document.getElementById("ieLReview").checked = marked.has(q); paintNums(); }
  });
  tabs.addEventListener("click", e => { const b = e.target.closest(".nav-numbers button"); if (b) { q = +b.textContent; document.getElementById("ieLReview").checked = marked.has(q); setTimeout(paintNums, 20); } });
  new MutationObserver(() => { renderPart(); paintNums(); }).observe(tabs, { childList: true, subtree: true, attributes: true, attributeFilter: ["class"] });
  if (status) new MutationObserver(renderPart).observe(status, { childList: true, characterData: true, subtree: true });
  // Map / plan / diagram questions: the picture on the left, its questions on the right (CSS only applies on computers).
  area.querySelectorAll("img.campus-map, .listening-diagram img, .listening-plan img").forEach(img => {
    let w = img;
    while (w.parentElement && !w.parentElement.matches(".question-content, .section-panel")) w = w.parentElement;
    const host = w.parentElement;
    if (!host || host.querySelector(".ie-mapgrid")) return;
    const grid = document.createElement("div"); grid.className = "ie-mapgrid";
    const left = document.createElement("div"); left.className = "ie-mapcol";
    const right = document.createElement("div"); right.className = "ie-qcol";
    const title = w.previousElementSibling;
    const isGroupHead = el => el && el.tagName === "H3" && /^Questions?\s/i.test(el.textContent.trim());
    w.before(grid);
    if (title && title.tagName === "H3" && !isGroupHead(title)) left.appendChild(title);
    left.appendChild(w);
    let n = grid.nextElementSibling;
    while (n && !isGroupHead(n)) { const next = n.nextElementSibling; right.appendChild(n); n = next; }
    grid.append(left, right);
  });
  // Plain IELTS look: the empty answer box shows its question number
  area.querySelectorAll('.q input:not([type="radio"]):not([type="checkbox"])').forEach(inp => {
    const n = (inp.closest("[data-n]") || {}).dataset?.n || (inp.id || "").replace(/\D/g, "");
    if (n) inp.placeholder = n;
  });
  // Running = the test area is showing
  // The test screen follows the student's light/dark setting (21 Dec).
  const wide = matchMedia("(min-width:900px)");
  const sync = () => {
    const on = !area.hidden && wide.matches;
    document.body.classList.toggle("ie-listen", on);
  };
  wide.addEventListener?.("change", sync);
  const gate = document.getElementById("modeScreen");
  if (gate && !gate.querySelector(".ie-gate-back")) gate.insertAdjacentHTML("beforeend", '<a class="ie-gate-back" href="' + (/mock-\d/.test(location.pathname) ? "mock-tests.html" : "listening.html") + '">← Back</a>');
  new MutationObserver(sync).observe(area, { attributes: true, attributeFilter: ["hidden"] });
  sync(); renderPart();
})();

// Exam mode works like the real computer-delivered Listening test (10 Dec): the recording starts by itself and plays
// once; it cannot be paused or moved, only the volume changes; the time left is shown; when it ends there are
// 2 minutes to check answers, then the answers are submitted. Practice mode keeps the normal player.
(() => {
  "use strict";
  const audio = document.getElementById("audio"), examBtn = document.getElementById("exam"), practiceBtn = document.getElementById("practice"), submit = document.getElementById("submit");
  if (!audio || !examBtn || !submit) return;
  const CHECK = 120;
  let exam = false, player = null, checkTimer = null, checkLeft = 0, checkEnds = 0, finished = false;
  const fmt = s => { s = Math.max(0, Math.round(s)); return Math.floor(s / 60) + ":" + String(s % 60).padStart(2, "0"); };
  const build = () => {
    player?.remove();
    player = document.createElement("div");
    player.className = "ie-xplayer"; player.setAttribute("role", "group"); player.setAttribute("aria-label", "Recording");
    player.innerHTML = '<span class="ie-xstate">Recording</span><span class="ie-xbar" aria-hidden="true"><i></i></span><span class="ie-xleft" aria-live="off"></span>'
      + '<label>🔊<span class="sr-only">Volume</span><input type="range" min="0" max="1" step="0.05" value="' + audio.volume + '" aria-label="Volume"></label>';
    audio.after(player);
    player.querySelector("input").addEventListener("input", e => { audio.volume = +e.target.value; });
    update();
  };
  const update = () => {
    if (!player) return;
    const d = audio.duration || 0, t = audio.currentTime || 0;
    player.querySelector(".ie-xbar i").style.width = d ? (100 * t / d) + "%" : "0";
    const state = player.querySelector(".ie-xstate"), left = player.querySelector(".ie-xleft");
    player.classList.toggle("ie-xchecking", !!checkTimer);
    if (checkTimer) { state.textContent = "Time to check your answers"; state.className = "ie-xstate"; left.textContent = fmt(checkLeft); }
    else if (finished) { state.textContent = "Answers submitted"; left.textContent = ""; }
    else { state.textContent = audio.paused && !t ? "Starting…" : "Recording"; left.textContent = d ? fmt(d - t) + " left" : ""; }
  };
  const startCheck = () => {
    if (checkTimer || finished) return;
    checkLeft = CHECK;
    // Count from the clock, not from the number of ticks: phones and background tabs slow timers down.
    checkEnds = Date.now() + CHECK * 1000;
    checkTimer = setInterval(() => {
      checkLeft = Math.max(0, Math.ceil((checkEnds - Date.now()) / 1000)); update();
      if (checkLeft <= 0) { clearInterval(checkTimer); checkTimer = null; finished = true; update(); submit.click(); }
    }, 250);
    update();
  };
  const start = () => {
    exam = true; finished = false; clearInterval(checkTimer); checkTimer = null;
    audio.controls = false; audio.hidden = true; build();
    const p = audio.play();
    if (p && p.catch) p.catch(() => {
      // The browser blocked automatic playback: one click starts it.
      const b = document.createElement("button"); b.type = "button"; b.className = "ie-xstart"; b.textContent = "▶ Start the recording";
      player.prepend(b); b.addEventListener("click", () => { audio.play(); b.remove(); });
    });
  };
  const stop = () => { exam = false; clearInterval(checkTimer); checkTimer = null; player?.remove(); player = null; audio.hidden = false; audio.controls = true; };
  // The page's own click handler (set earlier) has already opened the test, so start at once: a delayed start could
  // miss the end of the recording or cancel the checking time.
  examBtn.addEventListener("click", start);
  practiceBtn?.addEventListener("click", () => setTimeout(stop, 0));
  audio.addEventListener("timeupdate", update);
  audio.addEventListener("loadedmetadata", update);
  // No pausing in exam mode (media keys, headphone buttons): carry on playing.
  audio.addEventListener("pause", () => { if (exam && !audio.ended && !finished && audio.currentTime > 0) setTimeout(() => { if (exam && audio.paused && !audio.ended) audio.play().catch(() => {}); }, 150); });
  audio.addEventListener("ended", () => { if (exam) startCheck(); });
  // Submitting early ends the check time; the page shows the results as before.
  submit.addEventListener("click", () => { if (exam && !finished) { finished = true; clearInterval(checkTimer); checkTimer = null; audio.pause(); update(); } });
  document.getElementById("quitTest")?.addEventListener("click", () => setTimeout(() => { if (!document.getElementById("testArea") || document.getElementById("testArea").hidden) stop(); }, 0));
})();
