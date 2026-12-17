// Computer-delivered IELTS screen for single Reading passages (same look as the full tests in js/full-test.js):
// top bar (passage name · time left · Text size · Exit), part bar, and a bottom bar with Review, the question
// numbers, previous/next arrows and Finish. It only adds chrome around the page's own test; marking stays in the page.
(() => {
  "use strict";
  const init = () => {
  const main = document.querySelector("main.test-main:not(#fullTest)");
  if (!main) return true;
  if (main.classList.contains("ie-screen")) return true;
  const list = document.getElementById("questionList") || main.querySelector(".test-column:last-child .panel") || main;
  const layout = main.querySelector(".test-layout");
  const title = (main.querySelector(".test-column .panel h2") || {}).textContent || document.title.split(" — ")[0];
  const timer = document.getElementById("readingTimer") || main.querySelector(".timer"), exit = document.getElementById("exitTest");
  // Questions: question cards with id="qN" or data-q="N", or (older pages) inputs/selects id="qN"
  // plus heading drop boxes in the passage, numbered before the first input.
  const map = new Map();
  list.querySelectorAll(".question-card[id^='q']").forEach(c => { if (/^q\d+$/.test(c.id)) map.set(+c.id.slice(1), c); });
  if (!map.size) list.querySelectorAll(".question-card[data-q]").forEach(c => map.set(+c.dataset.q, c));
  if (!map.size) {
    const fields = [...main.querySelectorAll("input[id^='q'],select[id^='q']")].filter(i => /^q\d+$/.test(i.id));
    const slots = [...main.querySelectorAll(".drop-slot")];
    const firstField = fields.length ? +fields[0].id.slice(1) : 1;
    slots.forEach((sl, i) => map.set(firstField - slots.length + i, sl));
    fields.forEach(i => map.set(+i.id.slice(1), i.closest(".match-question,.completion-question,.question-card,p,li,div") || i));
  }
  if (!map.size) return false;
  { // a "Choose TWO letters" card covers two question numbers: give the missing number the same card
    const ks = [...map.keys()].sort((a, b) => a - b);
    for (let n = ks[0] + 1; n < ks[ks.length - 1]; n++) if (!map.has(n)) map.set(n, map.get(n - 1));
  }
  const nums = [...map.keys()].sort((a, b) => a - b);
  const el = n => map.get(n);
  const cards = () => nums.map(el);
  const numOf = c => { for (const [n, e] of map) if (e === c) return n; return null; };
  const numsOf = c => [...map].filter(([, e]) => e === c).map(([n]) => n);
  const first = nums[0], last = nums[nums.length - 1];
  const part = first <= 13 ? 1 : first <= 26 ? 2 : 3;
  main.classList.add("ie-screen");

  const top = document.createElement("div");
  top.className = "ie-top";
  top.innerHTML = '<div class="ie-name"><img src="../assets/englisity-mark.svg" alt="" width="28" height="28"><span></span></div><div class="ie-time"></div><div class="ie-tools"><button type="button" class="ie-size" aria-pressed="false">Aa Text size</button></div>';
  top.querySelector(".ie-name span").textContent = title + " · Reading Part " + part;
  // The timer joins the exam top bar only on computers (≥900px), where that bar is shown; on phones and tablets
  // it stays in its own place on the page (17 Dec: practice and exam timers were invisible on phones).
  const timerHome = timer ? { parent: timer.parentNode, next: timer.nextSibling } : null;
  const placeTimer = () => {
    if (!timer) return;
    if (matchMedia("(min-width:900px)").matches) { if (timer.parentNode !== top.querySelector(".ie-time")) top.querySelector(".ie-time").append(timer); }
    else if (timer.parentNode !== timerHome.parent) timerHome.parent.insertBefore(timer, timerHome.next && timerHome.next.parentNode === timerHome.parent ? timerHome.next : null);
  };
  placeTimer();
  matchMedia("(min-width:900px)").addEventListener?.("change", placeTimer);
  if (exit) top.querySelector(".ie-tools").append(exit);
  else top.querySelector(".ie-tools").insertAdjacentHTML("beforeend", '<button type="button" class="ie-exit">Exit</button>');
  top.querySelector(".ie-exit")?.addEventListener("click", () => { if (history.length > 1) history.back(); else location.href = "reading.html"; });
  const bar = document.createElement("div");
  bar.className = "ie-part";
  bar.innerHTML = "<b>Part " + part + "</b><span>Read the text and answer questions " + first + "–" + last + ".</span>";
  main.insertBefore(bar, layout); main.insertBefore(top, bar);

  const nav = document.createElement("nav");
  nav.className = "ie-nav"; nav.setAttribute("aria-label", "Questions");
  nav.innerHTML = '<label class="ie-review"><input type="checkbox"> Review</label><div class="ie-nums"><b>Part ' + part + "</b>" +
    nums.map(n => '<button type="button" class="ie-q" data-n="' + n + '" aria-label="Go to question ' + n + '">' + n + "</button>").join("") +
    '</div><div class="ie-arrows"><button type="button" class="ie-prev" aria-label="Previous question">‹</button><button type="button" class="ie-next" aria-label="Next question">›</button><button type="button" class="ie-finish">✓ Finish</button><button type="button" class="ie-retry">↻ Try again</button></div>';
  main.append(nav);

  let cur = first;
  const btn = n => nav.querySelector('.ie-q[data-n="' + n + '"]');
  const setCur = n => { cur = n; nav.querySelectorAll(".ie-q").forEach(b => b.classList.toggle("current", +b.dataset.n === n)); nav.querySelector(".ie-review input").checked = btn(n)?.classList.contains("review") || false; };
  const answered = c => c.classList.contains("drop-slot") ? !/No heading selected/i.test(c.textContent) :
    [...(c.matches("input,select,textarea") ? [c] : c.querySelectorAll("input,select,textarea"))].some(i => (i.type === "radio" || i.type === "checkbox") ? i.checked : !!String(i.value).trim());
  const sync = () => nums.forEach(n => {
    const c = el(n), b = btn(n); if (!b || !c) return;
    b.classList.toggle("done", answered(c));
    const fb = c.querySelector(".question-feedback:not([hidden]), .feedback:not([hidden])");
    b.classList.toggle("right", !!fb && /\bcorrect\b/.test(fb.className) && !/incorrect/.test(fb.className));
    b.classList.toggle("wrong", !!fb && /incorrect/.test(fb.className));
  });
  const goTo = n => {
    const i = Math.max(0, Math.min(nums.length - 1, nums.indexOf(n)));
    n = nums[i]; const c = el(n); setCur(n);
    c?.scrollIntoView({ behavior: "smooth", block: "center" });
    (c?.matches("input,select,.drop-slot") ? c : c?.querySelector("input:not([disabled]),select:not([disabled])"))?.focus({ preventScroll: true });
  };
  nav.addEventListener("click", e => {
    const q = e.target.closest(".ie-q"); if (q) return goTo(+q.dataset.n);
    if (e.target.closest(".ie-prev")) return goTo(nums[Math.max(0, nums.indexOf(cur) - 1)]);
    if (e.target.closest(".ie-next")) return goTo(nums[Math.min(nums.length - 1, nums.indexOf(cur) + 1)]);
    if (e.target.closest(".ie-finish")) document.getElementById("checkAnswers")?.click();
    if (e.target.closest(".ie-retry")) document.getElementById("resetTest")?.click();
  });
  nav.querySelector(".ie-review input").addEventListener("change", e => btn(cur)?.classList.toggle("review", e.target.checked));
  top.querySelector(".ie-size").addEventListener("click", e => { const on = main.classList.toggle("ie-big"); e.currentTarget.setAttribute("aria-pressed", on ? "true" : "false"); });
  main.addEventListener("focusin", e => { if (el(cur)?.contains(e.target)) return; for (const [n, c] of map) if (c.contains(e.target)) return setCur(n); });
  main.addEventListener("change", sync); main.addEventListener("input", sync);
  new MutationObserver(sync).observe(layout || main, { subtree: true, childList: true, characterData: true, attributes: true, attributeFilter: ["hidden", "class"] });
  setCur(first); sync();
  // The test screen is always white: switch a dark page to light while a test runs (computers only), then restore.
  const wide = matchMedia("(min-width:900px)"), root = document.documentElement;
  let swapped = false;
  const theme = () => {
    const on = wide.matches && /\b(practice|exam)-mode\b/.test(document.body.className);
    if (on && root.dataset.theme === "dark") { swapped = true; root.dataset.theme = "light"; }
    else if (!on && swapped) { swapped = false; root.dataset.theme = "dark"; }
  };
  new MutationObserver(theme).observe(document.body, { attributes: true, attributeFilter: ["class"] });
  new MutationObserver(() => { if (wide.matches && /\b(practice|exam)-mode\b/.test(document.body.className) && root.dataset.theme === "dark") { swapped = true; root.dataset.theme = "light"; } }).observe(root, { attributes: true, attributeFilter: ["data-theme"] });
  wide.addEventListener?.("change", theme);
  theme();
  return true;
  };
  if (!init()) {
    const mo = new MutationObserver(() => { if (init()) mo.disconnect(); });
    mo.observe(document.querySelector("main.test-main") || document.body, { childList: true, subtree: true });
  }
})();
