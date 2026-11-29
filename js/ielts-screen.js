// Computer-delivered IELTS screen for single Reading passages (same look as the full tests in js/full-test.js):
// top bar (passage name · time left · Text size · Exit), part bar, and a bottom bar with Review, the question
// numbers, previous/next arrows and Finish. It only adds chrome around the page's own test; marking stays in the page.
(() => {
  "use strict";
  const main = document.querySelector("main.test-main[id$='Test']:not(#fullTest)");
  const list = document.getElementById("questionList");
  if (!main || !list) return;
  const layout = main.querySelector(".test-layout");
  const title = (main.querySelector(".test-column .panel h2") || {}).textContent || document.title.split(" — ")[0];
  const timer = document.getElementById("readingTimer"), exit = document.getElementById("exitTest");
  const cards = () => [...list.querySelectorAll(".question-card[id^='q']")].filter(c => /^q\d+$/.test(c.id));
  const nums = cards().map(c => +c.id.slice(1));
  if (!nums.length) return;
  const first = nums[0], last = nums[nums.length - 1];
  const part = first <= 13 ? 1 : first <= 26 ? 2 : 3;
  main.classList.add("ie-screen");

  const top = document.createElement("div");
  top.className = "ie-top";
  top.innerHTML = '<div class="ie-name"><img src="../assets/englisity-mark.svg" alt="" width="28" height="28"><span></span></div><div class="ie-time"></div><div class="ie-tools"><button type="button" class="ie-size" aria-pressed="false">Aa Text size</button></div>';
  top.querySelector(".ie-name span").textContent = title + " · Reading Part " + part;
  if (timer) top.querySelector(".ie-time").append(timer);
  if (exit) top.querySelector(".ie-tools").append(exit);
  const bar = document.createElement("div");
  bar.className = "ie-part";
  bar.innerHTML = "<b>Part " + part + "</b><span>Read the text and answer questions " + first + "–" + last + ".</span>";
  main.insertBefore(bar, layout); main.insertBefore(top, bar);

  const nav = document.createElement("nav");
  nav.className = "ie-nav"; nav.setAttribute("aria-label", "Questions");
  nav.innerHTML = '<label class="ie-review"><input type="checkbox"> Review</label><div class="ie-nums"><b>Part ' + part + "</b>" +
    nums.map(n => '<button type="button" class="ie-q" data-n="' + n + '" aria-label="Go to question ' + n + '">' + n + "</button>").join("") +
    '</div><div class="ie-arrows"><button type="button" class="ie-prev" aria-label="Previous question">‹</button><button type="button" class="ie-next" aria-label="Next question">›</button><button type="button" class="ie-finish">✓ Finish</button></div>';
  main.append(nav);

  let cur = first;
  const btn = n => nav.querySelector('.ie-q[data-n="' + n + '"]');
  const setCur = n => { cur = n; nav.querySelectorAll(".ie-q").forEach(b => b.classList.toggle("current", +b.dataset.n === n)); nav.querySelector(".ie-review input").checked = btn(n)?.classList.contains("review") || false; };
  const answered = c => [...c.querySelectorAll("input,select,textarea")].some(i => (i.type === "radio" || i.type === "checkbox") ? i.checked : !!String(i.value).trim());
  const sync = () => cards().forEach(c => {
    const b = btn(+c.id.slice(1)); if (!b) return;
    b.classList.toggle("done", answered(c));
    const fb = c.querySelector(".question-feedback:not([hidden]), .feedback:not([hidden])");
    b.classList.toggle("right", !!fb && /\bcorrect\b/.test(fb.className) && !/incorrect/.test(fb.className));
    b.classList.toggle("wrong", !!fb && /incorrect/.test(fb.className));
  });
  const goTo = n => {
    const i = Math.max(0, Math.min(nums.length - 1, nums.indexOf(n)));
    n = nums[i]; const c = document.getElementById("q" + n); setCur(n);
    c?.scrollIntoView({ behavior: "smooth", block: "center" });
    c?.querySelector("input:not([disabled]),select:not([disabled])")?.focus({ preventScroll: true });
  };
  nav.addEventListener("click", e => {
    const q = e.target.closest(".ie-q"); if (q) return goTo(+q.dataset.n);
    if (e.target.closest(".ie-prev")) return goTo(nums[Math.max(0, nums.indexOf(cur) - 1)]);
    if (e.target.closest(".ie-next")) return goTo(nums[Math.min(nums.length - 1, nums.indexOf(cur) + 1)]);
    if (e.target.closest(".ie-finish")) document.getElementById("checkAnswers")?.click();
  });
  nav.querySelector(".ie-review input").addEventListener("change", e => btn(cur)?.classList.toggle("review", e.target.checked));
  top.querySelector(".ie-size").addEventListener("click", e => { const on = main.classList.toggle("ie-big"); e.currentTarget.setAttribute("aria-pressed", on ? "true" : "false"); });
  list.addEventListener("focusin", e => { const c = e.target.closest(".question-card"); if (c && /^q\d+$/.test(c.id)) setCur(+c.id.slice(1)); });
  list.addEventListener("change", sync); list.addEventListener("input", sync);
  new MutationObserver(sync).observe(list, { subtree: true, attributes: true, attributeFilter: ["hidden", "class"] });
  setCur(first); sync();
})();
