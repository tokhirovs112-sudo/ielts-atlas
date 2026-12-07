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
  // The test screen is always white: switch a dark page to light while the test runs (computers only), then restore.
  const wide = matchMedia("(min-width:900px)"), root = document.documentElement;
  let swapped = false;
  const sync = () => {
    const on = !area.hidden && wide.matches;
    document.body.classList.toggle("ie-listen", on);
    if (on && root.dataset.theme === "dark") { swapped = true; root.dataset.theme = "light"; }
    else if (!on && swapped) { swapped = false; root.dataset.theme = "dark"; }
  };
  wide.addEventListener?.("change", sync);
  const gate = document.getElementById("modeScreen");
  if (gate && !gate.querySelector(".ie-gate-back")) gate.insertAdjacentHTML("beforeend", '<a class="ie-gate-back" href="' + (/mock-\d/.test(location.pathname) ? "mock-tests.html" : "listening.html") + '">← Back</a>');
  new MutationObserver(sync).observe(area, { attributes: true, attributeFilter: ["hidden"] });
  sync(); renderPart();
})();
